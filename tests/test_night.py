# tests/test_night.py
"""The night runner's stop rules, against a fake deliver (s58-t2).

No real deliver runs here. `FakeDeliver` stands in for the subprocess: each call
writes into the folder the runner named (`--out`) the files a real deliver run would
leave, and returns its exit code. The clock and the swap reader are fakes too, so a
night of rounds runs in milliseconds. Every plan here is finite, so a test whose rule
is deleted ends with "plan finished" and fails, rather than running forever.
"""

from __future__ import annotations

import json
import random
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path

import pytest

import scripts.night as night
from scripts.deliver import build_parser
from traxgen.__main__ import palette, parse_pieces
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.types import TileKind

START = datetime(2026, 12, 7, 22, 0)
FAR = "21:59"  # the next 21:59 after START: a window of nearly a day


class Clock:
    """Each reading is a second after the last; `advance` stands for a round's time."""

    def __init__(self, at: datetime = START) -> None:
        self.at = at

    def __call__(self) -> datetime:
        self.at += timedelta(seconds=1)
        return self.at

    def advance(self, minutes: float) -> None:
        self.at += timedelta(minutes=minutes)


Behaviour = Callable[[Path], int]


class FakeDeliver:
    """Plays the scripted rounds in order into the folder the runner names."""

    def __init__(self, behaviours: list[Behaviour], clock: Clock | None = None,
                 minutes: float = 0) -> None:
        self.behaviours = list(behaviours)
        self.clock = clock
        self.minutes = minutes
        self.calls: list[list[str]] = []
        self.logs: list[Path] = []

    def __call__(self, argv: list[str], log: Path) -> int:
        self.calls.append(argv)
        self.logs.append(log)
        if self.clock is not None:
            self.clock.advance(self.minutes)
        return self.behaviours.pop(0)(Path(argv[argv.index("--out") + 1]))


# --- what deliver leaves behind --------------------------------------------------------


def _write(folder: Path, name: str, data: object) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(json.dumps(data))


def _uploaded(folder: Path, n: int, candidates: int | None = None) -> None:
    _write(folder, "uploads.json", {
        "candidates": n if candidates is None else candidates,
        "uploaded": [{"name": f"c{i}", "code": f"UP{i:08d}", "sha256": "x"} for i in range(n)],
    })


def _manifest(folder: Path, n: int, grader: str, control: dict, miss: dict,
              delivered: list[str], unverified: list[str]) -> None:
    rows = [{"code": f"UP{i:08d}", "run": {"attempt": 1, "frames": 3}} for i in range(n)]
    _write(folder, "played.json", rows)
    _write(folder, "deliver.json", {
        "grader": grader, "control": control, "planted_miss": miss, "rows": rows,
        "delivered": delivered, "unverified": unverified,
    })


CONTROL_OK = {"code": "KN6F459ZR3", "error": None, "problems": []}
MISS_OK = {"code": "NEJM79WSO7", "verdict": "not_finished", "problems": []}


def played(handed: int = 4, unverified: int = 0, uploads: int = 8) -> Behaviour:
    """A boot that played and judged: `handed` codes handed out, the last
    `unverified` of them unverified valid."""
    def run(folder: Path) -> int:
        codes = [f"UP{i:08d}" for i in range(handed)]
        _uploaded(folder, uploads)
        _manifest(folder, uploads, "ok", CONTROL_OK, MISS_OK, codes,
                  codes[handed - unverified:] if unverified else [])
        return 0
    return run


def dead_boot(uploads: int = 8) -> Behaviour:
    """deliver died in its boot (EmulatorLifecycleError): every upload done, no
    played.json."""
    def run(folder: Path) -> int:
        _uploaded(folder, uploads)
        return 1
    return run


