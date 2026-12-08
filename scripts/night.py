# scripts/night.py
"""A night of deliver rounds, run unattended under D132's stop rules (s58-t2).

    caffeinate -di uv run python -m scripts.night --until 06:30
    caffeinate -di uv run python -m scripts.night --plan plan.json --until 06:30 [--repeat]
    uv run python -m scripts.night --plan plan.json --until 06:30 --dry-run
    caffeinate -di uv run python -m scripts.night --resume screenshots/night/<stamp>

`caffeinate -di` holds the display awake for the night's lifetime: a locked screen
throttles the emulator (environment.md, Gotchas). `--dry-run` prints the schedule and
the command to run, and touches nothing.

Each round runs `scripts.deliver` as a subprocess, in a folder the runner names under
screenshots/deliver/ before it starts (so `night_coverage` and `deliver --cover`
count it, and a round that dies still has a known folder), with its output in
round_NN.log beside night.json.

A plan is a JSON list of rounds, run once in order: finishing it is a limits night's
finish line. `--repeat` runs it again and again, a go-crazy night. Without `--plan`
the default rotation (`DEFAULT_ROTATION`) repeats. One round:

    {"name": "rails",
     "args": ["--rails", "--max-rails", "2", "--count", "4", "--candidates", "8"],
     "min_handed_out": 4, "min_verified": 0, "random_palette": false}

`args` are deliver's own flags, checked against its parser before the night starts;
`--out`, `--dry-run` and `--no-controls` belong to the runner and are refused. The
declared outcome: at least `min_handed_out` codes handed out (verified or unverified
valid, D134), `min_verified` of them verified. `random_palette` adds a `--pieces`
palette drawn from Colby's set, seeded by the night's seed and the round's number, so
a resume draws the same one.

Stop rules (D132), each with its reason in night.json:

- before a round: the time window (`--until`, against the round's estimated time);
  the upload cap (750 a night, counted from each round's uploads.json, deliver's own
  record; the next round's candidates must fit under it); swap over 5 GB
  (`sysctl -n vm.swapusage`'s `used =`), read before every boot;
- after a round: a grader alarm (deliver exit 5 where a grader check ran and
  failed); three dead boots in a row; the declared outcome missed twice running.

A dead boot is a round whose boot could not run its grader: deliver died after its
uploads and before played.json, or exited 5 with only load failures. It is never a
grader alarm, and it neither meets nor misses a declared outcome. A round with no
VALID route (deliver exit 3 before any upload) neither boots nor misses.

night.json is rewritten when the night starts, when a round starts and after every
round, so a crash loses no finished round. `--resume` carries on from it: uploads and
the window carry over; the dead-boot and missed-outcome counts restart, since a
resume is someone deciding to go on.

Exit 0 when the window, the upload cap or the plan ends the night; 3 swap; 4 dead
boots; 5 grader alarm; 6 missed twice; 130 interrupted; 2 usage.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import shlex
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta
from enum import StrEnum
from pathlib import Path

from scripts.deliver import EXIT_SHORT, build_parser
from scripts.deliver import OUT as DELIVER_ROOT
from traxgen.__main__ import parse_pieces
from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.trail import FinishLabel
from traxgen.types import TileKind

NIGHT_ROOT = Path(DEFAULT_SCREENSHOT_DIR) / "night"
REPO = Path(__file__).resolve().parents[1]

UPLOAD_CAP = 750  # D132
SWAP_LIMIT_MB = 5 * 1024  # D132's 5 GB, in the MiB sysctl reports
DEAD_BOOTS_IN_A_ROW = 3  # D132
MISSES_IN_A_ROW = 2  # D132

# A round's time. The 16 deliver folders of s55 on disk, folder creation to
# deliver.json: 4 candidates 214-345 s, 6 330-369 s, 8 428-471 s, about 46 s a
# candidate plus 78 s. They played no control or planted miss (s55-t73 came after),
# and the folder appears only after the search, which `--cover` stretches by up to
# ~100 s (s57-t18). So the estimate rounds up: 120 s fixed and 60 s a play, the
# grader's two plays included; a slower round tonight raises it.
ROUND_FIXED_S = 120
PLAY_S = 60
GRADER_PLAYS = 2

VERIFIED = FinishLabel.VERIFIED.value
UNVERIFIED = FinishLabel.UNVERIFIED_VALID.value

# Flags the runner owns: a round may not set them.
RUNNER_FLAGS = frozenset({"--out", "--dry-run", "--no-controls"})
ROUND_KEYS = frozenset({"name", "args", "min_handed_out", "min_verified", "random_palette"})


class Outcome(StrEnum):
    """What one round's deliver run came to."""

    PLAYED = "played"  # the boot played and the grader checked itself
    NO_ROUTE = "no route"  # no VALID route: nothing uploaded, no boot
    DEAD_BOOT = "dead boot"  # the boot could not run its grader
    GRADER_ALARM = "grader alarm"  # a grader check ran and failed
    ERROR = "error"  # deliver failed outside its boot
    INTERRUPTED = "interrupted"  # the round never finished


