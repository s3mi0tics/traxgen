# tests/test_night.py
"""The night runner's stop rules, against a fake deliver, probe and judge (s58-t2, t53).

No real deliver runs here. `FakeDeliver` stands in for the subprocess: each call
writes into the folder the runner named (`--out`) the files a real deliver run would
leave, and returns its exit code. `FakeProbe` writes the results probe_finish_frames
prints, and `FakeJudge` a judge's output. The clock, its sleep and the swap reader are
fakes too, so a night of rounds, and an hour's swap wait (s59-t1), run in milliseconds.
Every plan here is finite, so a test whose rule is deleted ends with "plan finished"
and fails, rather than running forever.
"""

from __future__ import annotations

import json
import random
import subprocess
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path

import pytest

import scripts.night as night
from scripts.boot_cause import error_fields
from scripts.deliver import build_parser, play_and_judge
from tests.test_boot_cause import CLOSED_ITSELF  # 20261124-072539.txt's A1 lines
from traxgen.__main__ import palette, parse_pieces
from traxgen.android import (
    AdbCommandFailedError,
    OracleFrameError,
    RefusedScreenError,
    WrongForegroundAppError,
)
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.types import TileKind

START = datetime(2026, 12, 7, 22, 0)
FAR = "21:59"  # the next 21:59 after START: a window of nearly a day


class Clock:
    """Each reading is a second after the last; `advance` stands for a round's time, and
    `sleep` is the runner's sleep: it moves the clock and returns at once."""

    def __init__(self, at: datetime = START) -> None:
        self.at = at
        self.slept: list[float] = []

    def __call__(self) -> datetime:
        self.at += timedelta(seconds=1)
        return self.at

    def advance(self, minutes: float) -> None:
        self.at += timedelta(minutes=minutes)

    def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        self.at += timedelta(seconds=seconds)


def readings(*values: float, then: float) -> Callable[[], float]:
    """A swap reader that gives `values` in order, then `then` for ever."""
    left = list(values)
    return lambda: left.pop(0) if left else then


HIGH = 12 * 1024.0  # swap over the 10 GB line
LOW = 1024.0

AC = night.Power(night.PowerSource.AC, 100)  # this Mac, plugged in (s59-t50)
BATTERY = night.Power(night.PowerSource.BATTERY, 41)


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


CONTROL_OK = {"code": "KN6F459ZR3", "error": None, "problems": []}
MISS_OK = {"code": "NEJM79WSO7", "verdict": "not_finished", "problems": []}
LEVEL_MISS_OK = {"code": "9SJW2ZA42P", "verdict": "not_finished", "problems": []}


def _manifest(folder: Path, n: int, grader: str, control: dict, miss: dict,
              delivered: list[str], unverified: list[str], *,
              level_miss: dict = LEVEL_MISS_OK, rows: list[dict] | None = None) -> None:
    """deliver.json and played.json as deliver writes them since s58-t20: the control
    and both planted misses."""
    if rows is None:
        rows = [{"code": f"UP{i:08d}", "run": {"attempt": 1, "frames": 3}} for i in range(n)]
    _write(folder, "played.json", rows)
    _write(folder, "deliver.json", {
        "grader": grader, "control": control, "planted_miss": miss,
        "planted_level_miss": level_miss, "rows": rows,
        "delivered": delivered, "unverified": unverified,
    })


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
                  [], [],
                  level_miss={"code": "9SJW2ZA42P", "verdict": "no run", "problems": [
                      "planted miss 9SJW2ZA42P not judged: RefusedScreenError"]})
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


def level_miss_read_finished() -> Behaviour:
    """The planted level miss (s58-t20) played and was read finished: a grader alarm."""
    def run(folder: Path) -> int:
        _uploaded(folder, 8)
        _manifest(folder, 8, "failed: planted miss 9SJW2ZA42P read finished (trail)",
                  CONTROL_OK, MISS_OK, [], [],
                  level_miss={"code": "9SJW2ZA42P", "verdict": "finished", "problems": [
                      "planted miss 9SJW2ZA42P read finished (trail)"]})
        return 5
    return run


def level_miss_never_played() -> Behaviour:
    """The control and the ground miss passed; the level miss never loaded (exit 5)."""
    def run(folder: Path) -> int:
        _uploaded(folder, 8)
        _manifest(folder, 8, "failed: planted miss 9SJW2ZA42P not judged: RefusedScreenError",
                  CONTROL_OK, MISS_OK, [], [],
                  level_miss={"code": "9SJW2ZA42P", "verdict": "no run", "problems": [
                      "planted miss 9SJW2ZA42P not judged: RefusedScreenError"]})
        return 5
    return run


def candidates_never_played(played_ones: int = 0) -> Behaviour:
    """The grader's codes loaded and passed; of the 8 candidates only `played_ones`
    loaded, judged not finished. Nothing is handed out: deliver exit 3."""
    def run(folder: Path) -> int:
        _uploaded(folder, 8)
        rows = [{"code": f"UP{i:08d}", "run": {"attempt": 2, "error": "RefusedScreenError"},
                 "verdict": "no run"} for i in range(8 - played_ones)]
        rows += [{"code": f"UQ{i:08d}", "run": {"attempt": 1, "frames": 3},
                  "verdict": "not_finished"} for i in range(played_ones)]
        _manifest(folder, 8, "ok", CONTROL_OK, MISS_OK, [], [], rows=rows)
        return 3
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


# --- what probe_finish_frames prints, and a judge --------------------------------------


class FakeProbe:
    """Plays the scripted probe rounds in order: each writes the results file the runner
    names, as the real probe's stdout would, and returns its exit code."""

    def __init__(self, behaviours: list[Behaviour], clock: Clock | None = None,
                 minutes: float = 0) -> None:
        self.behaviours = list(behaviours)
        self.clock = clock
        self.minutes = minutes
        self.calls: list[list[str]] = []
        self.logs: list[Path] = []

    def __call__(self, argv: list[str], log: Path, results: Path) -> int:
        self.calls.append(argv)
        self.logs.append(log)
        if self.clock is not None:
            self.clock.advance(self.minutes)
        return self.behaviours.pop(0)(results)


class FakeJudge:
    """Each call writes its scripted text to the output file and returns its code."""

    def __init__(self, behaviours: list[tuple[int, str]]) -> None:
        self.behaviours = list(behaviours)
        self.calls: list[list[str]] = []

    def __call__(self, argv: list[str], output: Path) -> int:
        self.calls.append(argv)
        code, text = self.behaviours.pop(0)
        output.write_text(text)
        return code


PROBE = {"name": "rail-edge", "probe": ["ABCDE12345", "FGHIJ67890"], "runs": 2,
         "judge": "scripts.probe_rail_limit --judge",
         "declared": "(2, 36) not drawn, (3, 29) drawn"}


def _labels(codes: list[str], runs: int) -> list[str]:
    """The frame folders probe_finish_frames names, in its play order."""
    return [code if runs == 1 else f"{code}/run_{k}"
            for k in range(1, runs + 1) for code in codes]


def probe_played(codes: list[str] = PROBE["probe"], runs: int = 2,
                 failed: frozenset[str] = frozenset()) -> Behaviour:
    """The boot played: each label's record, with `error` where its load failed; exit 3
    if any did, as the probe does."""
    def run(results: Path) -> int:
        records = {label: ({"attempt": 2, "error": "RefusedScreenError: build tutorial"}
                           if label in failed else
                           {"attempt": 1, "by_link": True, "finish": "finished", "frames": 9})
                   for label in _labels(codes, runs)}
        results.write_text(json.dumps(records, indent=2) + "\n")
        return 3 if failed else 0
    return run


def probe_no_results() -> Behaviour:
    """The session never came up: a traceback on stderr, nothing on stdout, exit 1."""
    def run(results: Path) -> int:
        results.write_text("")
        return 1
    return run


def probe_nothing_loaded(codes: list[str] = PROBE["probe"], runs: int = 2) -> Behaviour:
    return probe_played(codes, runs, failed=frozenset(_labels(codes, runs)))


# --- running a night -------------------------------------------------------------------

ROUND8 = {"name": "plain", "args": ["--count", "4", "--candidates", "8"], "min_handed_out": 4}


def _plan(tmp_path: Path, rounds: list[dict]) -> Path:
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(rounds))
    return path


def _night(tmp_path: Path, rounds: list[dict] | None, fake: FakeDeliver, *,
           until: str = FAR, swap: Callable[[], float] = lambda: 1024.0,
           clock: Clock | None = None, extra: tuple[str, ...] = (),
           memory_free: Callable[[], float | None] = lambda: 59.0,
           probe: FakeProbe | None = None, judge: FakeJudge | None = None,
           load_avg: Callable[[], list[float] | None] = lambda: [27.0, 40.5, 12.0],
           power: Callable[[], night.Power | None] = lambda: AC,
           ) -> tuple[int, dict, list[str]]:
    """main() over a plan with the fakes; returns (exit, night.json, printed lines)."""
    lines: list[str] = []
    clock = clock or Clock()
    argv = ["--until", until, *extra]
    if rounds is not None:
        argv = ["--plan", str(_plan(tmp_path, rounds)), *argv]
    rc = night.main(argv, deliver=fake, probe=probe or FakeProbe([]),
                    judge=judge or FakeJudge([]), swap_mb=swap, memory_free=memory_free,
                    load_avg=load_avg, power=power, now=clock, sleep=clock.sleep,
                    night_root=tmp_path / "night", deliver_root=tmp_path / "deliver",
                    out=lines.append)
    return rc, _night_json(tmp_path), lines


def _resume(tmp_path: Path, fake: FakeDeliver, *extra: str,
            swap: Callable[[], float] = lambda: LOW, memory_free=lambda: 40.0,
            power: Callable[[], night.Power | None] = lambda: AC) -> int:
    """main() resuming the one night under tmp_path an hour after START. The probe and
    judge are empty fakes: a resumed round that reached them would fail, not boot."""
    folder = next((tmp_path / "night").iterdir())
    clock = Clock(START + timedelta(hours=1))
    return night.main(["--resume", str(folder), *extra], deliver=fake, probe=FakeProbe([]),
                      judge=FakeJudge([]), swap_mb=swap, memory_free=memory_free,
                      power=power, now=clock, sleep=clock.sleep,
                      night_root=tmp_path / "night", deliver_root=tmp_path / "deliver",
                      out=lambda line: None)


