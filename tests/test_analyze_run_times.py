# Path: traxgen/tests/test_analyze_run_times.py
"""Run durations from saved frames (s55-t45): pure functions offline, the real data when present."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest

from scripts.analyze_run_times import (
    SCREENS,
    STALL_FACTOR,
    Features,
    course_index,
    features,
    frame_stamps,
    group,
    is_code,
    main,
    recorded_clock,
    repeat_spread,
    runs,
    spearman,
    summarise,
    timing,
)
from traxgen.generator import generate_minimal
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course

STAMPS = [1.3, 1.8, 2.3, 2.8, 3.3]


def test_bracket_is_last_stop_frame_to_the_next() -> None:
    t = timing([True, True, True, False, False], 0.5, STAMPS)
    assert (t.low, t.high) == (2.3, 2.8)
    assert t.mid == pytest.approx(2.55)
    assert t.after_first == pytest.approx(1.25)
    assert t.count_estimate == pytest.approx(1.5)
    assert t.ran and t.ended and t.on_first and not t.gapped


def test_a_run_still_going_at_the_last_frame_has_no_upper_bound() -> None:
    t = timing([True] * 5, 0.5, STAMPS)
    assert t.low == 3.3 and t.high is None and t.mid is None and not t.ended


def test_no_stop_square_means_no_run() -> None:
    t = timing([False] * 3, 0.5, STAMPS[:3])
    assert not t.ran and t.low is None and t.count_estimate is None


def test_a_gap_in_the_stop_square_is_flagged() -> None:
    assert timing([True, False, True, False, False], 0.5, STAMPS).gapped


def test_no_clock_leaves_only_the_count_estimate() -> None:
    t = timing([True, True, False], 0.6, None)
    assert t.mid is None and t.first is None and t.count_estimate == pytest.approx(1.2)


def _frames(folder: Path, offsets: list[float], t0: float = 1_000_000.0) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "before.png").write_bytes(b"x")
    os.utime(folder / "before.png", (t0, t0))
    for i, dt in enumerate(offsets):
        p = folder / f"after_{i:02d}.png"
        p.write_bytes(b"x")
        os.utime(p, (t0 + dt, t0 + dt))


def test_frame_stamps_are_mtimes_after_before_png(tmp_path: Path) -> None:
    _frames(tmp_path, [1.25, 1.75, 2.5])
    assert frame_stamps(tmp_path, 3) == pytest.approx([1.25, 1.75, 2.5])


def test_frame_stamps_refuse_a_missing_or_rewritten_frame(tmp_path: Path) -> None:
    _frames(tmp_path / "missing", [1.0, 2.0])
    assert frame_stamps(tmp_path / "missing", 3) is None
    _frames(tmp_path / "rewritten", [1.0, 0.5, 2.0])
    assert frame_stamps(tmp_path / "rewritten", 3) is None


def test_spearman() -> None:
    assert spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert spearman([1, 1, 1], [1, 2, 3]) == 0.0


def _feat(pieces: int) -> Features:
    return Features(1, pieces, ("CURVE",) * pieces, 0, 0, 0, 0, False, False)


def test_group_and_spread() -> None:
    a = timing([True, True, False], 0.5, [1.3, 1.8, 2.3])   # ends 0.75 after first
    b = timing([True, True, True, False], 0.5, [1.3, 1.8, 2.3, 2.8])  # 1.25
    rows = group([("AAAAAAAAAA", a, _feat(1)), ("BBBBBBBBBB", b, _feat(2)),
                  ("BBBBBBBBBB", a, _feat(2))], lambda f: f.pieces)
    assert [(r.label, r.runs, r.courses) for r in rows] == [("1", 1, 1), ("2", 2, 1)]
    assert rows[1].low == pytest.approx(0.75) and rows[1].high == pytest.approx(1.25)
    assert repeat_spread([("BBBBBBBBBB", b, _feat(2)), ("BBBBBBBBBB", a, _feat(2))]) == [
        ("BBBBBBBBBB", 2, pytest.approx(0.5))]
    with pytest.raises(ValueError):
        summarise("empty", [("AAAAAAAAAA", timing([True], 0.5, [1.0]))])


def test_features_of_the_minimal_course() -> None:
    f = features(generate_minimal())
    assert (f.pads, f.pieces, f.rails, f.rail_cells, f.fall, f.cannon, f.level) == (
        1, 0, 0, 0, 0, False, False)


def test_index_and_runs_from_a_manifest(tmp_path: Path) -> None:
    data = serialize_course(generate_minimal())
    board = tmp_path / "board"
    board.mkdir()
    (board / "c.course").write_bytes(data)
    (board / "cases.json").write_text(json.dumps([
        {"code": "ABCDE12345", "file": "c.course", "sha256": hashlib.sha256(data).hexdigest()},
        {"code": "ZZZZZ99999", "file": "c.course", "sha256": "0" * 64},  # wrong bytes: dropped
    ]))
    run = tmp_path / "finish_frames" / "ABCDE12345" / "run_1"
    _frames(run, [1.3, 1.8, 2.3])
    (run / "frames.json").write_text(json.dumps(
        {"stop_square": [True, True, False], "median_interval": 0.5, "finish": "finished"}))
    assert set(course_index(tmp_path)) == {"ABCDE12345"}
    [r] = list(runs(tmp_path))
    assert (r.code, r.finish) == ("ABCDE12345", "finished")
    assert r.timing.after_first == pytest.approx(0.75)  # (1.8 + 2.3) / 2 - 1.3
    assert main(["--screens", str(tmp_path)]) == 0


def test_a_stalled_bracket_is_flagged_against_the_runs_own_spacing() -> None:
    ok = timing([True, True, False], 0.5, [1.3, 1.8, 2.3])
    slow = timing([True, True, False], 0.5, [1.3, 1.8, 1.8 + 0.5 * STALL_FACTOR + 0.01])
    assert not ok.stalled and slow.stalled
    assert not timing([True, True, False], None, [1.3, 1.8, 3.0]).stalled  # no spacing known


def test_recorded_clock_is_read_and_checked() -> None:
    rec = {"tap_time": 0.85, "frame_times": [1.3, 1.8, 2.3]}
    assert recorded_clock(rec, 3) == ([1.3, 1.8, 2.3], 0.85)
    assert recorded_clock({}, 3) is None  # pre-s55-t59 record
    assert recorded_clock(rec, 4) is None  # one time per frame or none
    assert recorded_clock({"tap_time": 0.85, "frame_times": [1.3, 1.2, 2.3]}, 3) is None
    assert recorded_clock({"tap_time": 1.5, "frame_times": [1.3, 1.8, 2.3]}, 3) is None


def test_a_recorded_clock_times_the_run_from_the_tap() -> None:
    t = timing([True, True, True, False], 0.5, [1.3, 1.8, 2.3, 2.8], tap=0.85)
    assert t.recorded and t.after_tap == pytest.approx(2.55 - 0.85)
    assert t.after_first == pytest.approx(2.55 - 1.3)
    assert not timing([True, False], 0.5, [1.3, 1.8]).recorded  # mtime clock: no tap


def test_runs_prefer_the_recorded_clock_over_mtimes(tmp_path: Path) -> None:
    """A fake s55-t59 record whose file mtimes disagree with its own clock: the clock wins."""
    data = serialize_course(generate_minimal())
    (tmp_path / "c.course").write_bytes(data)
    (tmp_path / "cases.json").write_text(json.dumps(
        [{"code": "ABCDE12345", "file": "c.course"}, {"code": "FGHIJ67890", "file": "c.course"}]))
    new = tmp_path / "finish_frames" / "ABCDE12345"
    _frames(new, [5.0, 6.0, 7.0, 8.0])  # mtimes say one thing...
    (new / "frames.json").write_text(json.dumps({
        "stop_square": [True, True, True, False], "median_interval": 0.5, "finish": "finished",
        "before_time": 0.0, "tap_time": 0.84, "frame_times": [1.3, 1.8, 2.3, 2.8]}))
    old = tmp_path / "finish_frames" / "FGHIJ67890"
    _frames(old, [1.3, 1.8, 2.3])
    (old / "frames.json").write_text(json.dumps(
        {"stop_square": [True, True, False], "median_interval": 0.5, "finish": "finished"}))
    by = {r.code: r.timing for r in runs(tmp_path)}
    assert by["ABCDE12345"].recorded and (by["ABCDE12345"].low, by["ABCDE12345"].high) == (2.3, 2.8)
    assert by["ABCDE12345"].after_tap == pytest.approx(2.55 - 0.84)
    assert not by["FGHIJ67890"].recorded and by["FGHIJ67890"].after_first == pytest.approx(0.75)
    assert main(["--screens", str(tmp_path), "--runs"]) == 0


def test_is_code() -> None:
    assert is_code("KN6F459ZR3") and not is_code("run_1") and not is_code("kn6f459zr3")


# --- the real data, when this checkout has it ------------------------------------

DELIVER = sorted(SCREENS.glob("deliver/*/deliver.json"))


@pytest.mark.skipif(not DELIVER, reason="no saved deliver runs")
def test_features_agree_with_deliver_records() -> None:
    """Rail counts and pad-minus-goal height read off the course match what deliver wrote."""
    checked = 0
    for manifest in DELIVER:
        for row in json.loads(manifest.read_text())["rows"]:
            path = manifest.parent / row["file"]
            if not path.is_file() or "rails" not in row or "heights" not in row:
                continue
            f = features(parse_course(path.read_bytes()))
            assert f.rails == len(row["rails"]), row["code"]
            assert f.fall == row["heights"][0] - row["heights"][-1], row["code"]
            checked += 1
    if not checked:
        pytest.skip("no deliver row records rails and heights")


@pytest.mark.skipif(not (SCREENS / "finish_frames").is_dir(), reason="no saved frames")
def test_runs_the_table_uses_have_a_clock() -> None:
    """Every ended run with a known course has a monotonic clock, and stalls are rare.

    The bracket is one frame interval, so the bound the method gives is relative to the
    run's own spacing, not an absolute second: s55-t45's `< 1.0 s` held only while
    spacing stayed under ~0.9 s, and broke on L7V5EGGF6V (1.11 s at 0.66 s spacing,
    s55-t65). Wider than STALL_FACTOR spacings is a stalled capture, left out of the
    tables; if that stops being rare, the tables' +- column is wrong.
    Older runs (s41-s50, frames 1-2 s apart or rewritten) have no clock; none has a known course.
    """
    index = course_index()
    ended = [r for r in runs() if r.timing.ended and r.code in index]
    if not ended:
        pytest.skip("no ended run with a known course")
    assert all(r.timing.width is not None and r.timing.width > 0 for r in ended)
    stalled = [r.folder for r in ended if r.timing.stalled]
    assert len(stalled) <= max(1, len(ended) // 20), stalled


# --- manifests that keep courses under boards, pairs or one object (s58-t57, moved s58-t62) ------

def test_course_index_reads_boards_pairs_and_single_object_manifests(tmp_path: Path) -> None:
    def put(sub: str, name: str, body: bytes) -> str:
        (tmp_path / sub).mkdir(exist_ok=True)
        (tmp_path / sub / name).write_bytes(body)
        return hashlib.sha256(body).hexdigest()

    (tmp_path / "b").mkdir()
    sha = put("b", "one.course", b"one")
    (tmp_path / "b" / "boards.json").write_text(json.dumps({"boards": [
        {"code": "BOARDONE01", "file": "one.course", "sha256": sha},
        {"code": "BOARDBAD01", "file": "one.course", "sha256": "0" * 64}]}))
    sw, sn = put("p", "with.course", b"with"), put("p", "without.course", b"without")
    (tmp_path / "p" / "pairs.json").write_text(json.dumps({"pairs": [{
        "with": {"code": "PAIRWITH01", "file": "with.course", "sha256": sw},
        "without": {"code": "PAIRNONE01", "file": "without.course", "sha256": sn}}]}))
    so = put("s", "board.course", b"single")
    (tmp_path / "s" / "board.json").write_text(json.dumps({"code": "SINGLEONE1", "sha256": so}))
    got = course_index(tmp_path)
    assert {k: v[0] for k, v in got.items()} == {
        "BOARDONE01": b"one", "PAIRWITH01": b"with", "PAIRNONE01": b"without",
        "SINGLEONE1": b"single"}  # BOARDBAD01 fails its hash, so is left out