def load_failure() -> Behaviour:
    """The boot came up but nothing loaded: the grader could not run (exit 5)."""
    def run(folder: Path) -> int:
        _uploaded(folder, 8)
        _manifest(folder, 8, "failed: control KN6F459ZR3 never loaded: ...",
                  {"code": "KN6F459ZR3", "error": "RefusedScreenError: build tutorial",
                   "problems": ["control KN6F459ZR3 never loaded: RefusedScreenError"]},
                  {"code": "NEJM79WSO7", "verdict": "no run",
                   "problems": ["planted miss NEJM79WSO7 not judged: RefusedScreenError"]},
                  [], [])
        return 5
    return run


def control_wrong() -> Behaviour:
    """The control loaded and rendered wrong: a grader alarm (exit 5)."""
    def run(folder: Path) -> int:
        _uploaded(folder, 8)
        _manifest(folder, 8, "failed: control KN6F459ZR3: screenshot md5 ...",
                  {"code": "KN6F459ZR3", "error": None,
                   "problems": ["control KN6F459ZR3: screenshot md5 abc, not 6a0e12a3"]},
                  MISS_OK, [], [])
        return 5
    return run


def miss_read_finished() -> Behaviour:
    """The planted miss played and was read finished: a grader alarm (exit 5)."""
    def run(folder: Path) -> int:
        _uploaded(folder, 8)
        _manifest(folder, 8, "failed: planted miss NEJM79WSO7 read finished (trail)",
                  CONTROL_OK,
                  {"code": "NEJM79WSO7", "verdict": "finished",
                   "problems": ["planted miss NEJM79WSO7 read finished (trail)"]},
                  [], [])
        return 5
    return run


def no_route() -> Behaviour:
    """deliver found no VALID route: exit 3 before any upload, no folder."""
    return lambda folder: 3


def crash_before_upload() -> Behaviour:
    """deliver failed outside its boot (a bug, or the uploader): no folder."""
    return lambda folder: 1


def uploads_then_crash(uploads: int, candidates: int) -> Behaviour:
    """The uploader failed part way: fewer uploads than candidates, no boot."""
    def run(folder: Path) -> int:
        _uploaded(folder, uploads, candidates)
        return 1
    return run


# --- running a night -------------------------------------------------------------------

ROUND8 = {"name": "plain", "args": ["--count", "4", "--candidates", "8"], "min_handed_out": 4}


def _plan(tmp_path: Path, rounds: list[dict]) -> Path:
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(rounds))
    return path


def _night(tmp_path: Path, rounds: list[dict] | None, fake: FakeDeliver, *,
           until: str = FAR, swap: Callable[[], float] = lambda: 1024.0,
           clock: Clock | None = None, extra: tuple[str, ...] = (),
           memory_free: Callable[[], float | None] = lambda: 59.0
           ) -> tuple[int, dict, list[str]]:
    """main() over a plan with the fakes; returns (exit, night.json, printed lines)."""
    lines: list[str] = []
    argv = ["--until", until, *extra]
    if rounds is not None:
        argv = ["--plan", str(_plan(tmp_path, rounds)), *argv]
    rc = night.main(argv, deliver=fake, swap_mb=swap, memory_free=memory_free,
                    now=clock or Clock(), night_root=tmp_path / "night",
                    deliver_root=tmp_path / "deliver", out=lines.append)
    return rc, _night_json(tmp_path), lines


def _night_json(tmp_path: Path) -> dict:
    [folder] = (tmp_path / "night").iterdir()
    return json.loads((folder / "night.json").read_text())


def _outcomes(data: dict) -> list[str]:
    return [r["outcome"] for r in data["rounds"]]


# --- the time window -------------------------------------------------------------------


def test_the_window_stops_a_round_that_cannot_finish_before_it(tmp_path: Path) -> None:
    """8 candidates and the grader's 2 plays: about 12 min. The first round starts at
    22:00 and takes 10; the second would end about 22:22, past 22:20."""
    clock = Clock()
    fake = FakeDeliver([played(), played()], clock, minutes=10)
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, until="22:20", clock=clock)
    assert rc == 0
    assert len(fake.calls) == 1
    assert data["stopped"]["reason"] == "time window"
    assert len(data["rounds"]) == 1