def _night_json(tmp_path: Path) -> dict:
    [folder] = (tmp_path / "night").iterdir()
    return json.loads((folder / "night.json").read_text())


def _outcomes(data: dict) -> list[str]:
    return [r["outcome"] for r in data["rounds"]]


# --- the time window -------------------------------------------------------------------


def test_the_window_stops_a_round_that_cannot_finish_before_it(tmp_path: Path) -> None:
    """8 candidates and the grader's 3 plays: about 13 min. The first round starts at
    22:00 and takes 10; the second would end about 22:23, past 22:20."""
    clock = Clock()
    fake = FakeDeliver([played(), played()], clock, minutes=10)
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, until="22:20", clock=clock)
    assert rc == 0
    assert len(fake.calls) == 1
    assert data["stopped"]["reason"] == "time window"
    assert len(data["rounds"]) == 1


def test_a_slow_round_tonight_stretches_the_next_estimate(tmp_path: Path) -> None:
    """The model says 13 min and would fit before 23:00; tonight's pace (30 min a
    round) says the next one would not."""
    clock = Clock()
    fake = FakeDeliver([played(), played()], clock, minutes=30)
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, until="23:00", clock=clock)
    assert rc == 0
    assert len(fake.calls) == 1
    assert data["stopped"]["reason"] == "time window"


def test_the_estimate_counts_every_code_deliver_plays_before_its_candidates(
    tmp_path: Path,
) -> None:
    """deliver's own boot, with no candidates and a fake player: what it plays is the
    grader's share of every round's time (s59-t11: three codes since s58-t20, and the
    estimate still counted two)."""
    plan: list[str] = []

    def play_all(codes: list[tuple[str, Path]]) -> dict[str, dict[str, object]]:
        plan.extend(code for code, _folder in codes)
        return {code: {"error": "not played"} for code, _folder in codes}

    play_and_judge([], tmp_path, upload=lambda data: pytest.fail("no candidate"),
                   play_all=play_all)
    assert len(plan) == night.GRADER_PLAYS
    assert night.DeliverRound("r", ("--count", "1", "--candidates", "4")).plays == 4 + len(plan)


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


def test_swap_over_10_gb_before_a_boot_stops_nothing(tmp_path: Path) -> None:
    """D132's swap stop is gone (s59, Colby's call 1): before a boot, swap is recorded
    and decides nothing. 15.6 GB is what the Mac read before the s59 night."""
    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, swap=lambda: 15.6 * 1024)
    assert rc == 0
    assert len(fake.calls) == 2
    assert data["stopped"]["reason"] == "plan finished"
    assert [r["swap_mb"] for r in data["rounds"]] == [15.6 * 1024] * 2
    assert data["swap_waits"] == []
    assert data["swap_line_mb"] == 10240


def test_the_swap_limit_option_is_gone(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        _night(tmp_path, [ROUND8], FakeDeliver([]), extra=("--swap-limit-gb", "10"))
    assert exc.value.code == 2


def test_swap_that_cannot_be_read_before_a_boot_is_null_and_the_night_goes_on(
    tmp_path: Path,
) -> None:
    def broken() -> float:
        raise OSError("sysctl: not found")

    rc, data, _ = _night(tmp_path, [ROUND8], FakeDeliver([played()]), swap=broken)
    assert rc == 0
    assert data["rounds"][0]["swap_mb"] is None


def test_every_round_records_swap_and_memory_read_before_its_boot(tmp_path: Path) -> None:
    readings = iter([1000.0, 2000.0])
    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, swap=lambda: next(readings))
    assert rc == 0
    assert [(r["swap_mb"], r["memory_free_pct"]) for r in data["rounds"]] == [
        (1000.0, 59.0), (2000.0, 59.0)]
    assert all(r["read_at"] for r in data["rounds"])


def test_memory_that_cannot_be_read_is_null_and_the_night_goes_on(tmp_path: Path) -> None:
    def broken() -> float | None:
        raise OSError("memory_pressure: not found")

    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, memory_free=broken)
    assert rc == 0
    assert [r["memory_free_pct"] for r in data["rounds"]] == [None, None]
    assert [r["swap_mb"] for r in data["rounds"]] == [1024.0, 1024.0]


def test_every_round_carries_the_load_averages(tmp_path: Path) -> None:
    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake)
    assert rc == 0
    assert [r["load_avg"] for r in data["rounds"]] == [[27.0, 40.5, 12.0]] * 2


def test_load_that_cannot_be_read_is_null_and_decides_nothing(tmp_path: Path) -> None:
    def broken() -> list[float] | None:
        raise OSError("no load average")

    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, load_avg=broken)
    assert rc == 0
    assert [r["load_avg"] for r in data["rounds"]] == [None, None]


def test_a_huge_load_does_not_stop_the_night(tmp_path: Path) -> None:
    fake = FakeDeliver([played()])
    rc, data, _ = _night(tmp_path, [ROUND8], fake, load_avg=lambda: [59.0, 59.0, 59.0])
    assert rc == 0
    assert data["rounds"][0]["load_avg"] == [59.0, 59.0, 59.0]


def test_read_load_avg_gives_three_numbers_or_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(night.os, "getloadavg", lambda: (1.234, 2.0, 3.0))
    assert night.read_load_avg() == [1.23, 2.0, 3.0]

    def broken() -> tuple[float, float, float]:
        raise OSError

    monkeypatch.setattr(night.os, "getloadavg", broken)
    assert night.read_load_avg() is None


def _one_round_then_the_window(tmp_path: Path) -> Path:
    """A night of two rounds whose window ends after the first; its night.json."""
    clock = Clock()
    _night(tmp_path, [ROUND8, ROUND8], FakeDeliver([played()], clock, minutes=10),
           until="22:20", clock=clock)
    return next((tmp_path / "night").iterdir()) / "night.json"


def test_an_old_night_json_without_the_readings_resumes(tmp_path: Path) -> None:
    path = _one_round_then_the_window(tmp_path)
    data = json.loads(path.read_text())
    for r in data["rounds"]:
        for key in ("swap_mb", "memory_free_pct", "read_at", "load_avg", "cause", "evidence",
                    "power_source", "battery_pct"):
            del r[key]
    path.write_text(json.dumps(data))
    loaded = night.Night.load(path.parent)
    assert loaded.rounds[0].swap_mb is None
    assert loaded.rounds[0].load_avg is None
    assert (loaded.rounds[0].cause, loaded.rounds[0].evidence) == (None, None)  # s59-t33
    assert (loaded.rounds[0].power_source, loaded.rounds[0].battery_pct) == (None, None)
    rc = _resume(tmp_path, FakeDeliver([played()]), "--until", FAR, swap=lambda: 7.0)
    assert rc == 0
    rounds = _night_json(tmp_path)["rounds"]
    assert rounds[0]["swap_mb"] is None
    assert rounds[-1]["swap_mb"] == 7.0 and rounds[-1]["memory_free_pct"] == 40.0
    # An old round stays null, never "unreadable": the report tells the two apart.
    assert [r["power_source"] for r in rounds] == [None, "AC"]


def test_an_s58_night_json_with_a_swap_limit_resumes_under_the_s59_rule(
    tmp_path: Path,
) -> None:
    """s58's night.json held `swap_limit_mb` and no swap waits. It resumes, and 12 GB
    before a boot, over that night's 10 GB limit, no longer stops it."""
    path = _one_round_then_the_window(tmp_path)
    data = json.loads(path.read_text())
    for key in ("swap_line_mb", "swap_waits"):
        del data[key]
    data["swap_limit_mb"] = 10240
    path.write_text(json.dumps(data))
    rc = _resume(tmp_path, FakeDeliver([played()]), "--until", FAR, swap=lambda: HIGH)
    assert rc == 0
    after = _night_json(tmp_path)
    assert _outcomes(after) == ["played", "played"]
    assert "swap_limit_mb" not in after
    assert (after["swap_line_mb"], after["swap_waits"]) == (10240, [])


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


# --- power (s59-t50) -------------------------------------------------------------------
# 2026-12-18: a night ran on battery to 1% and the Mac hibernated from 15:52 to 17:13.
# The runner saw an 82-minute stall and nothing said why.

PMSET_AC = ("Now drawing from 'AC Power'\n"  # this Mac, 2026-12-19
            " -InternalBattery-0 (id=39059555)\t100%; charged; 0:00 remaining present: true\n")
PMSET_BATTERY = ("Now drawing from 'Battery Power'\n"
                 " -InternalBattery-0 (id=39059555)\t41%; discharging; 3:12 remaining "
                 "present: true\n")
PMSET_DESKTOP = "Now drawing from 'AC Power'\n"  # no battery line


@pytest.mark.parametrize(("text", "power"), [
    (PMSET_AC, AC),
    (PMSET_BATTERY, BATTERY),
    (PMSET_DESKTOP, night.Power(night.PowerSource.AC, None)),
])
def test_parse_power_reads_pmsets_source_and_percent(text: str, power: night.Power) -> None:
    assert night.parse_power(text) == power


@pytest.mark.parametrize("text", [
    "", "pmset: command not found", "Now drawing from 'UPS Power'\n",
    " -InternalBattery-0 (id=39059555)\t41%; discharging; 3:12 remaining present: true\n",
])
def test_parse_power_refuses_any_other_text(text: str) -> None:
    with pytest.raises(ValueError):
        night.parse_power(text)


def test_a_night_on_ac_power_runs_as_before_and_records_the_reading(tmp_path: Path) -> None:
    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake)
    assert rc == 0
    assert len(fake.calls) == 2
    assert data["stopped"]["reason"] == "plan finished"
    assert [(r["power_source"], r["battery_pct"]) for r in data["rounds"]] == [("AC", 100)] * 2


def test_battery_power_before_round_2_stops_the_night_before_it_boots(tmp_path: Path) -> None:
    seen = iter([AC, BATTERY])
    fake = FakeDeliver([played(), played()])
    rc, data, lines = _night(tmp_path, [ROUND8, {**ROUND8, "name": "second"}], fake,
                             power=lambda: next(seen))
    assert rc == 8
    assert len(fake.calls) == 1
    assert data["stopped"]["reason"] == night.Stop.ON_BATTERY.value == "on battery power"
    assert data["stopped"]["detail"] == "round second would boot on battery 41%"
    assert data["running"] is None
    assert len(data["rounds"]) == 1
    assert lines[-2] == "stopped: on battery power: round second would boot on battery 41%"