BOOTED = frozenset({Outcome.PLAYED, Outcome.DEAD_BOOT, Outcome.GRADER_ALARM})


class Stop(StrEnum):
    TIME = "time window"
    UPLOADS = "upload cap"
    PLAN_DONE = "plan finished"
    SWAP = "swap over 5 GB before a boot"
    DEAD_BOOTS = "three dead boots in a row"
    GRADER = "grader alarm"
    MISSED_TWICE = "declared outcome missed twice running"
    INTERRUPTED = "interrupted"


EXIT_CODES: dict[Stop, int] = {
    Stop.TIME: 0, Stop.UPLOADS: 0, Stop.PLAN_DONE: 0,
    Stop.SWAP: 3, Stop.DEAD_BOOTS: 4, Stop.GRADER: 5, Stop.MISSED_TWICE: 6,
    Stop.INTERRUPTED: 130,
}


@dataclass(frozen=True)
class Round:
    """One deliver run: its flags and its declared outcome."""

    name: str
    args: tuple[str, ...]
    min_handed_out: int = 1
    min_verified: int = 0
    random_palette: bool = False

    @property
    def uploads_at_most(self) -> int:
        """deliver's candidates: `--candidates`, else twice `--count`."""
        parsed = build_parser().parse_args(list(self.args))
        return parsed.candidates if parsed.candidates is not None else 2 * parsed.count


DEFAULT_ROTATION: tuple[Round, ...] = (
    Round("cover", ("--cover", "--count", "4", "--candidates", "8"), min_handed_out=4),
    Round("plain", ("--count", "4", "--candidates", "8"), min_handed_out=4),
    Round("rails", ("--rails", "--max-rails", "2", "--count", "4", "--candidates", "8"),
          min_handed_out=4),
    Round("levels", ("--levels", "--count", "4", "--candidates", "8"), min_handed_out=4),
    Round("with-climb", ("--with-climb", "--count", "2", "--candidates", "4"),
          min_handed_out=2),
    Round("palette", ("--count", "1", "--candidates", "4"), min_handed_out=1,
          random_palette=True),
)

# What a random palette draws from: the search's middle kinds, and its goals.
RANDOM_MIDDLE = (TileKind.CURVE, TileKind.CROSS, TileKind.THREEWAY, TileKind.SWITCH_LEFT,
                 TileKind.SWITCH_RIGHT, TileKind.CANNON)
GOALS = (TileKind.GOAL_RAIL, TileKind.GOAL_BASIN)
MOST_OF_A_KIND = 6


def random_palette(rng: random.Random, base: Inventory = PRO_VERTICAL_STARTER_SET) -> str:
    """A `--pieces` palette from `base`: the launch pad, one or both goals, one to four
    middle kinds at 1 to 6 each (never more than `base` holds), stackers whole so a
    rail can still be raised."""
    counts = {TileKind.STARTER: 1}
    for goal in sorted(rng.sample(GOALS, rng.randint(1, len(GOALS)))):
        counts[goal] = 1
    middle = [k for k in RANDOM_MIDDLE if base.tiles.get(k, 0)]
    for kind in sorted(rng.sample(middle, rng.randint(1, min(4, len(middle))))):
        counts[kind] = rng.randint(1, min(MOST_OF_A_KIND, base.tiles[kind]))
    for kind in (TileKind.STACKER, TileKind.STACKER_SMALL):
        if base.tiles.get(kind, 0):
            counts[kind] = base.tiles[kind]
    return ",".join(f"{k.name}={n}" for k, n in counts.items())