def test_a_slow_round_tonight_stretches_the_next_estimate(tmp_path: Path) -> None:
    """The model says 12 min and would fit before 23:00; tonight's pace (30 min a
    round) says the next one would not."""
    clock = Clock()
    fake = FakeDeliver([played(), played()], clock, minutes=30)
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, until="23:00", clock=clock)
    assert rc == 0
    assert len(fake.calls) == 1
    assert data["stopped"]["reason"] == "time window"


# --- the upload cap --------------------------------------------------------------------

ROUND400 = {"name": "big", "args": ["--count", "1", "--candidates", "400"],
            "min_handed_out": 1}


def test_the_upload_cap_stops_a_round_that_could_pass_750(tmp_path: Path) -> None:
    fake = FakeDeliver([played(handed=1, uploads=400), played(handed=1, uploads=400)])
    rc, data, _ = _night(tmp_path, [ROUND400, ROUND400], fake)
    assert rc == 0
    assert len(fake.calls) == 1
    assert data["stopped"]["reason"] == "upload cap"
    assert data["uploads"] == 400


def test_uploads_are_counted_from_delivers_record_not_its_candidates(
    tmp_path: Path,
) -> None:
    """300 of 400 candidates uploaded: 300 + 400 fits under 750, so round 2 runs."""
    fake = FakeDeliver([played(handed=1, uploads=300), played(handed=1, uploads=300)])
    rc, data, _ = _night(tmp_path, [ROUND400, ROUND400], fake)
    assert len(fake.calls) == 2
    assert data["uploads"] == 600
    assert data["stopped"]["reason"] == "plan finished"
    assert rc == 0


def test_a_dead_boots_uploads_count_toward_the_cap(tmp_path: Path) -> None:
    """No deliver.json, but uploads.json says 400 went up."""
    fake = FakeDeliver([dead_boot(uploads=400), played(handed=1, uploads=400)])
    _rc, data, _ = _night(tmp_path, [ROUND400, ROUND400], fake)
    assert len(fake.calls) == 1
    assert data["uploads"] == 400
    assert data["stopped"]["reason"] == "upload cap"


# --- swap ------------------------------------------------------------------------------


def test_swap_over_5_gb_stops_before_the_boot(tmp_path: Path) -> None:
    fake = FakeDeliver([played()])
    rc, data, _ = _night(tmp_path, [ROUND8], fake, swap=lambda: 5121.0)
    assert rc == 3
    assert fake.calls == []
    assert data["stopped"]["reason"] == "swap over 5 GB before a boot"
    assert data["rounds"] == []


def test_swap_at_5_gb_is_not_over_it(tmp_path: Path) -> None:
    fake = FakeDeliver([played()])
    rc, data, _ = _night(tmp_path, [ROUND8], fake, swap=lambda: 5120.0)
    assert rc == 0
    assert data["stopped"]["reason"] == "plan finished"


def test_a_granted_swap_limit_lets_6_gb_boot_and_is_recorded(tmp_path: Path) -> None:
    """Colby's one-night exception for s58: 10 GB (s58-t27)."""
    fake = FakeDeliver([played()])
    rc, data, _ = _night(tmp_path, [ROUND8], fake, swap=lambda: 6144.0,
                         extra=("--swap-limit-gb", "10"))
    assert rc == 0
    assert len(fake.calls) == 1
    assert data["swap_limit_mb"] == 10240
    assert data["stopped"]["reason"] == "plan finished"


def test_the_default_limit_is_d132s_5_gb_and_the_stop_names_it(tmp_path: Path) -> None:
    fake = FakeDeliver([played()])
    rc, data, _ = _night(tmp_path, [ROUND8], fake, swap=lambda: 6144.0)
    assert rc == 3
    assert data["swap_limit_mb"] == 5120
    assert data["stopped"]["detail"].endswith("limit 5 GB")