@pytest.mark.parametrize("error", [ValueError("no AC or battery source"),
                                   OSError("pmset: not found")])
def test_a_power_reading_that_cannot_be_read_is_recorded_and_stops_nothing(
    tmp_path: Path, error: Exception,
) -> None:
    def broken() -> night.Power:
        raise error

    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake, power=broken)
    assert rc == 0
    assert len(fake.calls) == 2
    assert [(r["power_source"], r["battery_pct"]) for r in data["rounds"]] == [
        ("unreadable", None)] * 2


def pmset(stdout: str = PMSET_AC, *, exit_code: int = 0,
          hangs: bool = False) -> Callable[..., subprocess.CompletedProcess[str]]:
    """A stand-in for `subprocess.run` on `pmset -g batt` that fails as the real one
    does: a hang raises only under a timeout, a non-zero exit only under `check`."""
    def run(cmd: list[str], *, check: bool = False, timeout: float | None = None,
            **_: object) -> subprocess.CompletedProcess[str]:
        assert cmd == ["pmset", "-g", "batt"]
        if hangs:
            assert timeout is not None, "no timeout: a pmset that hangs would hang the night"
            raise subprocess.TimeoutExpired(cmd, timeout)
        if check and exit_code:
            raise subprocess.CalledProcessError(exit_code, cmd, output=stdout)
        return subprocess.CompletedProcess(cmd, exit_code, stdout=stdout, stderr="")
    return run


def test_read_power_asks_pmset_and_parses_what_it_says() -> None:
    assert night.read_power(run=pmset(PMSET_BATTERY)) == BATTERY
    assert night.read_power(run=pmset(PMSET_AC)) == AC


@pytest.mark.parametrize("broken", [pmset(hangs=True), pmset(PMSET_AC, exit_code=1)],
                         ids=["pmset times out", "pmset exits non-zero"])
def test_a_pmset_that_times_out_or_fails_reads_unreadable_and_the_night_goes_on(
    tmp_path: Path, broken: Callable[..., subprocess.CompletedProcess[str]],
) -> None:
    """`read_power`'s own two failures (s59-t61), through the runner: neither stops the
    night. The pmset that exits non-zero still prints an AC reading, which is not
    believed."""
    fake = FakeDeliver([played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8, ROUND8], fake,
                         power=lambda: night.read_power(run=broken))
    assert rc == 0
    assert len(fake.calls) == 2
    assert data["stopped"]["reason"] == "plan finished"
    assert [(r["power_source"], r["battery_pct"]) for r in data["rounds"]] == [
        ("unreadable", None)] * 2


def test_an_unreadable_power_reading_is_said_on_screen_once_per_boot(tmp_path: Path) -> None:
    """A night whose battery stop is off says so (s59-t61): one line for each reading
    that could not be made, none for one that could. Before, only night.json said."""
    def unreadable() -> night.Power:
        raise OSError("pmset: not found")

    seen = iter([lambda: AC, unreadable, lambda: AC])
    rounds = [{**ROUND8, "name": name} for name in ("first", "second", "third")]
    rc, data, lines = _night(tmp_path, rounds, FakeDeliver([played()] * 3),
                             power=lambda: next(seen)())
    assert rc == 0
    assert [r["power_source"] for r in data["rounds"]] == ["AC", "unreadable", "AC"]
    assert [line for line in lines if "power unreadable" in line] == [
        "round 2 second: power unreadable, so battery power cannot stop this boot"]


def test_an_unreadable_power_reading_is_said_before_a_swap_wait_and_again_after(
    tmp_path: Path,
) -> None:
    """Power is read before a swap wait and again when it resumes. Each reading that
    could not be made gets its line, so an hour's wait with the stop off is not silent."""
    def unreadable() -> night.Power:
        raise OSError("pmset: not found")

    seen = iter([lambda: AC] * 3 + [unreadable] * 2)
    rc, data, lines = _night(tmp_path, [ROUND8] * 4,
                             FakeDeliver([dead_boot()] * 3 + [played()]),
                             power=lambda: next(seen)())
    assert rc == 0
    assert [w["result"] for w in data["swap_waits"]] == ["resumed"]
    said = "round 4 plain: power unreadable, so battery power cannot stop this boot"
    assert [line for line in lines if "power unreadable" in line] == [said, said]
    assert lines.index(said) < next(i for i, line in enumerate(lines) if "swap check" in line)


def test_a_resume_reads_the_power_before_its_first_boot(tmp_path: Path) -> None:
    _one_round_then_the_window(tmp_path)
    rc = _resume(tmp_path, FakeDeliver([]), "--until", FAR, power=lambda: BATTERY)
    assert rc == 8
    data = _night_json(tmp_path)
    assert len(data["rounds"]) == 1
    assert data["stopped"]["reason"] == "on battery power"


def test_battery_power_after_three_dead_boots_stops_before_a_swap_wait(tmp_path: Path) -> None:
    """The power check runs with the window and the cap, so a Mac on battery does not
    sit out an hour's swap wait with its display held on."""
    seen = iter([AC, AC, AC, BATTERY])
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, FakeDeliver([dead_boot()] * 3),
                         swap=lambda: HIGH, power=lambda: next(seen))
    assert rc == 8
    assert data["swap_waits"] == []


def test_power_is_read_again_after_a_swap_wait_resumes(tmp_path: Path) -> None:
    seen = iter([AC, AC, AC, AC, BATTERY])
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, FakeDeliver([dead_boot()] * 3),
                         power=lambda: next(seen))
    assert rc == 8
    assert [w["result"] for w in data["swap_waits"]] == ["resumed"]
    assert len(data["rounds"]) == 3


# --- dead boots and the swap wait (s59, Colby's call 1) --------------------------------

DEAD_STOP = night.Stop.DEAD_BOOTS.value


def _minutes_after(start: str, at: str) -> float:
    return (datetime.fromisoformat(at) - datetime.fromisoformat(start)).total_seconds() / 60


def test_three_dead_boots_then_an_hour_over_10_gb_stop_the_night(tmp_path: Path) -> None:
    """A boot that died, a boot where nothing loaded (exit 5, never an alarm), a boot
    that died. Swap stays at 12 GB: 13 checks, at 0, 5, ... 60 minutes, then the stop."""
    clock = Clock()
    fake = FakeDeliver([dead_boot(), load_failure(), dead_boot(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake, swap=lambda: HIGH, clock=clock)
    assert rc == 4
    assert len(fake.calls) == 3
    assert _outcomes(data) == ["dead boot"] * 3
    assert data["stopped"]["reason"] == DEAD_STOP
    assert data["stopped"]["detail"].startswith(
        "rounds 1, 2, 3; swap over 10 GB at every check for an hour (13 checks, the last "
        "12.00 GB at ")
    [wait] = data["swap_waits"]
    assert (wait["dead_rounds"], wait["result"]) == ([1, 2, 3], DEAD_STOP)
    assert [(c["swap_mb"], c["memory_free_pct"]) for c in wait["checks"]] == [(HIGH, 59.0)] * 13
    offsets = [_minutes_after(wait["started"], c["at"]) for c in wait["checks"]]
    assert [round(m) for m in offsets] == list(range(0, 61, 5))
    assert 0 < sum(clock.slept) <= 3600


def test_the_hour_counts_from_the_end_of_the_third_dead_boot(tmp_path: Path) -> None:
    """Each dead boot takes 20 minutes here: the wait starts when the third one ends, not
    when the first or the third began."""
    clock = Clock()
    fake = FakeDeliver([dead_boot()] * 3, clock, minutes=20)
    _rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake, swap=lambda: HIGH, clock=clock)
    third = data["rounds"][2]
    [wait] = data["swap_waits"]
    third_ended = _minutes_after(third["started"], wait["started"])
    assert 20 <= third_ended < 21
    assert 60 <= _minutes_after(wait["started"], data["stopped"]["at"]) < 61


def test_swap_dropping_to_10_gb_resumes_the_night_and_restarts_the_dead_boot_count(
    tmp_path: Path,
) -> None:
    """Swap reads 12, 11, then 10 GB, which is not over the line: the night resumes at
    the third check. Two more dead boots after it are two, not five: no second wait."""
    swap = readings(LOW, LOW, LOW, HIGH, 11 * 1024.0, 10 * 1024.0, then=LOW)
    fake = FakeDeliver([dead_boot()] * 5 + [played()])
    rc, data, lines = _night(tmp_path, [ROUND8] * 6, fake, swap=swap)
    assert rc == 0
    assert data["stopped"]["reason"] == "plan finished"
    assert _outcomes(data) == ["dead boot"] * 5 + ["played"]
    [wait] = data["swap_waits"]
    assert [c["swap_mb"] for c in wait["checks"]] == [HIGH, 11 * 1024.0, 10 * 1024.0]
    assert wait["result"] == "resumed"
    assert "swap check 3 at 22:10: 10.00 GB" in lines


def test_swap_already_under_the_line_resumes_at_once(tmp_path: Path) -> None:
    clock = Clock()
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, FakeDeliver([dead_boot()] * 3 + [played()]),
                         clock=clock)
    assert rc == 0
    [wait] = data["swap_waits"]
    assert (len(wait["checks"]), wait["result"]) == (1, "resumed")
    assert clock.slept == []
    assert _outcomes(data) == ["dead boot"] * 3 + ["played"]


def test_every_swap_check_is_on_disk_before_the_next_sleep(tmp_path: Path) -> None:
    """A runner that dies mid-wait still leaves every check it made."""
    clock = Clock()
    seen: list[int] = []

    def sleep(seconds: float) -> None:
        seen.append(len(_night_json(tmp_path)["swap_waits"][0]["checks"]))
        Clock.sleep(clock, seconds)

    clock.sleep = sleep  # type: ignore[method-assign]
    _night(tmp_path, [ROUND8] * 4, FakeDeliver([dead_boot()] * 3), swap=lambda: HIGH,
           clock=clock)
    assert seen == list(range(1, 13))