@dataclass(frozen=True)
class Plan:
    rounds: tuple[Round, ...]
    repeat: bool
    seed: int

    def round_at(self, i: int) -> Round | None:
        """Round `i` (from 0) as deliver will run it, its palette drawn; None past the
        end of a plan run once."""
        if not self.repeat and i >= len(self.rounds):
            return None
        rnd = self.rounds[i % len(self.rounds)]
        if rnd.random_palette:
            pieces = random_palette(random.Random(f"{self.seed}:{i}"))
            rnd = replace(rnd, args=(*rnd.args, "--pieces", pieces))
        return rnd


def parse_round(entry: object, where: str) -> Round:
    """One plan entry as a Round, or a ValueError saying what is wrong with it."""
    if not isinstance(entry, dict):
        raise ValueError(f"{where}: a round is a JSON object")
    unknown = set(entry) - ROUND_KEYS
    if unknown:
        raise ValueError(f"{where}: unknown key(s) {sorted(unknown)}")
    args = entry.get("args", [])
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
        raise ValueError(f"{where}: args is a list of deliver's flags, as strings")
    owned = RUNNER_FLAGS & {a.split("=", 1)[0] for a in args}
    if owned:
        raise ValueError(f"{where}: {sorted(owned)} belong to the runner")
    rnd = Round(
        name=str(entry.get("name", where)),
        args=tuple(args),
        min_handed_out=entry.get("min_handed_out", 1),
        min_verified=entry.get("min_verified", 0),
        random_palette=entry.get("random_palette", False),
    )
    for key in ("min_handed_out", "min_verified"):
        value = getattr(rnd, key)
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ValueError(f"{where}: {key} is a whole number, 0 or more")
    if not isinstance(rnd.random_palette, bool):
        raise ValueError(f"{where}: random_palette is true or false")
    check_args(rnd, where)
    return rnd


def check_args(rnd: Round, where: str) -> None:
    """deliver's parser takes the round's flags, and its palette parses."""
    try:
        parsed = build_parser().parse_args(list(rnd.args))
    except SystemExit:
        raise ValueError(f"{where}: deliver refuses {list(rnd.args)}") from None
    if parsed.pieces is not None:
        if rnd.random_palette:
            raise ValueError(f"{where}: random_palette draws --pieces itself")
        parse_pieces(parsed.pieces)


def load_plan(path: Path | None, *, repeat: bool, seed: int) -> Plan:
    """The plan file's rounds, or the default rotation, repeating."""
    if path is None:
        return Plan(DEFAULT_ROTATION, True, seed)
    entries = json.loads(path.read_text())
    if not isinstance(entries, list) or not entries:
        raise ValueError(f"{path}: a plan is a non-empty JSON list of rounds")
    rounds = tuple(parse_round(e, f"round {i}") for i, e in enumerate(entries, 1))
    return Plan(rounds, repeat, seed)


# --- reading a round from deliver's own files ----------------------------------------

SWAP_USED = re.compile(r"used\s*=\s*([\d.]+)([KMG])")


def parse_swap_used_mb(text: str) -> float:
    """MiB of swap used, from `sysctl -n vm.swapusage`."""
    found = SWAP_USED.search(text)
    if found is None:
        raise ValueError(f"no 'used =' in {text.strip()!r}")
    return float(found.group(1)) * {"K": 1 / 1024, "M": 1.0, "G": 1024.0}[found.group(2)]


def read_swap_mb() -> float:
    run = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True,
                         check=True)
    return parse_swap_used_mb(run.stdout)


MEMORY_FREE = re.compile(r"free percentage:\s*(\d+(?:\.\d+)?)\s*%")