def test_a_granted_limit_still_stops_above_it(tmp_path: Path) -> None:
    fake = FakeDeliver([played()])
    rc, _data, _ = _night(tmp_path, [ROUND8], fake, swap=lambda: 10241.0,
                          extra=("--swap-limit-gb", "10"))
    assert rc == 3
    assert fake.calls == []


def test_a_resume_keeps_the_granted_limit(tmp_path: Path) -> None:
    readings = iter([1000.0, 11000.0])
    fake = FakeDeliver([played(), played()])
    rc, _data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, swap=lambda: next(readings),
                         extra=("--swap-limit-gb", "10"))
    assert rc == 3
    folder = next((tmp_path / "night").iterdir())
    rc = night.main(["--resume", str(folder)], deliver=FakeDeliver([played()]),
                    swap_mb=lambda: 7000.0, now=Clock(START + timedelta(hours=1)),
                    night_root=tmp_path / "night", deliver_root=tmp_path / "deliver",
                    out=lambda line: None)
    assert rc == 0
    assert _night_json(tmp_path)["swap_limit_mb"] == 10240


def test_swap_is_read_before_every_round(tmp_path: Path) -> None:
    readings = iter([1000.0, 6000.0])
    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, swap=lambda: next(readings))
    assert rc == 3
    assert len(fake.calls) == 1
    assert len(data["rounds"]) == 1


def test_swap_that_cannot_be_read_stops_the_night(tmp_path: Path) -> None:
    def broken() -> float:
        raise OSError("sysctl: not found")

    rc, data, _ = _night(tmp_path, [ROUND8], FakeDeliver([played()]), swap=broken)
    assert rc == 3
    assert "unreadable" in data["stopped"]["detail"]


def test_every_round_records_swap_and_memory_read_before_its_boot(tmp_path: Path) -> None:
    readings = iter([1000.0, 2000.0])
    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, swap=lambda: next(readings))
    assert rc == 0
    assert [(r["swap_mb"], r["memory_free_pct"]) for r in data["rounds"]] == [
        (1000.0, 59.0), (2000.0, 59.0)]
    assert all(r["read_at"] for r in data["rounds"])


def test_the_stop_record_carries_the_reading_that_stopped_the_night(tmp_path: Path) -> None:
    rc, data, _ = _night(tmp_path, [ROUND8], FakeDeliver([played()]), swap=lambda: 6144.0)
    assert rc == 3
    assert data["stopped"]["before"]["swap_mb"] == 6144.0
    assert data["stopped"]["before"]["memory_free_pct"] == 59.0


def test_memory_that_cannot_be_read_is_null_and_the_night_goes_on(tmp_path: Path) -> None:
    def broken() -> float | None:
        raise OSError("memory_pressure: not found")

    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, memory_free=broken)
    assert rc == 0
    assert [r["memory_free_pct"] for r in data["rounds"]] == [None, None]
    assert [r["swap_mb"] for r in data["rounds"]] == [1024.0, 1024.0]


def test_an_old_night_json_without_the_readings_resumes(tmp_path: Path) -> None:
    readings = iter([1.0, 6000.0])
    _night(tmp_path, [ROUND8, ROUND8], FakeDeliver([played()]), swap=lambda: next(readings))
    folder = next((tmp_path / "night").iterdir())
    path = folder / "night.json"
    data = json.loads(path.read_text())
    for r in data["rounds"]:
        for key in ("swap_mb", "memory_free_pct", "read_at"):
            del r[key]
    path.write_text(json.dumps(data))
    loaded = night.Night.load(folder)
    assert loaded.rounds[0].swap_mb is None
    rc = night.main(["--resume", str(folder)], deliver=FakeDeliver([played()]),
                    swap_mb=lambda: 7.0, memory_free=lambda: 40.0,
                    now=Clock(START + timedelta(hours=1)),
                    night_root=tmp_path / "night", deliver_root=tmp_path / "deliver",
                    out=lambda line: None)
    assert rc == 0
    rounds = _night_json(tmp_path)["rounds"]
    assert rounds[0]["swap_mb"] is None
    assert rounds[-1]["swap_mb"] == 7.0 and rounds[-1]["memory_free_pct"] == 40.0


