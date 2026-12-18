# tests/test_probe_finish_frames.py
"""The probe never writes into a folder that already holds frames (s47-t3).

s46-t3 ran a code a second time and its frames replaced the first run's, which
was the good reference. `frame_folder` chooses the folder; these tests run it on
a scratch tree, with no device.
"""

from __future__ import annotations

from itertools import pairwise
from pathlib import Path
from types import SimpleNamespace

import pytest

import scripts.probe_finish_frames as probe
from scripts.probe_finish_frames import frame_folder


def _with_frames(folder: Path) -> None:
    folder.mkdir(parents=True)
    (folder / "before.png").write_bytes(b"png")


def test_a_first_single_run_goes_to_the_codes_folder(tmp_path: Path) -> None:
    assert frame_folder(tmp_path, "ABC", runs=1) == tmp_path / "ABC"


def test_a_second_single_run_goes_beside_the_first_not_over_it(tmp_path: Path) -> None:
    _with_frames(tmp_path / "ABC")
    assert frame_folder(tmp_path, "ABC", runs=1) == tmp_path / "ABC" / "run_1"


def test_a_failed_run_counts_as_frames(tmp_path: Path) -> None:
    """A failed attempt still writes frames.json with its evidence path; keep it too."""
    (tmp_path / "ABC").mkdir()
    (tmp_path / "ABC" / "frames.json").write_text("{}")
    assert frame_folder(tmp_path, "ABC", runs=1) == tmp_path / "ABC" / "run_1"


def test_repeated_runs_take_the_next_unused_number(tmp_path: Path) -> None:
    _with_frames(tmp_path / "ABC" / "run_1")
    _with_frames(tmp_path / "ABC" / "run_2")
    assert frame_folder(tmp_path, "ABC", runs=3) == tmp_path / "ABC" / "run_3"


def test_an_empty_run_folder_is_reused(tmp_path: Path) -> None:
    (tmp_path / "ABC" / "run_1").mkdir(parents=True)
    assert frame_folder(tmp_path, "ABC", runs=2) == tmp_path / "ABC" / "run_1"


# --- watch's clock (s55-t59) -------------------------------------------------
# `watch` records when play was tapped and when each frame arrived, so a run's
# start is known to the clock rather than to ~1.3 s (s55-t45). A fake phone and a
# fake clock stand in for the device: the phone hands out frames from a script,
# and the clock moves a fixed step every time it is read, so every reading differs.


class FakeClock:
    def __init__(self, start: float = 100.0, step: float = 0.25) -> None:
        self.now = start
        self.step = step

    def __call__(self) -> float:
        self.now += self.step
        return self.now


def _fake_phone(
    monkeypatch: pytest.MonkeyPatch, frames: list[bytes], stops: list[bool]
) -> list[str]:
    """Patch the device calls `watch` makes; return the log of what it did, in order."""
    log: list[str] = []
    shots = iter([b"before", *frames])

    def capture(_ctx: object, what: str) -> bytes:
        log.append(f"capture {what}")
        return next(shots)

    stop_by_frame = dict(zip(frames, stops, strict=True))
    monkeypatch.setattr(probe, "capture_png", capture)
    monkeypatch.setattr(probe, "tap", lambda _ctx, _where: log.append("tap"))
    monkeypatch.setattr(probe, "button_shows_stop", lambda png: stop_by_frame[png])
    monkeypatch.setattr(probe, "frame_fingerprint", lambda png: png)
    monkeypatch.setattr(probe, "frame_difference", lambda a, b: 0.0 if a == b else 1.0)
    monkeypatch.setattr(
        probe,
        "judge_finish",
        lambda _before, _frames: SimpleNamespace(
            status=SimpleNamespace(value="finished"),
            peak_new_white=1,
            peak_sparkles=1,
            reason="fake",
        ),
    )
    return log


# Three moving frames with the stop square, then a still screen: the third still
# frame without the stop square is where watch has always stopped.
MOVING = [b"m1", b"m2", b"m3"]
STILL = [b"s"] * 5
STOPS = [True] * 3 + [False] * 5