def test_the_window_ends_the_night_during_a_swap_wait(tmp_path: Path) -> None:
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, FakeDeliver([dead_boot()] * 3),
                         swap=lambda: HIGH, until="22:30")
    assert rc == 0
    assert data["stopped"]["reason"] == "time window"
    assert "during the swap wait after rounds 1, 2, 3" in data["stopped"]["detail"]
    [wait] = data["swap_waits"]
    assert wait["result"] == "time window"
    assert len(wait["checks"]) == 6  # 22:00 to 22:25


def test_swap_that_cannot_be_read_never_resumes_the_night(tmp_path: Path) -> None:
    """An hour of unreadable swap stops the night, and says unreadable, not "over 10 GB"
    (s59-t11)."""
    def broken() -> float:
        raise OSError("sysctl: not found")

    rc, data, _ = _night(tmp_path, [ROUND8] * 4, FakeDeliver([dead_boot()] * 3), swap=broken)
    assert rc == 4
    [wait] = data["swap_waits"]
    assert [c["swap_mb"] for c in wait["checks"]] == [None] * 13
    assert "swap unreadable at every check for an hour" in data["stopped"]["detail"]
    assert "GB" not in data["stopped"]["detail"]


def test_an_hour_of_swap_over_the_line_or_unreadable_says_both(tmp_path: Path) -> None:
    calls: list[int] = []

    def flaky() -> float:
        calls.append(1)
        if len(calls) % 2:
            raise OSError("sysctl: busy")
        return HIGH

    rc, data, _ = _night(tmp_path, [ROUND8] * 4, FakeDeliver([dead_boot()] * 3), swap=flaky)
    assert rc == 4
    assert "swap over 10 GB or unreadable at every check" in data["stopped"]["detail"]


def test_ctrl_c_during_a_swap_wait_is_recorded_and_stops_the_night(tmp_path: Path) -> None:
    clock = Clock()

    def interrupt(seconds: float) -> None:
        raise KeyboardInterrupt

    clock.sleep = interrupt  # type: ignore[method-assign]
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, FakeDeliver([dead_boot()] * 3),
                         swap=lambda: HIGH, clock=clock)
    assert rc == 130
    assert data["stopped"]["reason"] == "interrupted"
    [wait] = data["swap_waits"]
    assert (len(wait["checks"]), wait["result"]) == (1, "interrupted")


def test_a_plan_that_ends_on_three_dead_boots_stops_as_dead_boots_with_no_wait(
    tmp_path: Path,
) -> None:
    """Nothing is left to boot, so no wait; but exit 4, not "plan finished" and 0, so a
    second night chained after this one with `&&` does not start (s59-t11)."""
    clock = Clock()
    rc, data, _ = _night(tmp_path, [ROUND8] * 3, FakeDeliver([dead_boot()] * 3),
                         swap=lambda: HIGH, clock=clock)
    assert rc == 4
    assert data["stopped"]["reason"] == DEAD_STOP
    assert data["stopped"]["detail"] == "rounds 1, 2, 3, the plan's last: no round left to boot"
    assert data["swap_waits"] == []
    assert clock.slept == []