def parse_memory_free_pct(text: str) -> float:
    """The percentage from `memory_pressure`'s last line."""
    found = MEMORY_FREE.search(text)
    if found is None:
        raise ValueError(f"no 'free percentage' in {text.strip()[-80:]!r}")
    return float(found.group(1))


def read_memory_free_pct() -> float | None:
    """System-wide memory free, percent; None if it cannot be read. Only swap decides
    a stop, so this never raises."""
    try:
        run = subprocess.run(["memory_pressure"], capture_output=True, text=True,
                             check=True, timeout=30)
        return parse_memory_free_pct(run.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def run_deliver(argv: list[str], log: Path) -> int:
    """deliver in a subprocess from the repo root, its output into `log`."""
    with log.open("w") as stream:
        return subprocess.run([sys.executable, "-m", "scripts.deliver", *argv], cwd=REPO,
                              stdout=stream, stderr=subprocess.STDOUT, check=False).returncode


def _json(path: Path) -> object:
    return json.loads(path.read_text()) if path.is_file() else None


def count_uploads(folder: Path) -> int:
    """Uploads from deliver's own record: uploads.json, else deliver.json's or
    played.json's rows."""
    uploads = _json(folder / "uploads.json")
    if isinstance(uploads, dict):
        return len(uploads["uploaded"])
    manifest = _json(folder / "deliver.json")
    if isinstance(manifest, dict):
        return len(manifest.get("rows", []))
    played = _json(folder / "played.json")
    return len(played) if isinstance(played, list) else 0


def grader_alarm(manifest: dict) -> bool:
    """A grader check ran and failed: the control loaded and rendered wrong, or the
    planted miss played and was not rejected. A check that could not run (its load
    failed) is the boot's fault. A manifest without per-check problems is an alarm:
    unsure is a stop."""
    control = manifest.get("control") or {}
    miss = manifest.get("planted_miss") or {}
    if "problems" not in control or "problems" not in miss:
        return True
    control_ran = control.get("error") is None
    miss_ran = miss.get("verdict") != "no run"
    return bool((control_ran and control["problems"]) or (miss_ran and miss["problems"]))


@dataclass(frozen=True)
class Reading:
    outcome: Outcome
    detail: str
    uploads: int
    handed_out: list[dict[str, str]] = field(default_factory=list)


def read_round(folder: Path, exit_code: int | None) -> Reading:
    """What a round came to, from its folder and deliver's exit code (None: it never
    returned)."""
    uploads = count_uploads(folder)
    manifest = _json(folder / "deliver.json")
    if isinstance(manifest, dict):
        grader = str(manifest.get("grader", ""))
        if grader.startswith("failed"):
            if grader_alarm(manifest):
                return Reading(Outcome.GRADER_ALARM, grader, uploads)
            return Reading(Outcome.DEAD_BOOT, f"the boot could not run its grader: {grader}",
                           uploads)
        unverified = set(manifest.get("unverified", []))
        handed = [{"code": c, "label": UNVERIFIED if c in unverified else VERIFIED}
                  for c in manifest.get("delivered", [])]
        return Reading(Outcome.PLAYED, f"deliver exit {exit_code}, grader {grader}", uploads,
                       handed)
    if exit_code is None:
        return Reading(Outcome.INTERRUPTED, "the round never finished", uploads)
    if exit_code == EXIT_SHORT and uploads == 0:
        return Reading(Outcome.NO_ROUTE, "no VALID route for these settings", 0)
    record = _json(folder / "uploads.json")
    all_up = isinstance(record, dict) and len(record["uploaded"]) == record["candidates"]
    if all_up and not (folder / "played.json").is_file():
        return Reading(Outcome.DEAD_BOOT,
                       f"deliver exit {exit_code} in its boot, before played.json", uploads)
    return Reading(Outcome.ERROR, f"deliver exit {exit_code} with no deliver.json", uploads)


@dataclass(frozen=True)
class RoundResult:
    index: int  # from 1
    name: str
    args: list[str]
    folder: str
    started: str
    seconds: float
    exit_code: int | None
    outcome: Outcome
    detail: str
    uploads: int
    handed_out: list[dict[str, str]]
    min_handed_out: int
    min_verified: int
    met: bool | None  # None: the round is not judged on its outcome
    plays: int  # candidates at most, plus the grader's two: what the time scales by
    # Read before the boot (s58-t31); None on rounds from older night.json files.
    swap_mb: float | None = None
    memory_free_pct: float | None = None
    read_at: str | None = None


def outcome_met(rnd: Round, reading: Reading) -> bool | None:
    """Did the round meet its declared outcome? None for a round that never got to
    try: a dead boot, no route, an interruption, a grader alarm (which stops anyway)."""
    match reading.outcome:
        case Outcome.PLAYED:
            verified = sum(1 for h in reading.handed_out if h["label"] == VERIFIED)
            return (len(reading.handed_out) >= rnd.min_handed_out
                    and verified >= rnd.min_verified)
        case Outcome.ERROR:
            return False
        case _:
            return None


# --- the stop rules ------------------------------------------------------------------


def estimate_seconds(rnd: Round, done: Sequence[RoundResult]) -> float:
    """The round's time: the model above, or tonight's slowest pace if slower."""
    plays = rnd.uploads_at_most + GRADER_PLAYS
    model = ROUND_FIXED_S + PLAY_S * plays
    pace = max((r.seconds / r.plays for r in done if r.outcome is Outcome.PLAYED and r.plays),
               default=0.0)
    return max(model, pace * plays)


def stop_before(rnd: Round, done: Sequence[RoundResult], now: datetime, until: datetime,
                swap_mb: Callable[[], float], *,
                swap_limit_mb: float = SWAP_LIMIT_MB) -> tuple[Stop, str] | None:
    """A rule that keeps this round from starting: window, upload cap, swap."""
    need = estimate_seconds(rnd, done)
    if now + timedelta(seconds=need) > until:
        return Stop.TIME, (f"round {rnd.name} needs about {need / 60:.0f} min "
                           f"and the window ends {until:%H:%M}")
    used = sum(r.uploads for r in done)
    if used + rnd.uploads_at_most > UPLOAD_CAP:
        return Stop.UPLOADS, (f"{used} uploaded tonight; round {rnd.name} may upload "
                              f"{rnd.uploads_at_most}, past {UPLOAD_CAP}")
    try:
        swap = swap_mb()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        return Stop.SWAP, f"swap unreadable before the boot: {exc}"
    if swap > swap_limit_mb:
        return Stop.SWAP, (f"swap used {swap / 1024:.2f} GB before the boot, "
                           f"limit {swap_limit_mb / 1024:g} GB")
    return None


def stop_after(done: Sequence[RoundResult]) -> tuple[Stop, str] | None:
    """A rule the rounds so far have met: grader alarm, dead boots, missed twice."""
    if not done:
        return None
    if done[-1].outcome is Outcome.GRADER_ALARM:
        return Stop.GRADER, f"round {done[-1].index}: {done[-1].detail}"
    booted = [r for r in done if r.outcome in BOOTED][-DEAD_BOOTS_IN_A_ROW:]
    if (len(booted) == DEAD_BOOTS_IN_A_ROW
            and all(r.outcome is Outcome.DEAD_BOOT for r in booted)):
        return Stop.DEAD_BOOTS, "rounds " + ", ".join(str(r.index) for r in booted)
    judged = [r for r in done if r.met is not None][-MISSES_IN_A_ROW:]
    if len(judged) == MISSES_IN_A_ROW and not any(r.met for r in judged):
        return Stop.MISSED_TWICE, "; ".join(
            f"round {r.index} {r.name}: {len(r.handed_out)} handed out, "
            f"{r.min_handed_out} declared" for r in judged)
    return None


# --- the night ------------------------------------------------------------------------


@dataclass
class Night:
    folder: Path
    plan: Plan
    until: datetime
    started: str
    rounds: list[RoundResult] = field(default_factory=list)
    running: dict[str, object] | None = None
    resumes: list[dict[str, object]] = field(default_factory=list)
    stopped: dict[str, object] | None = None
    # D132's 5 GB unless Colby grants a night another (s58: 10 GB, one night; s58-t27).
    swap_limit_mb: float = SWAP_LIMIT_MB

    @property
    def path(self) -> Path:
        return self.folder / "night.json"

    def to_json(self) -> dict[str, object]:
        return {
            "started": self.started,
            "until": self.until.isoformat(timespec="minutes"),
            "seed": self.plan.seed,
            "repeat": self.plan.repeat,
            "plan": [{**asdict(r), "args": list(r.args)} for r in self.plan.rounds],
            "upload_cap": UPLOAD_CAP,
            "uploads": sum(r.uploads for r in self.rounds),
            "swap_limit_mb": self.swap_limit_mb,
            "handed_out": [{**h, "round": r.index} for r in self.rounds for h in r.handed_out],
            "rounds": [asdict(r) for r in self.rounds],
            "running": self.running,
            "resumes": self.resumes,
            "stopped": self.stopped,
        }

    def write(self) -> None:
        """night.json, replaced whole, so a crash mid-write leaves the last good one."""
        self.folder.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name("night.json.tmp")
        tmp.write_text(json.dumps(self.to_json(), indent=2) + "\n")
        os.replace(tmp, self.path)

    @classmethod
    def load(cls, folder: Path) -> Night:
        data = json.loads((folder / "night.json").read_text())
        plan = Plan(tuple(Round(**{**r, "args": tuple(r["args"])}) for r in data["plan"]),
                    data["repeat"], data["seed"])
        rounds = [RoundResult(**{**r, "outcome": Outcome(r["outcome"])})
                  for r in data["rounds"]]
        return cls(folder, plan, datetime.fromisoformat(data["until"]), data["started"],
                   rounds, data.get("running"), data.get("resumes", []), data.get("stopped"),
                   data.get("swap_limit_mb", SWAP_LIMIT_MB))


def window_end(hhmm: str, start: datetime) -> datetime:
    """The next HH:MM after `start`."""
    hour, _, minute = hhmm.partition(":")
    end = start.replace(hour=int(hour), minute=int(minute), second=0, microsecond=0)
    return end if end > start else end + timedelta(days=1)


def fresh_folder(root: Path, at: datetime) -> Path:
    """A deliver folder named by its start time, a second later if that one is taken."""
    while (root / at.strftime("%Y%m%d-%H%M%S")).exists():
        at += timedelta(seconds=1)
    return root / at.strftime("%Y%m%d-%H%M%S")


DeliverRunner = Callable[[list[str], Path], int]


def finish_round(night: Night, i: int, rnd: Round, folder: Path, started: datetime,
                 exit_code: int | None, now: datetime) -> RoundResult:
    reading = read_round(folder, exit_code)
    before = (night.running or {}).get("before")
    before = before if isinstance(before, dict) else {}
    result = RoundResult(
        index=i + 1, name=rnd.name, args=list(rnd.args), folder=str(folder),
        started=started.isoformat(timespec="seconds"),
        seconds=round((now - started).total_seconds(), 1), exit_code=exit_code,
        outcome=reading.outcome, detail=reading.detail, uploads=reading.uploads,
        handed_out=reading.handed_out, min_handed_out=rnd.min_handed_out,
        min_verified=rnd.min_verified, met=outcome_met(rnd, reading),
        plays=rnd.uploads_at_most + GRADER_PLAYS,
        swap_mb=before.get("swap_mb"), memory_free_pct=before.get("memory_free_pct"),
        read_at=before.get("read_at"),
    )
    night.rounds.append(result)
    night.running = None
    night.write()
    return result


def summary(result: RoundResult, night: Night) -> str:
    verified = sum(1 for h in result.handed_out if h["label"] == VERIFIED)
    met = {True: "met", False: "MISSED", None: "not judged"}[result.met]
    return (f"round {result.index} {result.name}: {result.outcome}; "
            f"{len(result.handed_out)} handed out ({verified} verified), "
            f"declared {result.min_handed_out}: {met}; {result.uploads} uploads "
            f"({sum(r.uploads for r in night.rounds)} tonight); "
            f"{result.seconds / 60:.1f} min; {result.detail}")


def recording(swap_mb: Callable[[], float], into: dict[str, object]) -> Callable[[], float]:
    """swap_mb, noting each value it reads: the rule and the record see the same number."""
    def read() -> float:
        into["swap_mb"] = value = swap_mb()
        return value
    return read


def run_night(night: Night, *, since: int, deliver: DeliverRunner,
              swap_mb: Callable[[], float], now: Callable[[], datetime],
              deliver_root: Path, out: Callable[[str], None],
              memory_free: Callable[[], float | None] = lambda: None) -> Stop:
    """Rounds until a stop rule; `since` is the first round the after-round rules
    count (a resume restarts them)."""
    i = len(night.rounds)
    stop_reading: dict[str, object] | None = None
    while True:
        stop = stop_after(night.rounds[since:])
        if stop is not None:
            break
        rnd = night.plan.round_at(i)
        if rnd is None:
            stop = Stop.PLAN_DONE, f"{i} rounds"
            break
        before: dict[str, object] = {"swap_mb": None, "memory_free_pct": None,
                                     "read_at": now().isoformat(timespec="seconds")}

        try:
            before["memory_free_pct"] = memory_free()
        except Exception:  # only swap decides a stop
            before["memory_free_pct"] = None
        stop = stop_before(rnd, night.rounds, now(), night.until,
                           recording(swap_mb, before),
                           swap_limit_mb=night.swap_limit_mb)
        if stop is not None:
            stop_reading = before
            break
        started = now()
        folder = fresh_folder(deliver_root, started)
        night.running = {"index": i + 1, "folder": str(folder),
                         "started": started.isoformat(timespec="seconds"),
                         "before": before,
                         "round": {**asdict(rnd), "args": list(rnd.args)}}
        night.write()
        out(f"round {i + 1} {rnd.name}: deliver {shlex.join(rnd.args)} -> {folder}")
        try:
            code = deliver([*rnd.args, "--out", str(folder)],
                           night.folder / f"round_{i + 1:02d}.log")
        except KeyboardInterrupt:
            finish_round(night, i, rnd, folder, started, None, now())
            stop = Stop.INTERRUPTED, f"round {i + 1}"
            break
        result = finish_round(night, i, rnd, folder, started, code, now())
        out(summary(result, night))
        i += 1
    reason, detail = stop
    night.stopped = {"reason": reason.value, "detail": detail,
                     "at": now().isoformat(timespec="seconds")}
    if stop_reading is not None:
        night.stopped["before"] = stop_reading
    night.write()
    out(f"stopped: {reason.value}: {detail}")
    out(f"night: {night.path}")
    return reason


def dry_run(night: Night, start: datetime, command: str, out: Callable[[str], None]) -> None:
    """The rounds that fit the window and the cap by estimate, and the command."""
    at, uploads, i = start, sum(r.uploads for r in night.rounds), len(night.rounds)
    first = i
    while i - first < 500:
        rnd = night.plan.round_at(i)
        if rnd is None:
            break
        need = estimate_seconds(rnd, [])
        if at + timedelta(seconds=need) > night.until or uploads + rnd.uploads_at_most > UPLOAD_CAP:
            break
        declared = f"min_handed_out {rnd.min_handed_out}" + (
            f", min_verified {rnd.min_verified}" if rnd.min_verified else "")
        out(f"round {i + 1} {rnd.name} at {at:%H:%M}: deliver {shlex.join(rnd.args)}; "
            f"declared {declared}; up to {rnd.uploads_at_most} uploads; "
            f"~{need / 60:.0f} min")
        at += timedelta(seconds=need)
        uploads += rnd.uploads_at_most
        i += 1
    kind = "repeating" if night.plan.repeat else "run once"
    out(f"{i - first} round(s) fit by estimate before {night.until:%Y-%m-%d %H:%M} "
        f"({len(night.plan.rounds)} in the plan, {kind}); up to {uploads} of "
        f"{UPLOAD_CAP} uploads; swap is read before each boot, limit "
        f"{night.swap_limit_mb / 1024:g} GB")
    out("run it with:")
    out(f"  {command}")


def night_command(argv: Sequence[str]) -> str:
    """The command the main session runs: these flags, no --dry-run, under caffeinate."""
    kept = [a for a in argv if a != "--dry-run"]
    return shlex.join(["caffeinate", "-di", "uv", "run", "python", "-m", "scripts.night",
                       *kept])


def main(
    argv: list[str] | None = None,
    *,
    deliver: DeliverRunner = run_deliver,
    swap_mb: Callable[[], float] = read_swap_mb,
    memory_free: Callable[[], float | None] = read_memory_free_pct,
    now: Callable[[], datetime] = datetime.now,
    night_root: Path = NIGHT_ROOT,
    deliver_root: Path = DELIVER_ROOT,
    out: Callable[[str], None] = lambda line: print(line, flush=True),
) -> int:
    argv = sys.argv[1:] if argv is None else argv
    parser = argparse.ArgumentParser(prog="night", description=__doc__.splitlines()[0])
    parser.add_argument("--plan", type=Path, default=None,
                        help="a JSON list of rounds (default: the built-in rotation)")
    parser.add_argument("--repeat", action="store_true",
                        help="run the plan again until a stop rule ends the night")
    parser.add_argument("--until", default=None, help="HH:MM, the end of the window")
    parser.add_argument("--seed", type=int, default=None,
                        help="seed for random palettes (default: the night's stamp)")
    parser.add_argument("--resume", type=Path, default=None,
                        help="a night folder: carry on from its night.json")
    parser.add_argument("--swap-limit-gb", type=float, default=None,
                        help="swap limit before a boot (default: D132's 5 GB; another value "
                             "only when Colby grants that night an exception); kept in night.json")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the schedule and the command; run nothing")
    args = parser.parse_args(argv)
    if args.until is not None and not re.fullmatch(r"([01]?\d|2[0-3]):[0-5]\d", args.until):
        parser.error(f"--until {args.until!r} is not HH:MM")
    start = now()
    if args.resume is not None:
        if args.plan is not None or args.seed is not None or args.repeat:
            parser.error("--resume takes its plan from night.json")
        night = Night.load(args.resume)
        if args.until is not None:
            night.until = window_end(args.until, start)
    else:
        if args.until is None:
            parser.error("--until is required: every night has a window (D132)")
        seed = args.seed if args.seed is not None else int(start.strftime("%Y%m%d%H%M%S"))
        try:
            plan = load_plan(args.plan, repeat=args.repeat, seed=seed)
        except (OSError, ValueError) as exc:
            parser.error(f"--plan: {exc}")
        night = Night(night_root / start.strftime("%Y%m%d-%H%M%S"), plan,
                      window_end(args.until, start), start.isoformat(timespec="seconds"))
    if args.swap_limit_gb is not None:
        if args.swap_limit_gb <= 0:
            parser.error("--swap-limit-gb must be positive")
        night.swap_limit_mb = args.swap_limit_gb * 1024
    if args.dry_run:
        dry_run(night, start, night_command(argv), out)
        return 0
    if night.running is not None:  # the runner died mid-round: record what it left
        left = night.running
        fields = dict(left["round"])  # type: ignore[call-overload]
        rnd = Round(**{**fields, "args": tuple(fields["args"])})
        finish_round(night, int(left["index"]) - 1, rnd,  # type: ignore[call-overload]
                     Path(str(left["folder"])), datetime.fromisoformat(str(left["started"])),
                     None, start)
    if args.resume is not None:
        night.resumes.append({"at": start.isoformat(timespec="seconds"),
                              "after_round": len(night.rounds)})
        night.stopped = None
    night.write()
    out(f"night: {night.path} until {night.until:%Y-%m-%d %H:%M}")
    stop = run_night(night, since=len(night.rounds) if args.resume else 0, deliver=deliver,
                     swap_mb=swap_mb, now=now, deliver_root=deliver_root, out=out,
                     memory_free=memory_free)
    return EXIT_CODES[stop]


if __name__ == "__main__":
    raise SystemExit(main())