def test_watch_stops_where_it_always_has(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    log = _fake_phone(monkeypatch, MOVING + STILL, STOPS)
    record = probe.watch(object(), tmp_path, clock=FakeClock())
    assert record["frames"] == 7  # 3 moving, then 4 still: the first still one differs from m3
    assert record["settled"] is True
    assert record["stop_square"] == [True] * 3 + [False] * 4
    assert log[:2] == ["capture before play", "tap"]
    names = sorted(p.name for p in tmp_path.glob("after_*.png"))
    assert names == [f"after_{n:02d}.png" for n in range(7)]


def test_watch_records_increasing_times_from_the_before_frame(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _fake_phone(monkeypatch, MOVING + STILL, STOPS)
    record = probe.watch(object(), tmp_path, clock=FakeClock())
    times = record["frame_times"]
    assert record["before_time"] == 0.0
    assert 0.0 < record["tap_time"] < times[0]
    assert len(times) == record["frames"]
    assert all(a < b for a, b in pairwise(times))
    # The clock is read at the before frame, after the tap, then per frame a loop check and a stamp.
    assert record["tap_time"] == 0.25
    assert times == [0.75, 1.25, 1.75, 2.25, 2.75, 3.25, 3.75]


def test_watch_keeps_every_existing_key(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _fake_phone(monkeypatch, MOVING + STILL, STOPS)
    record = probe.watch(object(), tmp_path, clock=FakeClock())
    assert set(record) == {
        "finish",
        "finish_peak",
        "finish_sparkles",
        "finish_reason",
        "median_interval",
        "settled",
        "frames",
        "seconds",
        "diffs",
        "stop_square",
        "first_vs_last",
        "before_time",
        "tap_time",
        "frame_times",
    }
    assert record["median_interval"] == 0.5


def test_watch_still_stops_at_the_time_bound(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A run that never settles ends at MAX_SECONDS on the injected clock."""
    frames = [f"m{n}".encode() for n in range(1000)]
    _fake_phone(monkeypatch, frames, [True] * len(frames))
    record = probe.watch(object(), tmp_path, clock=FakeClock(step=1.0))
    assert record["settled"] is False
    assert record["frames"] == int(probe.MAX_SECONDS) // 2  # two clock reads per frame
    assert record["frame_times"][-1] <= probe.MAX_SECONDS + record["tap_time"]


# --- two tries in one boot (s59-t33) -----------------------------------------
# Every failed try is kept, one that a retry recovered included, with its error's
# fields and its evidence: the night reads a dead boot's first failure from them.


def _two_tries(monkeypatch: pytest.MonkeyPatch, outcomes: list[Exception | None]):
    saved: list[tuple[str, BaseException | None]] = []

    def keep(_ctx: object, reason: str, error: BaseException | None = None) -> str:
        saved.append((reason, error))
        return f"/evidence/{len(saved)}.txt"

    monkeypatch.setattr(probe, "keep_evidence", keep)
    left = list(outcomes)

    def play(attempt: int) -> dict[str, object]:
        error = left.pop(0)
        if error is not None:
            raise error
        return {"placement": "active", "frames": 9}

    return probe.two_tries(object(), "ABC1234567", play), saved


def test_a_try_that_recovers_keeps_the_failure_before_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from traxgen.android import AdbCommandFailedError

    error = AdbCommandFailedError(cmd=["/a/adb", "shell", "monkey"], returncode=-1,
                                  stderr="timeout")
    record, saved = _two_tries(monkeypatch, [error, None])
    assert (record["attempt"], record["placement"], "error" in record) == (2, "active", False)
    [failed] = record["failed_attempts"]
    assert failed["attempt"] == 1 and failed["evidence"] == "/evidence/1.txt"
    assert (failed["type"], failed["returncode"], failed["command"]) == (
        "AdbCommandFailedError", -1, ["/a/adb", "shell", "monkey"])
    assert saved == [(f"ABC1234567 attempt 1: AdbCommandFailedError: {error}", error)]


def test_two_failed_tries_keep_the_last_as_before_and_both_as_fields(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first, second = KeyError("one"), ValueError("two")
    second.add_note("a note")
    record, _ = _two_tries(monkeypatch, [first, second])
    assert record["attempt"] == 2 and record["error"] == "ValueError: two"
    assert record["notes"] == "a note" and record["evidence"] == "/evidence/2.txt"
    assert [a["type"] for a in record["failed_attempts"]] == ["KeyError", "ValueError"]
    assert record["failed_attempts"][1]["notes"] == ["a note"]


def test_a_first_try_that_plays_has_no_failed_attempts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    record, saved = _two_tries(monkeypatch, [None])
    assert record == {"attempt": 1, "placement": "active", "frames": 9}
    assert saved == []