@pytest.mark.parametrize(("text", "pct"), [
    ("blah\nSystem-wide memory free percentage: 59%\n", 59.0),
    ("System-wide memory free percentage: 7.5 %", 7.5),
])
def test_parse_memory_free_pct(text: str, pct: float) -> None:
    assert night.parse_memory_free_pct(text) == pct


def test_parse_memory_free_pct_refuses_other_text() -> None:
    with pytest.raises(ValueError):
        night.parse_memory_free_pct("nothing here")


@pytest.mark.parametrize(("text", "mb"), [
    ("total = 20480.00M  used = 18944.25M  free = 1535.75M  (encrypted)\n", 18944.25),
    ("total = 2.00G  used = 1.50G  free = 0.50G  (encrypted)", 1536.0),
    ("total = 0.00M  used = 0.00M  free = 0.00M  (encrypted)", 0.0),
])
def test_parse_swap_used_reads_sysctls_used_figure(text: str, mb: float) -> None:
    assert night.parse_swap_used_mb(text) == mb


def test_parse_swap_refuses_text_without_a_used_figure() -> None:
    with pytest.raises(ValueError):
        night.parse_swap_used_mb("vm.swapusage: unknown oid")


# --- dead boots ------------------------------------------------------------------------


def test_three_dead_boots_in_a_row_stop_the_night(tmp_path: Path) -> None:
    """A boot that died, a boot where nothing loaded (exit 5, never an alarm), a boot
    that died."""
    fake = FakeDeliver([dead_boot(), load_failure(), dead_boot(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake)
    assert rc == 4
    assert len(fake.calls) == 3
    assert data["stopped"]["reason"] == "three dead boots in a row"
    assert _outcomes(data) == ["dead boot"] * 3


def test_dead_boots_not_in_a_row_do_not_stop_it(tmp_path: Path) -> None:
    fake = FakeDeliver([dead_boot(), dead_boot(), played(), dead_boot(), dead_boot()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 5, fake)
    assert rc == 0
    assert data["stopped"]["reason"] == "plan finished"


def test_a_round_with_no_route_neither_boots_nor_breaks_the_dead_boot_run(
    tmp_path: Path,
) -> None:
    fake = FakeDeliver([dead_boot(), no_route(), dead_boot(), dead_boot()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake)
    assert rc == 4
    assert _outcomes(data) == ["dead boot", "no route", "dead boot", "dead boot"]


def test_a_dead_boot_is_never_read_as_a_grader_alarm(tmp_path: Path) -> None:
    fake = FakeDeliver([load_failure(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 2, fake)
    assert rc == 0
    assert _outcomes(data) == ["dead boot", "played"]


# --- the grader ------------------------------------------------------------------------


@pytest.mark.parametrize("alarm", [control_wrong, miss_read_finished])
def test_a_grader_alarm_stops_the_night_at_once(
    tmp_path: Path, alarm: Callable[[], Behaviour],
) -> None:
    fake = FakeDeliver([alarm(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 2, fake)
    assert rc == 5
    assert len(fake.calls) == 1
    assert data["stopped"]["reason"] == "grader alarm"
    assert _outcomes(data) == ["grader alarm"]


def test_a_manifest_without_per_check_problems_is_an_alarm() -> None:
    """Unsure is a stop: an older deliver.json cannot say which check failed."""
    assert night.grader_alarm({"grader": "failed: x", "control": {"error": "x"},
                               "planted_miss": {"verdict": "no run"}})


# --- the declared outcome --------------------------------------------------------------


def test_a_declared_outcome_missed_twice_running_stops_the_night(tmp_path: Path) -> None:
    fake = FakeDeliver([played(handed=1), played(handed=1), played(handed=4)])
    rc, data, _ = _night(tmp_path, [ROUND8] * 3, fake)
    assert rc == 6
    assert len(fake.calls) == 2
    assert data["stopped"]["reason"] == "declared outcome missed twice running"
    assert [r["met"] for r in data["rounds"]] == [False, False]


def test_a_met_round_between_two_misses_resets_the_count(tmp_path: Path) -> None:
    fake = FakeDeliver([played(handed=1), played(handed=4), played(handed=1)])
    rc, data, _ = _night(tmp_path, [ROUND8] * 3, fake)
    assert rc == 0
    assert [r["met"] for r in data["rounds"]] == [False, True, False]


def test_a_dead_boot_neither_meets_nor_misses(tmp_path: Path) -> None:
    fake = FakeDeliver([played(handed=1), dead_boot(), played(handed=1)])
    rc, data, _ = _night(tmp_path, [ROUND8] * 3, fake)
    assert rc == 6
    assert [r["met"] for r in data["rounds"]] == [False, None, False]


def test_no_route_is_not_a_miss(tmp_path: Path) -> None:
    fake = FakeDeliver([no_route(), no_route(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 3, fake)
    assert rc == 0
    assert _outcomes(data) == ["no route", "no route", "played"]


def test_deliver_failing_outside_its_boot_is_a_miss(tmp_path: Path) -> None:
    """A search bug or an uploader failure repeats, so two in a row stop the night."""
    fake = FakeDeliver([crash_before_upload(), uploads_then_crash(3, 8), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 3, fake)
    assert rc == 6
    assert _outcomes(data) == ["error", "error"]
    assert data["uploads"] == 3


def test_min_verified_counts_only_verified_codes(tmp_path: Path) -> None:
    rnd = {**ROUND8, "min_verified": 2}
    fake = FakeDeliver([played(handed=4, unverified=3), played(handed=4, unverified=2)])
    _rc, data, _ = _night(tmp_path, [rnd, rnd], fake)
    assert [r["met"] for r in data["rounds"]] == [False, True]
    labels = [h["label"] for h in data["rounds"][0]["handed_out"]]
    assert labels == ["verified", "unverified valid", "unverified valid", "unverified valid"]


# --- night.json, crashes and resumes ---------------------------------------------------


def test_night_json_holds_every_finished_round_when_the_runner_crashes(
    tmp_path: Path,
) -> None:
    seen: list[dict] = []

    def crash(folder: Path) -> int:
        seen.append(_night_json(tmp_path))
        raise RuntimeError("the runner died mid-round")

    fake = FakeDeliver([played(handed=4, unverified=1), crash, played()])
    with pytest.raises(RuntimeError):
        _night(tmp_path, [ROUND8] * 3, fake)
    [during] = seen
    assert len(during["rounds"]) == 1
    assert during["running"]["index"] == 2
    after = _night_json(tmp_path)
    [first] = after["rounds"]
    assert first["handed_out"][-1] == {"code": "UP00000003", "label": "unverified valid"}
    assert after["handed_out"][0] == {"code": "UP00000000", "label": "verified", "round": 1}
    assert after["running"]["index"] == 2

    folder = next((tmp_path / "night").iterdir())
    lines: list[str] = []
    rc = night.main(["--resume", str(folder)], deliver=FakeDeliver([played()]),
                    swap_mb=lambda: 0.0, now=Clock(START + timedelta(hours=1)),
                    night_root=tmp_path / "night", deliver_root=tmp_path / "deliver",
                    out=lines.append)
    assert rc == 0
    data = _night_json(tmp_path)
    assert _outcomes(data) == ["played", "interrupted", "played"]
    assert data["running"] is None
    assert data["resumes"][0]["after_round"] == 2
    assert data["stopped"]["reason"] == "plan finished"


def test_a_round_is_on_disk_before_the_next_one_starts(tmp_path: Path) -> None:
    """The runner dies between rounds (here in the second swap read): the round that
    finished is in night.json as finished, with its exit code, not as running."""
    readings: list[float] = [0.0]

    def swap() -> float:
        if not readings:
            raise RuntimeError("the runner died between rounds")
        return readings.pop()

    with pytest.raises(RuntimeError):
        _night(tmp_path, [ROUND8] * 2, FakeDeliver([played(), played()]), swap=swap)
    data = _night_json(tmp_path)
    assert data["running"] is None
    [first] = data["rounds"]
    assert first["exit_code"] == 0
    assert first["outcome"] == "played"


def test_a_resume_restarts_the_dead_boot_count(tmp_path: Path) -> None:
    """Three dead boots stop the night; someone fixes the Mac and resumes it."""
    rc, _data, _ = _night(tmp_path, [ROUND8] * 4,
                          FakeDeliver([dead_boot(), dead_boot(), dead_boot()]))
    assert rc == 4
    folder = next((tmp_path / "night").iterdir())
    rc = night.main(["--resume", str(folder)], deliver=FakeDeliver([played()]),
                    swap_mb=lambda: 0.0, now=Clock(START + timedelta(hours=1)),
                    night_root=tmp_path / "night", deliver_root=tmp_path / "deliver",
                    out=lambda line: None)
    assert rc == 0
    assert _outcomes(_night_json(tmp_path)) == ["dead boot"] * 3 + ["played"]


def test_an_interrupt_records_the_round_and_stops(tmp_path: Path) -> None:
    def interrupted(folder: Path) -> int:
        _uploaded(folder, 2, 8)
        raise KeyboardInterrupt

    rc, data, _ = _night(tmp_path, [ROUND8] * 2, FakeDeliver([interrupted]))
    assert rc == 130
    assert _outcomes(data) == ["interrupted"]
    assert data["uploads"] == 2
    assert data["stopped"]["reason"] == "interrupted"


def test_each_round_runs_deliver_in_a_named_folder_with_its_log(tmp_path: Path) -> None:
    fake = FakeDeliver([played(), played()])
    _rc, data, _ = _night(tmp_path, [ROUND8, {**ROUND8, "name": "again"}], fake)
    first, second = data["rounds"]
    for call, row in zip(fake.calls, data["rounds"], strict=True):
        assert call[:-2] == ROUND8["args"]
        assert call[-2:] == ["--out", row["folder"]]
        assert Path(row["folder"]).parent == tmp_path / "deliver"
    assert first["folder"] != second["folder"]
    assert [log.name for log in fake.logs] == ["round_01.log", "round_02.log"]
    assert first["args"] == ROUND8["args"]
    assert first["exit_code"] == 0
    assert first["uploads"] == 8
    assert first["met"] is True
    assert data["plan"][1]["name"] == "again"


# --- the schedule ----------------------------------------------------------------------


def test_dry_run_prints_the_schedule_and_the_command_and_runs_nothing(
    tmp_path: Path,
) -> None:
    def no_swap() -> float:
        raise AssertionError("a dry run reads no swap")

    lines: list[str] = []
    plan = _plan(tmp_path, [ROUND8, {**ROUND8, "name": "second"}])
    rc = night.main(["--plan", str(plan), "--until", "06:30", "--dry-run"],
                    deliver=FakeDeliver([]), swap_mb=no_swap, now=Clock(),
                    night_root=tmp_path / "night", deliver_root=tmp_path / "deliver",
                    out=lines.append)
    assert rc == 0
    assert lines[0].startswith("round 1 plain at 22:00: deliver --count 4 --candidates 8")
    assert lines[1].startswith("round 2 second")
    assert lines[2].startswith("2 round(s) fit by estimate")
    assert lines[-1] == (f"  caffeinate -di uv run python -m scripts.night --plan {plan} "
                         "--until 06:30")
    assert not (tmp_path / "night").exists()


def test_dry_run_of_the_default_rotation_stops_at_the_window(tmp_path: Path) -> None:
    lines: list[str] = []
    rc = night.main(["--until", "06:30", "--dry-run", "--seed", "7"],
                    deliver=FakeDeliver([]), now=Clock(), night_root=tmp_path / "night",
                    deliver_root=tmp_path / "deliver", out=lines.append)
    assert rc == 0
    rounds = [line for line in lines if line.startswith("round ")]
    assert 30 < len(rounds) < 60  # 8.5 hours at 6 to 12 minutes a round
    assert any("--pieces STARTER=1" in line for line in rounds)


def test_the_default_rotation_covers_every_kind_of_round() -> None:
    names = [r.name for r in night.DEFAULT_ROTATION]
    assert names == ["cover", "plain", "rails", "levels", "with-climb", "palette"]
    for rnd in night.DEFAULT_ROTATION:
        entry = {"name": rnd.name, "args": list(rnd.args),
                 "min_handed_out": rnd.min_handed_out, "random_palette": rnd.random_palette}
        assert night.parse_round(entry, rnd.name) == rnd


def test_random_palettes_are_drawn_from_the_set_and_repeat_on_resume() -> None:
    plan = night.Plan(night.DEFAULT_ROTATION, True, seed=20261207)
    drawn = [plan.round_at(5 + 6 * cycle) for cycle in range(10)]
    assert [plan.round_at(5 + 6 * c) for c in range(10)] == drawn
    pieces = [r.args[r.args.index("--pieces") + 1] for r in drawn if r is not None]
    assert len(set(pieces)) > 1
    for text in pieces:
        counts = parse_pieces(text)
        assert counts[TileKind.STARTER] == 1
        assert counts.keys() & {TileKind.GOAL_RAIL, TileKind.GOAL_BASIN}
        for kind, n in counts.items():
            assert n <= PRO_VERTICAL_STARTER_SET.tiles[kind]
        palette(PRO_VERTICAL_STARTER_SET, counts)
        build_parser().parse_args(["--pieces", text])


def test_random_palette_holds_one_to_four_middle_kinds() -> None:
    for seed in range(50):
        counts = parse_pieces(night.random_palette(random.Random(seed)))
        assert 1 <= len(counts.keys() & set(night.RANDOM_MIDDLE)) <= 4


def test_a_plan_run_once_ends_with_the_plan(tmp_path: Path) -> None:
    rc, data, _ = _night(tmp_path, [ROUND8], FakeDeliver([played()]))
    assert rc == 0
    assert data["stopped"]["reason"] == "plan finished"


def test_repeat_runs_the_plan_again(tmp_path: Path) -> None:
    """One round, repeated: 300 + 300 uploaded, and a third could pass 750."""
    fake = FakeDeliver([played(handed=1, uploads=300), played(handed=1, uploads=300)])
    _rc, data, _ = _night(tmp_path, [ROUND400], fake, extra=("--repeat",))
    assert len(fake.calls) == 2
    assert data["stopped"]["reason"] == "upload cap"


@pytest.mark.parametrize("entry", [
    {**ROUND8, "args": ["--count", "4", "--out", "x"]},
    {**ROUND8, "args": ["--count", "4", "--no-controls"]},
    {**ROUND8, "args": ["--dry-run"]},
    {**ROUND8, "args": ["--colour", "red"]},
    {**ROUND8, "args": ["--pieces", "FOO=1"]},
    {**ROUND8, "min_handed": 4},
    {**ROUND8, "min_handed_out": -1},
    {**ROUND8, "args": ["--pieces", "STARTER=1,GOAL_RAIL=1"], "random_palette": True},
])
def test_a_round_deliver_or_the_runner_would_refuse_is_a_usage_error(
    tmp_path: Path, entry: dict,
) -> None:
    with pytest.raises(SystemExit) as exc:
        _night(tmp_path, [entry], FakeDeliver([]))
    assert exc.value.code == 2


def test_until_is_required(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        night.main([], deliver=FakeDeliver([]), now=Clock(),
                   night_root=tmp_path / "night", deliver_root=tmp_path / "deliver")
    assert exc.value.code == 2


def test_the_window_ends_at_the_next_hh_mm() -> None:
    assert night.window_end("06:30", START) == datetime(2026, 12, 8, 6, 30)
    assert night.window_end("23:15", START) == datetime(2026, 12, 7, 23, 15)