def test_dead_boots_again_after_a_resumed_wait_stop_the_night_with_no_second_wait(
    tmp_path: Path,
) -> None:
    """Swap is low, so the wait resumes at once; three more dead boots with no played
    round between stop the night. Before s59-t11 every three dead boots started a wait
    that resumed, and a night of dead boots ran to the upload cap."""
    fake = FakeDeliver([dead_boot()] * 6 + [played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 7, fake, swap=lambda: LOW)
    assert rc == 4
    assert len(fake.calls) == 6
    assert data["stopped"]["reason"] == DEAD_STOP
    assert data["stopped"]["detail"] == (
        "rounds 4, 5, 6, after a swap wait resumed the night, with no round played since: "
        "the wait did not cure them")
    assert [(w["dead_rounds"], w["result"]) for w in data["swap_waits"]] == [
        ([1, 2, 3], "resumed")]


def test_a_round_that_plays_after_a_wait_earns_the_next_dead_boots_a_wait(
    tmp_path: Path,
) -> None:
    """The played round between the two runs of dead boots earns the second run its
    wait; the no-route round before it is not a play."""
    fake = FakeDeliver([dead_boot()] * 3 + [no_route(), played()] + [dead_boot()] * 3
                       + [played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 9, fake, swap=lambda: LOW)
    assert rc == 0
    assert data["stopped"]["reason"] == "plan finished"
    assert [(w["dead_rounds"], w["result"]) for w in data["swap_waits"]] == [
        ([1, 2, 3], "resumed"), ([6, 7, 8], "resumed")]


def test_a_no_route_round_after_a_wait_is_not_a_play(tmp_path: Path) -> None:
    fake = FakeDeliver([dead_boot()] * 3 + [no_route()] + [dead_boot()] * 3 + [played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 8, fake, swap=lambda: LOW)
    assert rc == 4
    assert "with no round played since" in data["stopped"]["detail"]


def test_a_resume_gives_the_next_dead_boots_their_wait_again(tmp_path: Path) -> None:
    """Dead boots came back after a wait and stopped the night; someone fixes the Mac
    and resumes it. A resume restarts the counts, this rule's included: three more dead
    boots get Colby's wait, not an instant stop."""
    rc, _data, _ = _night(tmp_path, [ROUND8] * 10, FakeDeliver([dead_boot()] * 6),
                          swap=lambda: LOW)
    assert rc == 4
    rc = _resume(tmp_path, FakeDeliver([dead_boot()] * 3 + [played()]), swap=lambda: LOW)
    assert rc == 0
    data = _night_json(tmp_path)
    assert [(w["dead_rounds"], w["result"]) for w in data["swap_waits"]] == [
        ([1, 2, 3], "resumed"), ([7, 8, 9], "resumed")]
    assert _outcomes(data)[-1] == "played"


ROUND250 = {"name": "big", "args": ["--count", "100", "--candidates", "250"],
            "min_handed_out": 1}


def test_the_upload_cap_is_checked_before_a_swap_wait(tmp_path: Path) -> None:
    """750 uploaded by three dead boots: the next round cannot run, so no hour is spent
    waiting for it (s59-t11)."""
    clock = Clock()
    fake = FakeDeliver([dead_boot(uploads=250)] * 3)
    rc, data, _ = _night(tmp_path, [ROUND250] * 4, fake, swap=lambda: HIGH, clock=clock)
    assert rc == 0
    assert data["stopped"]["reason"] == "upload cap"
    assert data["swap_waits"] == []
    assert clock.slept == []


def test_the_window_is_checked_before_a_swap_wait(tmp_path: Path) -> None:
    """Three 10-minute dead boots end about 22:30; the next round needs about 13 min and
    the window ends 22:40."""
    clock = Clock()
    fake = FakeDeliver([dead_boot()] * 3, clock, minutes=10)
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake, until="22:40", swap=lambda: HIGH,
                         clock=clock)
    assert rc == 0
    assert data["stopped"]["reason"] == "time window"
    assert data["stopped"]["detail"].startswith("round plain needs about 13 min")
    assert data["swap_waits"] == []
    assert clock.slept == []


def test_the_window_is_checked_again_after_a_wait_resumes(tmp_path: Path) -> None:
    """The next round fits at 22:30, when the wait starts; swap drops at 23:00, and the
    round would end about 23:13, past 23:10. Swap is read once before each boot, then
    at every check."""
    clock = Clock()
    fake = FakeDeliver([dead_boot()] * 3 + [played()], clock, minutes=10)
    swap = readings(LOW, LOW, LOW, *[HIGH] * 6, then=LOW)
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake, until="23:10", swap=swap, clock=clock)
    assert rc == 0
    assert len(fake.calls) == 3
    assert data["stopped"]["reason"] == "time window"
    [wait] = data["swap_waits"]
    assert (len(wait["checks"]), wait["result"]) == (7, "resumed")


def test_dead_boots_not_in_a_row_do_not_wait(tmp_path: Path) -> None:
    fake = FakeDeliver([dead_boot(), dead_boot(), played(), dead_boot(), dead_boot()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 5, fake, swap=lambda: HIGH)
    assert rc == 0
    assert data["stopped"]["reason"] == "plan finished"
    assert data["swap_waits"] == []


def test_a_round_with_no_route_neither_boots_nor_breaks_the_dead_boot_run(
    tmp_path: Path,
) -> None:
    fake = FakeDeliver([dead_boot(), no_route(), dead_boot(), dead_boot()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 5, fake, swap=lambda: HIGH)
    assert rc == 4
    assert _outcomes(data) == ["dead boot", "no route", "dead boot", "dead boot"]
    assert data["swap_waits"][0]["dead_rounds"] == [1, 3, 4]


def test_a_dead_boot_is_never_read_as_a_grader_alarm(tmp_path: Path) -> None:
    fake = FakeDeliver([load_failure(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 2, fake)
    assert rc == 0
    assert _outcomes(data) == ["dead boot", "played"]


def test_a_boot_whose_candidates_never_played_is_a_dead_boot_not_a_miss(
    tmp_path: Path,
) -> None:
    """The grader passed, then no candidate loaded. Before s59-t1 each of these was a
    miss, and two stopped the night (exit 6) before three dead boots could start the
    swap wait."""
    fake = FakeDeliver([candidates_never_played(), candidates_never_played(), dead_boot()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake, swap=lambda: HIGH)
    assert rc == 4
    assert _outcomes(data) == ["dead boot"] * 3
    assert [r["met"] for r in data["rounds"]] == [None] * 3
    assert data["rounds"][0]["detail"] == "the grader passed and none of its 8 candidates played"


def test_a_boot_where_one_candidate_played_is_judged_on_its_outcome(tmp_path: Path) -> None:
    fake = FakeDeliver([candidates_never_played(played_ones=1)] * 2 + [played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 3, fake)
    assert rc == 6
    assert _outcomes(data) == ["played", "played"]
    assert [r["met"] for r in data["rounds"]] == [False, False]


# --- the grader ------------------------------------------------------------------------


@pytest.mark.parametrize("alarm", [control_wrong, miss_read_finished, level_miss_read_finished])
def test_a_grader_alarm_stops_the_night_at_once(
    tmp_path: Path, alarm: Callable[[], Behaviour],
) -> None:
    fake = FakeDeliver([alarm(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 2, fake)
    assert rc == 5
    assert len(fake.calls) == 1
    assert data["stopped"]["reason"] == "grader alarm"
    assert _outcomes(data) == ["grader alarm"]


def test_a_level_miss_that_never_played_is_a_dead_boot(tmp_path: Path) -> None:
    """s58-t20's deliver fails its grader (exit 5) when the level miss never loads. The
    check could not run, so the boot is dead, as for the ground miss (s58-t59). With no
    play record to say why, its cause is unknown, a whole-boot cause (s59-t33)."""
    fake = FakeDeliver([level_miss_never_played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 2, fake)
    assert rc == 0
    assert _outcomes(data) == ["dead boot", "played"]
    assert "9SJW2ZA42P not judged" in data["rounds"][0]["detail"]
    assert [r["cause"] for r in data["rounds"]] == ["unknown", None]


# --- a dead boot's cause, and a check that did not load (s59-t33) ----------------------

BUILD_TUTORIAL = RefusedScreenError(screen="build_tutorial", distance=1.841, threshold=10.0,
                                    path=Path("rendered.png"))
LOADING = OracleFrameError("rendered.png: 0.650 of the frame is near-white (limit 0.5)")
ADB_TIMEOUT = AdbCommandFailedError(cmd=["adb", "-s", "emulator-5554", "shell", "monkey"],
                                    returncode=-1, stderr="timeout: after 30.0 seconds")
D1 = "D1 a refused screen instead of the course"
C1 = "C1 phone did not answer adb in time"


def _tries(folder: Path, *errors: BaseException, evidence: Path | None = None) -> None:
    """A play record (frames.json) whose every try failed, as `two_tries` writes it."""
    path = None if evidence is None else str(evidence)
    last = errors[-1]
    _write(folder, "frames.json", {
        "attempt": len(errors), "error": f"{type(last).__name__}: {last}", "evidence": path,
        "failed_attempts": [{"attempt": n, **error_fields(e), "evidence": path}
                            for n, e in enumerate(errors, 1)]})


def level_miss_would_not_load(*errors: BaseException, candidates_played: bool = True,
                              row: dict | None = None) -> Behaviour:
    """The control and the ground miss passed; every try at the level miss failed with
    `errors`, in order; the candidates played, unless told not to (deliver exit 5).
    `row`, when given, is every candidate's verdict and label instead."""
    def run(folder: Path) -> int:
        _uploaded(folder, 8)
        _tries(folder / "grader" / "9SJW2ZA42P", *errors)
        verdict = "not_finished" if candidates_played else "no run"
        rows = [{"code": f"UP{i:08d}", **(row or {"verdict": verdict})} for i in range(8)]
        _manifest(folder, 8, "failed: planted miss 9SJW2ZA42P not judged: ...",
                  CONTROL_OK, MISS_OK, [], [], rows=rows,
                  level_miss={"code": "9SJW2ZA42P", "folder": "grader/9SJW2ZA42P",
                              "verdict": "no run", "problems": [
                                  "planted miss 9SJW2ZA42P not judged: ..."]})
        return 5
    return run


NOT_LOADED = level_miss_would_not_load(BUILD_TUTORIAL, BUILD_TUTORIAL)


def test_a_check_that_would_not_load_for_one_course_is_not_a_dead_boot(
    tmp_path: Path,
) -> None:
    rc, data, _ = _night(tmp_path, [ROUND8] * 2, FakeDeliver([NOT_LOADED, played()]))
    assert rc == 0
    assert _outcomes(data) == ["check not loaded", "played"]
    first = data["rounds"][0]
    assert (first["handed_out"], first["met"], first["cause"]) == ([], None, D1)
    assert first["detail"] == ("the control played; planted check did not load: "
                               f"9SJW2ZA42P: {D1}, screen 'build_tutorial'")
    assert [h["round"] for h in data["handed_out"]] == [2] * 4  # none from round 1


def test_two_checks_that_would_not_load_in_a_row_stop_the_night_naming_code_and_screen(
    tmp_path: Path,
) -> None:
    fake = FakeDeliver([NOT_LOADED, level_miss_would_not_load(LOADING, BUILD_TUTORIAL),
                        played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 3, fake)
    assert rc == 7
    assert len(fake.calls) == 2
    assert data["stopped"]["reason"] == "a planted check did not load twice running"
    detail = data["stopped"]["detail"]
    assert detail.startswith("round 1: the control played; planted check did not load: "
                             f"9SJW2ZA42P: {D1}, screen 'build_tutorial'; round 2: ")
    assert "9SJW2ZA42P: D2 a loading screen instead of the course" in detail


def test_a_check_not_loaded_is_no_dead_boot(tmp_path: Path) -> None:
    """Two dead boots around it are two, not three: no swap wait."""
    fake = FakeDeliver([dead_boot(), NOT_LOADED, dead_boot(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake, swap=lambda: HIGH)
    assert rc == 0
    assert data["stopped"]["reason"] == "plan finished"
    assert data["swap_waits"] == []


def test_a_check_not_loaded_does_not_end_a_run_of_dead_boots(tmp_path: Path) -> None:
    """s59-t37, the reviewer's first finding: s59-t33 let it end the run, so dead boots
    with a check not loaded every third round never reached Colby's swap wait, and the
    night ran its plan out handing nothing out. It neither counts nor resets the run."""
    fake = FakeDeliver([dead_boot(), dead_boot(), NOT_LOADED, dead_boot(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 5, fake, swap=lambda: HIGH)
    assert rc == 4
    assert _outcomes(data) == ["dead boot", "dead boot", "check not loaded", "dead boot"]
    [wait] = data["swap_waits"]
    assert (wait["dead_rounds"], wait["result"]) == ([1, 2, 4], DEAD_STOP)


def test_after_a_wait_a_check_not_loaded_is_no_round_played(tmp_path: Path) -> None:
    """The second-wait guard sees through it too: three more dead boots after the wait,
    with only a check not loaded between them, stop the night with no second wait."""
    fake = FakeDeliver([dead_boot()] * 3 + [dead_boot(), NOT_LOADED, dead_boot(), dead_boot()]
                       + [played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 8, fake, swap=lambda: LOW)
    assert rc == 4
    assert len(fake.calls) == 7
    assert data["stopped"]["detail"] == (
        "rounds 4, 6, 7, after a swap wait resumed the night, with no round played since: "
        "the wait did not cure them")


def test_checks_not_loaded_with_a_dead_boot_between_stop_the_night(tmp_path: Path) -> None:
    """s59-t37: a dead boot between them no longer resets the two in a row (Colby's
    rule counts the checks, and only a round that played ends their run)."""
    fake = FakeDeliver([NOT_LOADED, dead_boot(), NOT_LOADED, played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake)
    assert rc == 7
    assert _outcomes(data) == ["check not loaded", "dead boot", "check not loaded"]
    assert data["stopped"]["detail"].startswith("round 1: the control played; ")
    assert "; round 3: the control played; " in data["stopped"]["detail"]


def test_a_played_round_between_checks_not_loaded_ends_their_run(tmp_path: Path) -> None:
    fake = FakeDeliver([NOT_LOADED, played(), NOT_LOADED, played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake)
    assert rc == 0
    assert data["stopped"]["reason"] == "plan finished"


def test_a_swap_wait_does_not_end_a_run_of_checks_not_loaded(tmp_path: Path) -> None:
    """Only a round that played ends it: the wait restarts the dead-boot count alone."""
    fake = FakeDeliver([NOT_LOADED] + [dead_boot()] * 3 + [NOT_LOADED, played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 6, fake, swap=lambda: LOW)
    assert rc == 7
    assert [w["result"] for w in data["swap_waits"]] == ["resumed"]
    assert len(fake.calls) == 5


@pytest.mark.parametrize(("behaviour", "cause"), [
    (level_miss_would_not_load(ADB_TIMEOUT, ADB_TIMEOUT), C1),
    # One try's cause was the boot's: the check's failure is not one course's alone.
    (level_miss_would_not_load(BUILD_TUTORIAL, ADB_TIMEOUT), D1),
    # No candidate played after it: the boot could not do its job.
    (level_miss_would_not_load(BUILD_TUTORIAL, BUILD_TUTORIAL, candidates_played=False), D1),
], ids=["whole-boot-cause", "a-whole-boot-try", "no-candidate-played"])
def test_a_check_that_would_not_load_is_still_a_dead_boot_unless_it_was_one_course(
    tmp_path: Path, behaviour: Behaviour, cause: str,
) -> None:
    """Whole-boot causes stay dead boots and feed the swap wait exactly as before. The
    cause is the boot's first failure, here the level miss's first try."""
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, FakeDeliver([behaviour] * 3),
                         swap=lambda: HIGH)
    assert rc == 4
    assert _outcomes(data) == ["dead boot"] * 3
    assert [r["cause"] for r in data["rounds"]] == [cause] * 3
    [wait] = data["swap_waits"]
    assert (wait["dead_rounds"], wait["result"]) == ([1, 2, 3], DEAD_STOP)


NEVER_STARTED = "run not judged: the stop square never showed"
CONTROL_TIMED_OUT = {"code": "KN6F459ZR3", "error": f"AdbCommandFailedError: {ADB_TIMEOUT}",
                     "problems": ["control KN6F459ZR3 never loaded: AdbCommandFailedError"]}


def level_miss_not_judged(*errors: BaseException, control: dict = CONTROL_OK,
                          candidates_played: bool = True) -> Behaviour:
    """The level miss loaded, after `errors` (its failed tries, if any), and its run was
    not judged: play never started. Since s59-t37 deliver fails its grader on that (exit
    5). The control passed unless `control` says otherwise; then its one try timed out."""
    def run(folder: Path) -> int:
        _uploaded(folder, 8)
        if control is not CONTROL_OK:
            _tries(folder / "grader" / "KN6F459ZR3", ADB_TIMEOUT)
        _write(folder / "grader" / "9SJW2ZA42P", "frames.json", {
            "attempt": len(errors) + 1, "placement": "active", "frames": 3,
            "failed_attempts": [{"attempt": n, **error_fields(e), "evidence": None}
                                for n, e in enumerate(errors, 1)]})
        verdict = "not_finished" if candidates_played else "no run"
        rows = [{"code": f"UP{i:08d}", "verdict": verdict} for i in range(8)]
        problem = f"planted miss 9SJW2ZA42P not judged: {NEVER_STARTED}"
        _manifest(folder, 8, f"failed: {problem}", control, MISS_OK, [], [], rows=rows,
                  level_miss={"code": "9SJW2ZA42P", "folder": "grader/9SJW2ZA42P",
                              "verdict": "unjudged", "source": NEVER_STARTED,
                              "label": "not played", "problems": [problem]})
        return 5
    return run


def test_a_planted_check_that_was_not_judged_is_a_check_not_loaded_not_an_alarm(
    tmp_path: Path,
) -> None:
    """s59-t37, the grader hole s59-t34 named: it did not run wrong, it did not run. The
    control and the candidates played, so the boot worked; no failed try says why."""
    rc, data, _ = _night(tmp_path, [ROUND8] * 2, FakeDeliver([level_miss_not_judged(),
                                                               played()]))
    assert rc == 0
    assert _outcomes(data) == ["check not loaded", "played"]
    first = data["rounds"][0]
    assert (first["handed_out"], first["met"], first["cause"]) == ([], None, "unknown")
    assert first["detail"] == ("the control played; planted check not judged: "
                               f"9SJW2ZA42P: {NEVER_STARTED}")


@pytest.mark.parametrize(("behaviour", "outcome", "cause"), [
    (level_miss_not_judged(BUILD_TUTORIAL), "check not loaded", D1),
    # A try that failed for the boot's cause: not one course's alone, as for a check
    # that never loaded (s59-t33).
    (level_miss_not_judged(ADB_TIMEOUT), "dead boot", C1),
    (level_miss_not_judged(control=CONTROL_TIMED_OUT), "dead boot", C1),
    (level_miss_not_judged(candidates_played=False), "dead boot", "unknown"),
], ids=["a-one-course-try", "a-whole-boot-try", "control-never-loaded",
        "no-candidate-played"])
def test_a_planted_check_that_was_not_judged_takes_its_cause_from_the_evidence(
    tmp_path: Path, behaviour: Behaviour, outcome: str, cause: str,
) -> None:
    _, data, _ = _night(tmp_path, [ROUND8], FakeDeliver([behaviour]))
    assert (_outcomes(data), data["rounds"][0]["cause"]) == ([outcome], cause)


def test_an_unjudged_planted_check_is_no_alarm_unless_it_would_be_handed_out() -> None:
    """s59-t40, the second reviewer's second finding: a check the judge would hand out
    ran wrong, whatever its verdict, so it is an alarm."""
    level = {"code": "LV", "verdict": "unjudged", "problems": ["not judged"]}
    assert not night.grader_alarm(_grader(planted_level_miss=level))
    assert not night.grader_alarm(_grader(planted_miss=level))
    for handed in ({"label": "unverified valid", "delivered": False},
                   {"label": "verified", "delivered": True}):
        assert night.grader_alarm(_grader(planted_level_miss={**level, **handed}))
        assert night.grader_alarm(_grader(planted_miss={**level, **handed}))


NOT_STARTED_ROW = {"verdict": "unjudged", "label": "not played", "source": NEVER_STARTED}
NOT_ENDED_ROW = {"verdict": "unjudged", "label": "rejected",
                 "source": "run not judged: the stop square shows on the last frame"}


@pytest.mark.parametrize(("row", "outcome"), [
    (NOT_STARTED_ROW, "dead boot"),
    # Play started and had not ended by the last frame: the candidate played.
    (NOT_ENDED_ROW, "check not loaded"),
], ids=["play-never-started", "run-had-not-ended"])
def test_a_candidate_counts_as_played_only_when_its_play_started(
    tmp_path: Path, row: dict, outcome: str,
) -> None:
    """s59-t40, the second reviewer's first finding: a candidate whose play never started
    counted as one that played, so a boot where nothing played read as a check not
    loaded."""
    behaviour = level_miss_would_not_load(BUILD_TUTORIAL, BUILD_TUTORIAL, row=row)
    _, data, _ = _night(tmp_path, [ROUND8], FakeDeliver([behaviour]))
    assert _outcomes(data) == [outcome]


def test_boots_where_no_play_started_reach_the_swap_wait(tmp_path: Path) -> None:
    """s59-t40: dead boots alternating with boots where no candidate's play started, swap
    high, stopped at once on two checks not loaded (exit 7) with no swap wait, though
    nothing played in any boot. Those boots are dead: the third reaches Colby's wait."""
    nothing_started = level_miss_would_not_load(BUILD_TUTORIAL, BUILD_TUTORIAL,
                                                row=NOT_STARTED_ROW)
    fake = FakeDeliver([dead_boot(), nothing_started, dead_boot(), nothing_started])
    rc, data, _ = _night(tmp_path, [ROUND8] * 4, fake, swap=lambda: HIGH)
    assert rc == 4
    assert _outcomes(data) == ["dead boot"] * 3
    [wait] = data["swap_waits"]
    assert (wait["dead_rounds"], wait["result"]) == ([1, 2, 3], DEAD_STOP)


def test_a_corrupt_grader_record_is_a_dead_boot_of_unknown_cause(tmp_path: Path) -> None:
    """s59-t37, the reviewer's third finding: it raised out of `read_deliver` and killed
    the runner. A candidate's later failure must not stand in for it either: the boot's
    first failure is the one no record can name."""
    folder = tmp_path / "d"
    _uploaded(folder, 8)
    (folder / "grader" / "9SJW2ZA42P").mkdir(parents=True)
    (folder / "grader" / "9SJW2ZA42P" / "frames.json").write_text('{"attempt": 1, "err')
    _tries(folder / "UP00000001", BUILD_TUTORIAL)
    rows = [{"code": f"UP{i:08d}", "verdict": "no run" if i == 1 else "not_finished"}
            for i in range(8)]
    _manifest(folder, 8, "failed: ...", CONTROL_OK, MISS_OK, [], [], rows=rows,
              level_miss={"code": "9SJW2ZA42P", "folder": "grader/9SJW2ZA42P",
                          "verdict": "no run", "problems": ["x"]})
    reading = night.read_deliver(folder, 5)
    assert (reading.outcome, reading.cause) == (night.Outcome.DEAD_BOOT, night.Cause.UNKNOWN)


def unreadable_deliver_json(exit_code: int, text: str | None) -> Behaviour:
    """deliver played and exited `exit_code`, and its deliver.json holds `text` (None:
    there is none)."""
    def run(folder: Path) -> int:
        _uploaded(folder, 8)
        _write(folder, "played.json", [])
        if text is not None:
            (folder / "deliver.json").write_text(text)
        return exit_code
    return run


@pytest.mark.parametrize("text", ['{"grader": "failed: control KN6F459ZR3: md5', None],
                         ids=["corrupt", "missing"])
def test_exit_5_with_no_readable_deliver_json_stops_the_night_as_an_alarm(
    tmp_path: Path, text: str | None,
) -> None:
    """s59-t40, the second reviewer's third finding: deliver said its grader failed and no
    record says which check, so it is an alarm (unsure is a stop). s59-t37 read it as an
    error round, and the night went on."""
    fake = FakeDeliver([unreadable_deliver_json(5, text), played(), played()])
    rc, data, _ = _night(tmp_path, [ROUND8] * 3, fake)
    assert rc == 5
    assert _outcomes(data) == ["grader alarm"]
    assert data["stopped"]["detail"] == (
        "round 1: deliver exit 5 (its grader failed) with no readable deliver.json")


def test_another_exit_with_a_corrupt_deliver_json_is_an_error_never_a_crash(
    tmp_path: Path,
) -> None:
    _, data, _ = _night(tmp_path, [ROUND8], FakeDeliver([unreadable_deliver_json(1, '{"gr')]))
    assert _outcomes(data) == ["error"]
    assert data["rounds"][0]["detail"] == "deliver exit 1 with no readable deliver.json"


def dead_boot_after_a_self_close(evidence: Path) -> Behaviour:
    """The control's first try met the home screen after GraviTrax closed itself, its
    second the phone not answering; deliver then died in its boot."""
    def run(folder: Path) -> int:
        _uploaded(folder, 8)
        wrong = WrongForegroundAppError(expected="com.ravensburger.gravitrax",
                                        found="com.google.android.apps.nexuslauncher")
        _write(folder / "grader" / "KN6F459ZR3", "frames.json", {
            "attempt": 2, "error": f"AdbCommandFailedError: {ADB_TIMEOUT}",
            "failed_attempts": [{"attempt": 1, **error_fields(wrong), "evidence": str(evidence)},
                                {"attempt": 2, **error_fields(ADB_TIMEOUT)}]})
        return 1
    return run


def test_a_dead_boot_records_the_cause_and_evidence_of_its_first_failure(
    tmp_path: Path,
) -> None:
    evidence = tmp_path / "device_evidence" / "20261124-072539.txt"
    evidence.parent.mkdir()
    evidence.write_text("device evidence, 2026-11-24 07:25:39\nwhy: x\n"
                        f"\n===== adb logcat -d -b all =====\n{CLOSED_ITSELF}\n")
    _, data, lines = _night(tmp_path, [ROUND8],
                             FakeDeliver([dead_boot_after_a_self_close(evidence)]))
    [r] = data["rounds"]
    assert (r["outcome"], r["cause"]) == ("dead boot", "A1 app closed itself after a relaunch")
    night_folder = next((tmp_path / "night").iterdir())
    assert r["evidence"] == "../../device_evidence/20261124-072539.txt"
    assert night.resolve_path(night_folder, r["evidence"]) == evidence.resolve()
    assert any("dead boot; cause A1 app closed itself" in line for line in lines)


def test_a_played_round_has_no_cause(tmp_path: Path) -> None:
    _, data, _ = _night(tmp_path, [ROUND8], FakeDeliver([played()]))
    assert (data["rounds"][0]["cause"], data["rounds"][0]["evidence"]) == (None, None)


def test_a_probe_round_that_loaded_nothing_records_its_first_failures_cause(
    tmp_path: Path,
) -> None:
    _, data, _ = _night(tmp_path, [PROBE, PROBE], FakeDeliver([]),
                        probe=FakeProbe([probe_nothing_loaded(), probe_no_results()]))
    assert _outcomes(data) == ["dead boot", "dead boot"]
    assert [r["cause"] for r in data["rounds"]] == [D1, "unknown"]


def test_a_manifest_without_per_check_problems_is_an_alarm() -> None:
    """Unsure is a stop: an older deliver.json cannot say which check failed."""
    assert night.grader_alarm({"grader": "failed: x", "control": {"error": "x"},
                               "planted_miss": {"verdict": "no run"}})


def _grader(**extra: object) -> dict:
    return {"grader": "failed: x", "control": CONTROL_OK, "planted_miss": MISS_OK, **extra}


def test_a_third_planted_check_that_was_handed_out_is_an_alarm() -> None:
    level = {"code": "LV", "verdict": "finished", "problems": ["handed out"]}
    assert night.grader_alarm(_grader(planted_level_miss=level))


def test_a_third_planted_check_that_never_played_is_a_dead_boot() -> None:
    level = {"code": "LV", "verdict": "no run", "problems": ["never played"]}
    assert not night.grader_alarm(_grader(planted_level_miss=level))


def test_a_third_planted_check_that_was_rejected_passes() -> None:
    level = {"code": "LV", "verdict": "not_finished", "problems": []}
    assert not night.grader_alarm(_grader(planted_level_miss=level))


def test_a_planted_check_without_problems_or_not_a_dict_is_an_alarm() -> None:
    assert night.grader_alarm(_grader(planted_level_miss={"verdict": "no run"}))
    assert night.grader_alarm(_grader(planted_level_miss="odd"))


def test_todays_two_checks_read_as_before() -> None:
    wrong_control = {"code": "K", "error": None, "problems": ["bad hash"]}
    assert night.grader_alarm({"grader": "failed: x", "control": wrong_control,
                               "planted_miss": MISS_OK})
    assert not night.grader_alarm({"grader": "failed: x",
                                   "control": {"error": "x", "problems": ["x"]},
                                   "planted_miss": {"verdict": "no run", "problems": ["x"]}})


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


def test_night_json_keeps_colbys_buckets_beside_each_handed_out_code(tmp_path: Path) -> None:
    """s59-t13: deliver.json's `goal_hidden` and `switch_one_marble` lists reach every
    handed-out entry, true or false, so the buckets outlive the round's folder. A
    deliver.json from before the lists gives entries with no mark keys."""
    def marked(folder: Path) -> int:
        played(handed=3, unverified=2)(folder)
        manifest = json.loads((folder / "deliver.json").read_text())
        manifest["goal_hidden"] = ["UP00000002"]
        manifest["switch_one_marble"] = ["UP00000000", "UP00000002"]
        _write(folder, "deliver.json", manifest)
        return 0

    rnd = {**ROUND8, "min_handed_out": 1}
    _rc, data, _ = _night(tmp_path, [rnd, rnd], FakeDeliver([marked, played(handed=1)]))
    assert data["rounds"][0]["handed_out"] == [
        {"code": "UP00000000", "label": "verified",
         "goal_hidden": False, "switch_one_marble": True},
        {"code": "UP00000001", "label": "unverified valid",
         "goal_hidden": False, "switch_one_marble": False},
        {"code": "UP00000002", "label": "unverified valid",
         "goal_hidden": True, "switch_one_marble": True},
    ]
    assert data["rounds"][1]["handed_out"] == [{"code": "UP00000000", "label": "verified"}]
    assert data["handed_out"][2] == {"code": "UP00000002", "label": "unverified valid",
                                     "goal_hidden": True, "switch_one_marble": True,
                                     "round": 1}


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

    rc = _resume(tmp_path, FakeDeliver([played()]))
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
    """Three dead boots and an hour over 10 GB stop the night; someone fixes the Mac and
    resumes it, still over 10 GB: the next round boots, with no second wait."""
    rc, _data, _ = _night(tmp_path, [ROUND8] * 4,
                          FakeDeliver([dead_boot(), dead_boot(), dead_boot()]),
                          swap=lambda: HIGH)
    assert rc == 4
    rc = _resume(tmp_path, FakeDeliver([played()]), swap=lambda: HIGH)
    assert rc == 0
    data = _night_json(tmp_path)
    assert _outcomes(data) == ["dead boot"] * 3 + ["played"]
    assert [w["result"] for w in data["swap_waits"]] == [DEAD_STOP]


def test_a_resume_closes_a_swap_wait_the_runner_died_in(tmp_path: Path) -> None:
    """Not Ctrl-C: a crash in the wait's second sleep leaves its result None. The
    resume closes it as interrupted, as Ctrl-C would have (s59-t11)."""
    clock = Clock()
    sleeps: list[float] = []

    def crash(seconds: float) -> None:
        sleeps.append(seconds)
        if len(sleeps) == 2:
            raise RuntimeError("the runner died mid-wait")
        Clock.sleep(clock, seconds)

    clock.sleep = crash  # type: ignore[method-assign]
    with pytest.raises(RuntimeError):
        _night(tmp_path, [ROUND8] * 4, FakeDeliver([dead_boot()] * 3), swap=lambda: HIGH,
               clock=clock)
    [wait] = _night_json(tmp_path)["swap_waits"]
    assert (len(wait["checks"]), wait["result"]) == (2, None)
    rc = _resume(tmp_path, FakeDeliver([played()]))
    assert rc == 0
    [wait] = _night_json(tmp_path)["swap_waits"]
    assert (len(wait["checks"]), wait["result"]) == (2, "interrupted")


def _played_then_crash(folder: Path) -> int:
    """deliver finished its round; the runner died before it read the folder."""
    played()(folder)
    raise RuntimeError("the runner died before it read the round")


def test_a_night_moved_to_another_checkout_resumes_from_its_rounds_folders(
    tmp_path: Path,
) -> None:
    """s58-t25: a night ran in a worktree, which was then removed, its screenshots/
    copied to the main checkout. The round the runner died in is read from the copy,
    so it counts as played, not as never finished."""
    ran = tmp_path / "worktree" / "screenshots"
    ran.mkdir(parents=True)
    with pytest.raises(RuntimeError):
        _night(ran, [ROUND8] * 3, FakeDeliver([played(), _played_then_crash]))
    moved = tmp_path / "main" / "screenshots"
    moved.parent.mkdir()
    ran.rename(moved)
    rc = _resume(moved, FakeDeliver([played()]))
    assert rc == 0
    data = _night_json(moved)
    assert _outcomes(data) == ["played", "played", "played"]
    assert [len(r["handed_out"]) for r in data["rounds"]] == [4, 4, 4]


def test_an_s58_night_json_with_absolute_folders_resumes_and_reads_back(
    tmp_path: Path,
) -> None:
    """s58 wrote each deliver folder as an absolute path. A resume reads the round it
    died in from its absolute path and keeps both old paths as written; the new round
    is relative. Every folder in that mixed file is found again on load."""
    with pytest.raises(RuntimeError):
        _night(tmp_path, [ROUND8] * 3, FakeDeliver([played(), _played_then_crash]))
    folder = next((tmp_path / "night").iterdir())
    data = json.loads((folder / "night.json").read_text())
    absolute = [str(tmp_path / "deliver" / Path(entry["folder"]).name)
                for entry in (data["rounds"][0], data["running"])]
    data["rounds"][0]["folder"], data["running"]["folder"] = absolute
    (folder / "night.json").write_text(json.dumps(data))
    rc = _resume(tmp_path, FakeDeliver([played()]))
    assert rc == 0
    after = _night_json(tmp_path)
    assert _outcomes(after) == ["played", "played", "played"]
    assert [r["folder"] for r in after["rounds"][:2]] == absolute
    assert not Path(after["rounds"][2]["folder"]).is_absolute()
    found = [night.resolve_path(folder, r.folder) for r in night.Night.load(folder).rounds]
    assert found[:2] == [Path(p) for p in absolute]
    assert len(set(found)) == 3
    assert all((f / "deliver.json").is_file() for f in found)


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
        assert call[:-4] == ROUND8["args"]
        assert call[-4:-2] == ["--seed", _seed(row["args"])]  # s59-t2
        out = Path(call[-1])
        assert call[-2] == "--out" and out.parent == tmp_path / "deliver"
        assert row["folder"] == f"../../deliver/{out.name}"  # from the night folder, s59-t19
    assert first["folder"] != second["folder"]
    assert [log.name for log in fake.logs] == ["round_01.log", "round_02.log"]
    assert first["args"][:-2] == ROUND8["args"]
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
    assert lines[3] == ("swap: read before each boot, never a stop there; after 3 dead boots "
                        "in a row, read every 5 min for up to 1 h: 10 GB or less resumes the "
                        "night, still over 10 GB at the hour stops it; 3 more dead boots "
                        "before a round plays stop it with no second wait")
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


def _seed(argv: list[str]) -> str:
    return argv[argv.index("--seed") + 1]


def test_each_deliver_round_draws_with_its_own_seed_and_a_resume_draws_it_again(
    tmp_path: Path,
) -> None:
    """s58: round 6 replayed round 3's ten courses, so 5 of 22 hand-outs were repeats
    (s58-t67). Each round now gets `--seed`, from the night's seed and its number, kept
    in night.json; a crashed night, resumed, hands its later rounds the same seeds."""
    (tmp_path / "whole").mkdir()
    (tmp_path / "crashed").mkdir()
    whole = FakeDeliver([played(), played(), played()])
    _night(tmp_path / "whole", [ROUND8] * 3, whole, extra=("--seed", "7"))
    seeds = [_seed(call) for call in whole.calls]
    assert len(set(seeds)) == 3
    data = _night_json(tmp_path / "whole")
    assert [_seed(r["args"]) for r in data["rounds"]] == seeds
    assert data["plan"][0]["args"] == ROUND8["args"]  # the plan as written

    def crash(folder: Path) -> int:
        raise RuntimeError("the runner died mid-round")

    first = FakeDeliver([played(), crash])
    with pytest.raises(RuntimeError):
        _night(tmp_path / "crashed", [ROUND8] * 3, first, extra=("--seed", "7"))
    folder = next((tmp_path / "crashed" / "night").iterdir())
    resumed = FakeDeliver([played()])
    night.main(["--resume", str(folder)], deliver=resumed, swap_mb=lambda: 0.0,
               power=lambda: AC,
               now=Clock(START + timedelta(hours=1)), night_root=tmp_path / "crashed" / "night",
               deliver_root=tmp_path / "crashed" / "deliver", out=lambda line: None)
    assert [_seed(c) for c in first.calls + resumed.calls] == seeds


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
    {**ROUND8, "args": ["--count", "4", "--seed", "3"]},  # the runner draws it (s59-t2)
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


# --- probe rounds (s58-t53) ------------------------------------------------------------


def test_a_night_runs_a_deliver_round_and_a_probe_round(tmp_path: Path) -> None:
    readings = iter([1000.0, 2000.0])
    deliver = FakeDeliver([played()])
    probe = FakeProbe([probe_played()])
    judge = FakeJudge([(0, "rail-edge [run_1]\n  (2, 36): not drawn\n")])
    rc, data, _ = _night(tmp_path, [ROUND8, PROBE], deliver, probe=probe, judge=judge,
                         swap=lambda: next(readings))
    assert rc == 0
    assert data["stopped"]["reason"] == "plan finished"
    assert _outcomes(data) == ["played", "played"]
    assert probe.calls == [["--link", "--runs", "2", "ABCDE12345", "FGHIJ67890"]]
    assert judge.calls == [["scripts.probe_rail_limit", "--judge"]]
    assert [log.name for log in deliver.logs + probe.logs] == ["round_01.log", "round_02.log"]
    rnd = data["rounds"][1]
    assert (rnd["uploads"], rnd["plays"], rnd["loaded"]) == (0, 4, 4)
    # Every path relative to the night folder (s59-t19): the round's files sit beside it.
    folder = next((tmp_path / "night").iterdir())
    assert [night.resolve_path(folder, f) for f in rnd["frames"]] == [
        night.FRAMES_ROOT / label for label in _labels(PROBE["probe"], 2)]
    assert (rnd["results"], rnd["judge_output"]) == ("round_02_probe.json", "round_02_judge.txt")
    assert rnd["judge_exit"] == 0
    assert (folder / rnd["judge_output"]).read_text().startswith("rail-edge")
    assert rnd["declared"] == PROBE["declared"]
    assert (rnd["swap_mb"], rnd["memory_free_pct"]) == (2000.0, 59.0)
    assert data["uploads"] == 8
    assert data["plan"][1]["probe"] == PROBE["probe"]


def test_a_probe_round_uploads_nothing_so_a_full_cap_lets_it_run(tmp_path: Path) -> None:
    """750 uploaded: the probe round still runs, and the next deliver round cannot."""
    round750 = {"name": "all", "args": ["--count", "1", "--candidates", "750"],
                "min_handed_out": 1}
    rc, data, _ = _night(tmp_path, [round750, PROBE, ROUND8],
                         FakeDeliver([played(handed=1, uploads=750)]),
                         probe=FakeProbe([probe_played()]), judge=FakeJudge([(0, "")]))
    assert rc == 0
    assert _outcomes(data) == ["played", "played"]
    assert data["uploads"] == 750
    assert data["stopped"]["reason"] == "upload cap"


def test_probe_boots_that_load_nothing_are_dead_boots(tmp_path: Path) -> None:
    """A deliver boot that died, a probe that printed no results, a probe whose every
    play failed to load: three dead boots in a row, and no judge reads stale frames."""
    judge = FakeJudge([])
    rc, data, _ = _night(tmp_path, [ROUND8, PROBE, PROBE, ROUND8],
                         FakeDeliver([dead_boot(), played()]),
                         probe=FakeProbe([probe_no_results(), probe_nothing_loaded()]),
                         judge=judge, swap=lambda: HIGH)
    assert rc == 4
    assert data["stopped"]["reason"] == DEAD_STOP
    assert _outcomes(data) == ["dead boot"] * 3
    assert judge.calls == []
    assert data["rounds"][1]["detail"] == ("probe exit 1 with no results: its boot played "
                                           "nothing")
    assert data["rounds"][2]["detail"] == "nothing loaded: 0 of 4 plays"
    assert [r["judge_output"] for r in data["rounds"][1:]] == [None, None]


def test_a_probe_round_where_some_plays_loaded_is_played_and_judged(tmp_path: Path) -> None:
    probe = FakeProbe([probe_played(failed=frozenset({"FGHIJ67890/run_1"}))])
    judge = FakeJudge([(0, "")])
    rc, data, _ = _night(tmp_path, [PROBE], FakeDeliver([]), probe=probe, judge=judge)
    assert rc == 0
    [rnd] = data["rounds"]
    assert (rnd["outcome"], rnd["exit_code"], rnd["loaded"]) == ("played", 3, 3)
    assert len(judge.calls) == 1


def test_a_failing_judge_is_recorded_and_stops_nothing(tmp_path: Path) -> None:
    """Two judges in a row exit 1: neither a grader alarm nor a missed outcome."""
    judge = FakeJudge([(1, "Traceback ...\n"), (1, "Traceback ...\n")])
    rc, data, lines = _night(tmp_path, [PROBE, PROBE], FakeDeliver([]),
                             probe=FakeProbe([probe_played(), probe_played()]), judge=judge)
    assert rc == 0
    assert data["stopped"]["reason"] == "plan finished"
    assert _outcomes(data) == ["played", "played"]
    assert [r["judge_exit"] for r in data["rounds"]] == [1, 1]
    assert any("judge exit 1" in line for line in lines)


def test_a_probe_round_without_a_judge_records_none(tmp_path: Path) -> None:
    entry = {k: v for k, v in PROBE.items() if k != "judge"}
    rc, data, _ = _night(tmp_path, [entry], FakeDeliver([]),
                         probe=FakeProbe([probe_played()]), judge=FakeJudge([]))
    assert rc == 0
    [rnd] = data["rounds"]
    assert (rnd["judge"], rnd["judge_exit"], rnd["judge_output"]) == (None, None, None)


def test_a_probe_round_is_never_judged_on_its_outcome(tmp_path: Path) -> None:
    """Two deliver misses with a probe round between them still stop the night."""
    rc, data, _ = _night(tmp_path, [ROUND8, PROBE, ROUND8, ROUND8],
                         FakeDeliver([played(handed=1), played(handed=1), played()]),
                         probe=FakeProbe([probe_played()]), judge=FakeJudge([(0, "")]))
    assert rc == 6
    assert [r.get("met") for r in data["rounds"]] == [False, None, False]


def test_a_probe_rounds_time_scales_with_its_plays(tmp_path: Path) -> None:
    """20 plays: 2 + 20 minutes, past a 20-minute window."""
    big = {**PROBE, "probe": PROBE["probe"] * 5}
    probe = FakeProbe([probe_played()])
    rc, data, _ = _night(tmp_path, [big], FakeDeliver([]), probe=probe, until="22:20")
    assert rc == 0
    assert probe.calls == []
    assert data["stopped"]["reason"] == "time window"
    assert "needs about 22 min" in data["stopped"]["detail"]


def test_dry_run_shows_a_probe_rounds_plays_and_no_uploads(tmp_path: Path) -> None:
    lines: list[str] = []
    plan = _plan(tmp_path, [ROUND8, PROBE])
    rc = night.main(["--plan", str(plan), "--until", "06:30", "--dry-run"],
                    deliver=FakeDeliver([]), probe=FakeProbe([]), judge=FakeJudge([]),
                    now=Clock(), night_root=tmp_path / "night",
                    deliver_root=tmp_path / "deliver", out=lines.append)
    assert rc == 0
    assert lines[1] == ("round 2 rail-edge at 22:13: probe ABCDE12345 FGHIJ67890 x2, then "
                        "scripts.probe_rail_limit --judge; declared '(2, 36) not drawn, "
                        "(3, 29) drawn'; 4 plays, no uploads; ~6 min")
    assert "up to 8 of 750 uploads" in lines[2]


def test_a_night_with_probe_rounds_resumes_after_a_crash(tmp_path: Path) -> None:
    def crash(results: Path) -> int:
        raise RuntimeError("the runner died mid-probe")

    with pytest.raises(RuntimeError):
        _night(tmp_path, [PROBE, PROBE, ROUND8], FakeDeliver([]),
               probe=FakeProbe([probe_played(), crash]), judge=FakeJudge([(0, "")]))
    rc = _resume(tmp_path, FakeDeliver([played()]))
    assert rc == 0
    data = _night_json(tmp_path)
    assert _outcomes(data) == ["played", "interrupted", "played"]
    assert data["rounds"][0]["judge_exit"] == 0
    assert data["rounds"][1]["probe"] == PROBE["probe"]


def test_an_old_plan_entry_is_a_deliver_round() -> None:
    assert night.parse_round(ROUND8, "round 1") == night.DeliverRound(
        "plain", ("--count", "4", "--candidates", "8"), min_handed_out=4)


@pytest.mark.parametrize("entry", [
    {**PROBE, "probe": []},
    {**PROBE, "probe": "ABCDE12345"},
    {**PROBE, "probe": ["abcde12345"]},
    {**PROBE, "probe": ["ABCDE1234"]},
    {**PROBE, "runs": 0},
    {**PROBE, "runs": True},
    {k: v for k, v in PROBE.items() if k != "declared"},
    {**PROBE, "declared": "  "},
    {**PROBE, "judge": "scripts.no_such_judge --judge"},
    {**PROBE, "judge": "os --judge"},
    {**PROBE, "judge": "scripts.probe_rail_limit --board --upload"},
    {**PROBE, "args": ["--count", "4"]},
    {**PROBE, "min_handed_out": 1},
])
def test_a_probe_round_the_runner_would_refuse_is_a_usage_error(
    tmp_path: Path, entry: dict,
) -> None:
    with pytest.raises(SystemExit) as exc:
        _night(tmp_path, [entry], FakeDeliver([]))
    assert exc.value.code == 2


def test_run_module_splits_the_results_from_the_log(tmp_path: Path) -> None:
    """A real subprocess: stdout to `results` when given, else into the log."""
    log, results = tmp_path / "x.log", tmp_path / "x.json"
    assert night.run_module(["platform"], log, results) == 0
    assert results.read_text().strip()
    assert log.read_text() == ""
    assert night.run_module(["platform"], log) == 0
    assert log.read_text() == results.read_text()
