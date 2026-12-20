# scripts/night.py
"""A night of deliver and probe rounds, run unattended under D132's stop rules (s58-t2, t53).

    caffeinate -di uv run python -m scripts.night --until 06:30
    caffeinate -di uv run python -m scripts.night --plan plan.json --until 06:30 [--repeat]
    uv run python -m scripts.night --plan plan.json --until 06:30 --dry-run
    caffeinate -di uv run python -m scripts.night --resume screenshots/night/<stamp>

`caffeinate -di` holds the display awake for the night's lifetime: a locked screen
throttles the emulator (environment.md, Gotchas). `--dry-run` prints the schedule and
the command to run, and touches nothing.

A round is one of two kinds, and each boots the emulator once.

A deliver round runs `scripts.deliver` as a subprocess, in a folder the runner names
under screenshots/deliver/ before it starts (so `night_coverage` and `deliver --cover`
count it, and a round that dies still has a known folder), with its output in
round_NN.log beside night.json.

A probe round plays share codes uploaded before the night (measurement boards) with
`scripts.probe_finish_frames --link`. Its progress goes to round_NN.log and its results
(the JSON the probe prints last) to round_NN_probe.json. The frames go where the probe
puts them, under screenshots/finish_frames/, and the round records which folders. If
any play loaded, the round's judge then reads them, its output in round_NN_judge.txt.
A probe round uploads nothing.

A plan is a JSON list of rounds, run once in order: finishing it is a limits night's
finish line. `--repeat` runs it again and again, a go-crazy night. Without `--plan`
the default rotation (`DEFAULT_ROTATION`) repeats. One deliver round:

    {"name": "rails",
     "args": ["--rails", "--max-rails", "2", "--count", "4", "--candidates", "8"],
     "min_handed_out": 4, "min_verified": 0, "random_palette": false}

`args` are deliver's own flags, checked against its parser before the night starts;
`--out`, `--dry-run`, `--no-controls` and `--seed` belong to the runner and are
refused. The declared outcome: at least `min_handed_out` codes handed out (verified or
unverified valid, D134), `min_verified` of them verified. Every deliver round runs with
`--seed`, the night's seed times 1000 plus the round's number, so two rounds with the
same flags draw different courses (s59-t2: s58's round 6 replayed round 3's ten) and a
resume draws the same ones. `random_palette` adds a `--pieces` palette drawn from
Colby's set, seeded by the night's seed and the round's number, so a resume draws the
same one.

One probe round, told apart by its `probe` key:

    {"name": "rail-edge", "probe": ["ABCDE12345", "FGHIJ67890"], "runs": 2,
     "judge": "scripts.probe_rail_limit --judge",
     "declared": "(2, 36) not drawn, (3, 29) drawn"}

`probe` is share codes, each played `runs` times (default 1), the codes alternating.
`judge` (optional) is a scripts module and its flags, never `--upload`. `declared` says
what the round expects, written before it runs (#53). The runner cannot read a judge's
prose, so a probe round is never judged on its outcome: `declared` sits in night.json
beside the judge's output, for the morning.

Stop rules (D132, with Colby's s59 swap rule), each with its reason in night.json:

- before a round: the time window (`--until`, against the round's estimated time,
  which scales with its plays); the upload cap (750 a night, counted from each deliver
  round's uploads.json, deliver's own record; the next round's candidates must fit
  under it, and a probe round has none); battery power (`pmset -g batt`, read before
  every boot, a resume's included: on 2026-12-18 a night ran the battery to 1% and the
  Mac hibernated for 82 minutes, which `caffeinate -di` does not prevent, s59-t50). An
  unreadable reading is recorded, printed as one line (s59-t61) and stops nothing;
- after a round: a grader alarm (deliver exit 5 where a grader check ran and
  failed: the control, the planted miss or the planted level miss; or exit 5 with no
  readable deliver.json, since unsure is a stop, s59-t40); two checks not
  loaded with no round played between (below, s59-t33, t37); a deliver round's
  declared outcome missed twice running;
- three dead boots in a row, of either kind, with no round played between (a check
  not loaded neither counts nor ends the run, s59-t37): at the plan's end they stop
  the night, since nothing is left to boot. Otherwise the window, the upload cap and
  battery power are checked as before a round, then a swap wait starts (Colby, s59,
  call 1): swap (`sysctl -n vm.swapusage`'s `used =`) and free memory are read at once
  and then every 5 minutes for up to an hour, each check written to night.json's
  `swap_waits`.
  Swap at 10 GB or less resumes the night and restarts the dead-boot count; swap still
  over 10 GB, or unreadable, at the hour stops it. The window still ends the night
  during a wait.
- three more dead boots in a row after a wait resumed the night, with no round played
  since, stop it with no second wait (s59-t11): the wait did not cure them, so swap is
  not what kills these boots (an app update that preflight refuses, say). This is
  D132's three-dead-boots stop, kept for the dead boots Colby's wait cannot help.

Swap no longer stops a boot (D132's 5 GB stop is gone): it is read before every boot
and recorded with free memory, the load averages and the power reading, and decides
nothing there.

A dead boot is a round whose boot could not do its job. For deliver: it died after
its uploads and before played.json, exited 5 with only load failures, or its grader
passed and none of its candidates played. For a probe round: it printed no results,
or none of its plays loaded. A dead boot is never a grader alarm, and it neither meets
nor misses a declared outcome, so dead boots reach the swap wait before any other
rule can stop the night on them. A deliver round with no VALID route (deliver exit 3
before any upload) neither boots nor misses. A judge that exits non-zero is recorded
in its round and stops nothing: the frames are kept, so it can be run again by hand.

Each dead boot records its `cause` (s59-t33, Colby's morning item 4): the cause of
the boot's first failed attempt, `scripts.boot_cause`'s classification of its error
and the phone's log, beside that attempt's `evidence` file. A boot with no record of
why is `unknown`, and so is a play record that does not parse (s59-t37). One exit-5
round is not a dead boot: the control played and passed, a planted check did not run
for a reason about that one course, and a candidate played after it (it loaded and
its play started; one whose play never started did not play, s59-t40). Either the check
would not load (a refused screen, a loading screen, a course that never settled:
`Cause.whole_boot` false, every try), or it loaded and its run was not judged, as play
never started or had not ended (s59-t37: deliver no longer passes it). That round is
`check not loaded`: it hands nothing out and is not judged on its outcome. Its cause
is the check's first failed try's, or `unknown` when it had none. It is no dead boot,
and it does not end a run of dead boots either: only a round that played does
(s59-t37). Two of them with no round played between stop the night with the codes
and the screens, whatever dead boots or swap wait came between. Every other exit-5
round with a check that did not run is a dead boot, whatever its cause: it feeds the
swap wait as before.

night.json is rewritten when the night starts, when a round starts, after every round
and at every swap check, so a crash loses no finished round. `--resume` carries on
from it: uploads and the window carry over; the dead-boot and missed-outcome counts
restart, and so does the rule against a second wait, since a resume is someone
deciding to go on. A swap wait the runner died in is closed as interrupted. A
night.json from before s59 (with `swap_limit_mb`) resumes under the s59 rule.

Every path night.json holds (a deliver round's folder, a probe round's results, judge
output and frames) is relative to the night folder (s59-t19), so a night copied to
another checkout with its screenshots/ still finds its rounds. An s58 night.json holds
absolute paths; `resolve_path` reads both, and a resume keeps each as it was written.

Exit 0 when the window, the upload cap or the plan ends the night; 4 dead boots (at
the plan's end, still there after an hour's swap wait, or back with no played round
after a wait); 5 grader alarm; 6 missed twice; 7 a planted check that did not load
twice running (s59-t33); 8 on battery power before a boot (s59-t50); 130
interrupted; 2 usage. (3 was D132's swap stop before a boot, retired in s59.)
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
import time
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta
from enum import StrEnum
from pathlib import Path
from typing import Any, ClassVar

from scripts.boot_cause import Cause, failed_attempts, first_failure
from scripts.deliver import (
    EXIT_GRADER_FAILED,
    EXIT_SHORT,
    build_parser,
    did_not_run,
    play_record,
    play_records,
)
from scripts.deliver import OUT as DELIVER_ROOT
from scripts.night_coverage import mark_lists
from scripts.probe_finish_frames import OUT as FRAMES_ROOT
from scripts.render_door import SHARE_CODE
from traxgen.__main__ import parse_pieces
from traxgen.android import DEFAULT_SCREENSHOT_DIR, FinishStatus
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.trail import FinishLabel
from traxgen.types import TileKind

NIGHT_ROOT = Path(DEFAULT_SCREENSHOT_DIR) / "night"
REPO = Path(__file__).resolve().parents[1]

UPLOAD_CAP = 750  # D132
DEAD_BOOTS_IN_A_ROW = 3  # D132
MISSES_IN_A_ROW = 2  # D132
CHECKS_NOT_LOADED_IN_A_ROW = 2  # Colby, s59 morning item 4

# Colby's s59 swap rule (s59-colby-calls.md, call 1): after three dead boots in a row,
# swap is read every 5 minutes for up to an hour. "Too high" is over 10 GB, the figure
# of his one-night exception (s58-t27), in the MiB sysctl reports.
SWAP_LINE_MB = 10 * 1024
SWAP_CHECK_EVERY = timedelta(minutes=5)
SWAP_WAIT_FOR = timedelta(hours=1)
SWAP_RULE = (f"swap: read before each boot, never a stop there; after "
             f"{DEAD_BOOTS_IN_A_ROW} dead boots in a row, read every "
             f"{SWAP_CHECK_EVERY.seconds // 60} min for up to "
             f"{SWAP_WAIT_FOR.seconds // 3600} h: {SWAP_LINE_MB // 1024} GB or less resumes "
             f"the night, still over {SWAP_LINE_MB // 1024} GB at the hour stops it; "
             f"{DEAD_BOOTS_IN_A_ROW} more dead boots before a round plays stop it with no "
             f"second wait")

# A round's time. The 16 deliver folders of s55 on disk, folder creation to
# deliver.json: 4 candidates 214-345 s, 6 330-369 s, 8 428-471 s, about 46 s a
# candidate plus 78 s. They played no control or planted miss (s55-t73 came after),
# and the folder appears only after the search, which `--cover` stretches by up to
# ~100 s (s57-t18). So the estimate rounds up: 120 s fixed and 60 s a play, the
# grader's plays included; a slower round tonight raises it. A probe round has no
# search and its own judge; the same model holds it, by its plays.
ROUND_FIXED_S = 120
PLAY_S = 60
GRADER_PLAYS = 3  # the control, the planted miss, the planted level miss (s58-t20)

VERIFIED = FinishLabel.VERIFIED.value
UNVERIFIED = FinishLabel.UNVERIFIED_VALID.value
# One handed-out code in night.json: "code", "label", and a bool per mark (s59).
HandOut = dict[str, str | bool]

# Flags the runner owns: a deliver round may not set them.
RUNNER_FLAGS = frozenset({"--out", "--dry-run", "--no-controls", "--seed"})
DELIVER_KEYS = frozenset({"name", "args", "min_handed_out", "min_verified", "random_palette"})
PROBE_KEYS = frozenset({"name", "probe", "runs", "judge", "declared"})

# Beside night.json, per round.
LOG = ".log"
PROBE_RESULTS = "_probe.json"
JUDGE_OUTPUT = "_judge.txt"


class Outcome(StrEnum):
    """What one round came to."""

    PLAYED = "played"  # the boot played (and deliver's grader checked itself)
    NO_ROUTE = "no route"  # no VALID route: nothing uploaded, no boot
    DEAD_BOOT = "dead boot"  # the boot could not run its grader, or load a probe's codes
    GRADER_ALARM = "grader alarm"  # a grader check ran and failed
    # The control played and passed, but a planted check would not load, for a cause
    # about that one course (boot_cause, D1 to D3), or loaded and its run was not judged
    # (s59-t37); a candidate played after it (s59-t33).
    CHECK_NOT_LOADED = "check not loaded"
    ERROR = "error"  # deliver failed outside its boot
    INTERRUPTED = "interrupted"  # the round never finished


BOOTED = frozenset({Outcome.PLAYED, Outcome.DEAD_BOOT, Outcome.GRADER_ALARM,
                    Outcome.CHECK_NOT_LOADED})


class Stop(StrEnum):
    TIME = "time window"
    UPLOADS = "upload cap"
    PLAN_DONE = "plan finished"
    DEAD_BOOTS = "dead boots"  # three in a row that no swap wait cleared; the detail says why
    GRADER = "grader alarm"
    MISSED_TWICE = "declared outcome missed twice running"
    CHECK_NOT_LOADED = "a planted check did not load twice running"
    ON_BATTERY = "on battery power"  # s59-t50
    INTERRUPTED = "interrupted"


EXIT_CODES: dict[Stop, int] = {
    Stop.TIME: 0, Stop.UPLOADS: 0, Stop.PLAN_DONE: 0,
    Stop.DEAD_BOOTS: 4, Stop.GRADER: 5, Stop.MISSED_TWICE: 6, Stop.CHECK_NOT_LOADED: 7,
    Stop.ON_BATTERY: 8, Stop.INTERRUPTED: 130,
}


@dataclass(frozen=True)
class DeliverRound:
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
        return int(parsed.candidates if parsed.candidates is not None else 2 * parsed.count)

    @property
    def plays(self) -> int:
        """Its candidates and the grader's."""
        return self.uploads_at_most + GRADER_PLAYS

    def plan_line(self) -> str:
        declared = f"min_handed_out {self.min_handed_out}" + (
            f", min_verified {self.min_verified}" if self.min_verified else "")
        return (f"deliver {shlex.join(self.args)}; declared {declared}; "
                f"up to {self.uploads_at_most} uploads")


@dataclass(frozen=True)
class ProbeRound:
    """Share codes played in one boot, `runs` times each, then read by a judge."""

    name: str
    probe: tuple[str, ...]
    declared: str
    runs: int = 1
    judge: str | None = None

    uploads_at_most: ClassVar[int] = 0  # its boards were uploaded before the night

    @property
    def plays(self) -> int:
        return len(self.probe) * self.runs

    @property
    def probe_argv(self) -> list[str]:
        """probe_finish_frames' arguments: by link, always (D094)."""
        return ["--link", "--runs", str(self.runs), *self.probe]

    def plan_line(self) -> str:
        judge = f", then {self.judge}" if self.judge else ", no judge"
        return (f"probe {shlex.join(self.probe)} x{self.runs}{judge}; "
                f"declared {self.declared!r}; {self.plays} plays, no uploads")


Round = DeliverRound | ProbeRound


DEFAULT_ROTATION: tuple[DeliverRound, ...] = (
    DeliverRound("cover", ("--cover", "--count", "4", "--candidates", "8"), min_handed_out=4),
    DeliverRound("plain", ("--count", "4", "--candidates", "8"), min_handed_out=4),
    DeliverRound("rails", ("--rails", "--max-rails", "2", "--count", "4", "--candidates", "8"),
                 min_handed_out=4),
    DeliverRound("levels", ("--levels", "--count", "4", "--candidates", "8"), min_handed_out=4),
    DeliverRound("with-climb", ("--with-climb", "--count", "2", "--candidates", "4"),
                 min_handed_out=2),
    DeliverRound("palette", ("--count", "1", "--candidates", "4"), min_handed_out=1,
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
        """Round `i` (from 0) as it will run, a deliver round with its own `--seed` and,
        if asked, a drawn palette; None past the end of a plan run once."""
        if not self.repeat and i >= len(self.rounds):
            return None
        rnd = self.rounds[i % len(self.rounds)]
        if isinstance(rnd, DeliverRound):
            drawn = ("--seed", str(self.seed * 1000 + i + 1))
            if rnd.random_palette:
                drawn += ("--pieces", random_palette(random.Random(f"{self.seed}:{i}")))
            rnd = replace(rnd, args=(*rnd.args, *drawn))
        return rnd


def parse_round(entry: object, where: str) -> Round:
    """One plan entry as a round, or a ValueError saying what is wrong with it. An entry
    with `probe` is a probe round; any other is a deliver round, as in every plan
    before s58-t53."""
    if not isinstance(entry, dict):
        raise ValueError(f"{where}: a round is a JSON object")
    probe = "probe" in entry
    unknown = set(entry) - (PROBE_KEYS if probe else DELIVER_KEYS)
    if unknown:
        raise ValueError(f"{where}: unknown key(s) {sorted(unknown)} for a "
                         f"{'probe' if probe else 'deliver'} round")
    return parse_probe_round(entry, where) if probe else parse_deliver_round(entry, where)


def parse_deliver_round(entry: dict[str, Any], where: str) -> DeliverRound:
    args = entry.get("args", [])
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
        raise ValueError(f"{where}: args is a list of deliver's flags, as strings")
    owned = RUNNER_FLAGS & {a.split("=", 1)[0] for a in args}
    if owned:
        raise ValueError(f"{where}: {sorted(owned)} belong to the runner")
    rnd = DeliverRound(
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


def parse_probe_round(entry: dict[str, Any], where: str) -> ProbeRound:
    codes = entry["probe"]
    if (not isinstance(codes, list) or not codes
            or not all(isinstance(c, str) and SHARE_CODE.match(c) for c in codes)):
        raise ValueError(f"{where}: probe is a non-empty list of share codes")
    runs = entry.get("runs", 1)
    if not isinstance(runs, int) or isinstance(runs, bool) or runs < 1:
        raise ValueError(f"{where}: runs is a whole number, 1 or more")
    declared = entry.get("declared")
    if not isinstance(declared, str) or not declared.strip():
        raise ValueError(f"{where}: a probe round declares what it expects before it "
                         "runs (#53)")
    judge = entry.get("judge")
    if judge is not None:
        check_judge(judge, where)
    return ProbeRound(str(entry.get("name", where)), tuple(codes), declared, runs, judge)


def check_args(rnd: DeliverRound, where: str) -> None:
    """deliver's parser takes the round's flags, and its palette parses."""
    try:
        parsed = build_parser().parse_args(list(rnd.args))
    except SystemExit:
        raise ValueError(f"{where}: deliver refuses {list(rnd.args)}") from None
    if parsed.pieces is not None:
        if rnd.random_palette:
            raise ValueError(f"{where}: random_palette draws --pieces itself")
        parse_pieces(parsed.pieces)


def check_judge(judge: object, where: str) -> None:
    """A module under scripts/, with flags that upload nothing: the cap counts
    deliver's uploads only."""
    words = shlex.split(judge) if isinstance(judge, str) else []
    module = words[0] if words else ""
    path = REPO / "scripts" / f"{module.removeprefix('scripts.')}.py"
    if not re.fullmatch(r"scripts\.\w+", module) or not path.is_file():
        raise ValueError(f"{where}: judge {judge!r} is not a module under scripts/")
    if "--upload" in {w.split("=", 1)[0] for w in words}:
        raise ValueError(f"{where}: a judge uploads nothing")


def load_plan(path: Path | None, *, repeat: bool, seed: int) -> Plan:
    """The plan file's rounds, or the default rotation, repeating."""
    if path is None:
        return Plan(DEFAULT_ROTATION, True, seed)
    entries = json.loads(path.read_text())
    if not isinstance(entries, list) or not entries:
        raise ValueError(f"{path}: a plan is a non-empty JSON list of rounds")
    rounds = tuple(parse_round(e, f"round {i}") for i, e in enumerate(entries, 1))
    return Plan(rounds, repeat, seed)


def round_from_json(data: dict[str, Any]) -> Round:
    """A round as night.json holds it, checked when its plan was loaded."""
    if "probe" in data:
        return ProbeRound(**{**data, "probe": tuple(data["probe"])})
    return DeliverRound(**{**data, "args": tuple(data["args"])})


# --- reading a round from the files it left -------------------------------------------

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


def read_load_avg() -> list[float] | None:
    """The 1-, 5- and 15-minute load averages; None if they cannot be read. Recorded
    only: no stop rule uses it yet (s58-t64), so this never raises."""
    try:
        return [round(x, 2) for x in os.getloadavg()]
    except (OSError, AttributeError):
        return None


class PowerSource(StrEnum):
    """What the Mac draws from, as `pmset -g batt` names it (s59-t50)."""

    AC = "AC"
    BATTERY = "battery"


@dataclass(frozen=True)
class Power:
    source: PowerSource
    percent: int | None  # None: no battery line, as on a desktop Mac


# night.json's `power_source` when `pmset` would not say; null is a round from before
# s59-t50, so a resumed old night's rounds do not read as unreadable.
UNREADABLE = "unreadable"
POWER_SOURCE = re.compile(r"Now drawing from '(AC|Battery) Power'")
BATTERY_PCT = re.compile(r"(\d{1,3})%;")


def parse_power(text: str) -> Power:
    """The source and battery percent from `pmset -g batt`. Any other source, such as
    'UPS Power', or other text, is a ValueError."""
    found = POWER_SOURCE.search(text)
    if found is None:
        raise ValueError(f"no AC or battery source in {text.strip()[:80]!r}")
    source = PowerSource.AC if found.group(1) == "AC" else PowerSource.BATTERY
    pct = BATTERY_PCT.search(text)
    return Power(source, None if pct is None else int(pct.group(1)))


def read_power(
    *, run: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> Power:
    """`pmset -g batt`, parsed; a `pmset` that fails or hangs raises one of `READ_ERRORS`."""
    said = run(["pmset", "-g", "batt"], capture_output=True, text=True,
               check=True, timeout=30)
    return parse_power(said.stdout)


def power_words(source: str, percent: int | None) -> str:
    """`AC 100%`, `battery 41%`, or the source alone when there is no percent."""
    return source if percent is None else f"{source} {percent}%"


READ_ERRORS = (OSError, ValueError, subprocess.SubprocessError)


def read_or_none[T](read: Callable[[], T]) -> T | None:
    """`read()`, or None when the Mac will not say. Anything else is a bug and raises."""
    try:
        return read()
    except READ_ERRORS:
        return None


def gb(mb: float | None) -> str:
    return "unreadable" if mb is None else f"{mb / 1024:.2f} GB"


def run_module(argv: list[str], log: Path, results: Path | None = None) -> int:
    """`python -m <argv>` from the repo root: its output into `log`, or its stdout into
    `results` when given."""
    command = [sys.executable, "-m", *argv]
    with log.open("w") as err:
        if results is None:
            return subprocess.run(command, cwd=REPO, stdout=err, stderr=subprocess.STDOUT,
                                  check=False).returncode
        with results.open("w") as out:
            return subprocess.run(command, cwd=REPO, stdout=out, stderr=err,
                                  check=False).returncode


def run_deliver(argv: list[str], log: Path) -> int:
    return run_module(["scripts.deliver", *argv], log)


def run_probe(argv: list[str], log: Path, results: Path) -> int:
    return run_module(["scripts.probe_finish_frames", *argv], log, results)


def _json(path: Path) -> object:
    """A file deliver wrote; None when it is missing or does not parse. A run killed
    mid-write leaves one half-written, and the runner reads on past it (s59-t37)."""
    try:
        return json.loads(path.read_text()) if path.is_file() else None
    except (OSError, ValueError):
        return None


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


def grader_alarm(manifest: dict[str, Any]) -> bool:
    """A grader check ran and failed: the control loaded and rendered wrong, or the
    planted miss played and was not rejected. A check that did not run
    (`deliver.did_not_run`: its load failed, or its run was not judged, s59-t37) is no
    alarm: it did not run wrong, it did not run. One the judge would hand out is an
    alarm, judged or not (s59-t40). A manifest without per-check problems is an alarm:
    unsure is a stop."""
    control = manifest.get("control") or {}
    # Every planted check deliver records (s58-t59): today's `planted_miss`, and any
    # other `planted_*` key such as s58-t20's `planted_level_miss`. `planted_miss` is
    # always required, so an older manifest without it stays an alarm.
    planted = {k: v for k, v in manifest.items() if k.startswith("planted_")}
    planted.setdefault("planted_miss", {})
    if "problems" not in control:
        return True
    if any(not isinstance(v, dict) or "problems" not in v for v in planted.values()):
        return True
    control_ran = control.get("error") is None
    if control_ran and control["problems"]:
        return True
    return any(not did_not_run(v) and bool(v["problems"]) for v in planted.values())


@dataclass(frozen=True)
class DeliverReading:
    outcome: Outcome
    detail: str
    uploads: int
    handed_out: list[HandOut] = field(default_factory=list)
    # A dead boot's cause, from its first failed attempt; a check that did not load,
    # that check's. None for any other outcome (s59-t33).
    cause: Cause | None = None
    evidence: str | None = None  # that attempt's evidence file


def first_failure_cause(records: Sequence[dict[str, Any]]) -> tuple[Cause, str | None]:
    """A dead boot's cause: its first failed attempt's, read from the records in the
    order the boot played them, and that attempt's evidence. Unknown, a whole-boot
    cause, when no record says why."""
    first = first_failure(records)
    return (Cause.UNKNOWN, None) if first is None else (first.cause(), first.evidence)


def _dead_boot(folder: Path, detail: str, uploads: int) -> DeliverReading:
    cause, evidence = first_failure_cause(play_records(folder))
    return DeliverReading(Outcome.DEAD_BOOT, detail, uploads, cause=cause, evidence=evidence)


@dataclass(frozen=True)
class CheckNotRun:
    """A planted check that did not run (`deliver.did_not_run`): it never loaded, or it
    loaded and its run was not judged (s59-t37)."""

    code: str
    loaded: bool  # True: it loaded and its run was not judged; False: it never loaded
    source: str  # the judge's why, for a run not judged
    cause: Cause  # its first failed try's; unknown when it has none
    evidence: str | None  # that try's evidence file
    screen: str | None  # the screen that try saw instead of the course
    one_course: bool  # its record says it was about that one course, not the boot

    def line(self) -> str:
        if self.loaded:
            return f"planted check not judged: {self.code}: {self.source}"
        screen = f", screen {self.screen!r}" if self.screen else ""
        return f"planted check did not load: {self.code}: {self.cause}{screen}"


def check_not_run(folder: Path, check: dict[str, Any]) -> CheckNotRun:
    """One planted check that did not run, from its play record. It is about that one
    course only when the record says so: no try failed for a cause about the boot
    (`Cause.whole_boot`), and one that never loaded failed at least once. A record that
    is missing or unreadable says nothing, so it is the boot's (s59-t37)."""
    record = play_record(folder / str(check.get("folder", "")))
    attempts = failed_attempts(record) if record is not None else []
    causes = [a.cause() for a in attempts]
    loaded = check.get("verdict") == FinishStatus.UNJUDGED.value
    first = attempts[0] if attempts else None
    return CheckNotRun(
        code=str(check.get("code")), loaded=loaded, source=str(check.get("source", "")),
        cause=causes[0] if causes else Cause.UNKNOWN,
        evidence=None if first is None else first.evidence,
        screen=None if first is None else first.screen,
        one_course=(record is not None and not any(c.whole_boot for c in causes)
                    and (loaded or bool(causes))))


def checks_not_loaded(folder: Path, manifest: dict[str, Any]) -> list[CheckNotRun] | None:
    """The planted checks that did not run, when they are all that failed this boot's
    grader and each was about that one course (`CheckNotRun.one_course`): the control
    played and passed, every check that ran passed, and a candidate played after them:
    it loaded and its play started (s59-t40). None otherwise: the boot is dead, as
    before s59-t33."""
    control = manifest.get("control") or {}
    if control.get("error") is not None or control.get("problems"):
        return None
    if not any(r.get("verdict") != "no run" and r.get("label") != FinishLabel.NOT_PLAYED.value
               for r in manifest.get("rows", [])):
        return None  # no candidate played: the boot could not do its job
    found = []
    for key, check in manifest.items():
        if not key.startswith("planted_") or not isinstance(check, dict):
            continue
        if not did_not_run(check):
            if check.get("problems"):
                return None
            continue
        not_run = check_not_run(folder, check)
        if not not_run.one_course:
            return None
        found.append(not_run)
    return found or None


def read_deliver(folder: Path, exit_code: int | None) -> DeliverReading:
    """What a deliver round came to, from its folder and deliver's exit code (None: it
    never returned). Each handed-out code is `{code, label}`, plus true or false for
    every mark list deliver.json holds (`night_coverage.MARKS`, s59), so night.json
    keeps Colby's buckets when the round's folder is gone. A dead boot carries its
    cause, and a check that did not load the check's (s59-t33)."""
    uploads = count_uploads(folder)
    manifest = _json(folder / "deliver.json")
    if isinstance(manifest, dict):
        grader = str(manifest.get("grader", ""))
        if grader.startswith("failed"):
            if grader_alarm(manifest):
                return DeliverReading(Outcome.GRADER_ALARM, grader, uploads)
            unloaded = checks_not_loaded(folder, manifest)
            if unloaded is not None:
                first = unloaded[0]
                return DeliverReading(
                    Outcome.CHECK_NOT_LOADED,
                    "the control played; " + "; ".join(u.line() for u in unloaded),
                    uploads, cause=first.cause, evidence=first.evidence)
            return _dead_boot(folder, f"the boot could not run its grader: {grader}", uploads)
        rows = manifest.get("rows", [])
        if rows and all(r.get("verdict") == "no run" for r in rows):
            # The grader's codes loaded, then not one candidate did: no judged play, so
            # no miss (s59-t1). Two of these must not stop the night before the swap wait.
            return _dead_boot(folder, f"the grader passed and none of its {len(rows)} "
                                      "candidates played", uploads)
        unverified = set(manifest.get("unverified", []))
        marked = mark_lists(manifest)
        handed = [{"code": c, "label": UNVERIFIED if c in unverified else VERIFIED,
                   **{m: c in codes for m, codes in marked.items()}}
                  for c in manifest.get("delivered", [])]
        return DeliverReading(Outcome.PLAYED, f"deliver exit {exit_code}, grader {grader}",
                              uploads, handed)
    if exit_code is None:
        return DeliverReading(Outcome.INTERRUPTED, "the round never finished", uploads)
    if exit_code == EXIT_GRADER_FAILED:
        # deliver says its grader failed, and no record says which check or why: unsure
        # is a stop (s59-t40).
        return DeliverReading(
            Outcome.GRADER_ALARM,
            f"deliver exit {exit_code} (its grader failed) with no readable deliver.json",
            uploads)
    if exit_code == EXIT_SHORT and uploads == 0:
        return DeliverReading(Outcome.NO_ROUTE, "no VALID route for these settings", 0)
    record = _json(folder / "uploads.json")
    all_up = isinstance(record, dict) and len(record["uploaded"]) == record["candidates"]
    if all_up and not (folder / "played.json").is_file():
        return _dead_boot(folder, f"deliver exit {exit_code} in its boot, before played.json",
                          uploads)
    return DeliverReading(Outcome.ERROR,
                          f"deliver exit {exit_code} with no readable deliver.json", uploads)


@dataclass(frozen=True)
class ProbeReading:
    outcome: Outcome
    detail: str
    loaded: int
    frames: list[str]
    cause: Cause | None = None  # a dead boot's, as DeliverReading's (s59-t33)
    evidence: str | None = None


def read_probe(results: Path, exit_code: int | None) -> ProbeReading:
    """What a probe round came to, from the results probe_finish_frames printed: one
    record per play in the order it played them, keyed by its frame folder under
    FRAMES_ROOT, with `error` when the play never loaded."""
    try:
        records = json.loads(results.read_text())
    except (OSError, ValueError):
        records = None
    if not isinstance(records, dict):
        if exit_code is None:
            return ProbeReading(Outcome.INTERRUPTED, "the round never finished", 0, [])
        return ProbeReading(Outcome.DEAD_BOOT,
                            f"probe exit {exit_code} with no results: its boot played nothing",
                            0, [], cause=Cause.UNKNOWN)
    frames = [str(FRAMES_ROOT / label) for label in records]
    loaded = sum(1 for r in records.values() if isinstance(r, dict) and "error" not in r)
    if loaded == 0:
        cause, evidence = first_failure_cause(
            [r for r in records.values() if isinstance(r, dict)])
        return ProbeReading(Outcome.DEAD_BOOT, f"nothing loaded: 0 of {len(records)} plays",
                            0, frames, cause=cause, evidence=evidence)
    return ProbeReading(Outcome.PLAYED,
                        f"probe exit {exit_code}, {loaded} of {len(records)} plays loaded",
                        loaded, frames)


@dataclass(frozen=True, kw_only=True)
class RoundResult:
    """What every round records."""

    index: int  # from 1
    name: str
    started: str
    seconds: float
    exit_code: int | None  # deliver's or the probe's; None: it never returned
    outcome: Outcome
    detail: str
    uploads: int
    plays: int  # what the round's time scales by
    # Read before the boot (s58-t31); None on rounds from older night.json files.
    swap_mb: float | None = None
    memory_free_pct: float | None = None
    read_at: str | None = None
    load_avg: list[float] | None = None  # [1, 5, 15] min, read before the boot (s58-t64)
    # Read before the boot (s59-t50): "AC", or UNREADABLE (a boot on battery is never
    # started), and the battery's percent; None on rounds from before s59-t50.
    power_source: str | None = None
    battery_pct: int | None = None
    # A dead boot's or a check that did not load's cause (`boot_cause.Cause`'s value)
    # and its first failed attempt's evidence file, relative to the night folder; None
    # on other rounds and on rounds from before s59-t33.
    cause: str | None = None
    evidence: str | None = None


@dataclass(frozen=True, kw_only=True)
class DeliverResult(RoundResult):
    args: list[str]
    folder: str
    handed_out: list[HandOut]
    min_handed_out: int
    min_verified: int
    met: bool | None  # None: the round is not judged on its outcome


@dataclass(frozen=True, kw_only=True)
class ProbeResult(RoundResult):
    probe: list[str]
    runs: int
    declared: str
    judge: str | None
    results: str  # the JSON probe_finish_frames printed
    frames: list[str]  # the folders its plays went to
    loaded: int  # plays that loaded
    judge_exit: int | None  # None: no judge, or nothing loaded to judge
    judge_output: str | None


Result = DeliverResult | ProbeResult


def result_from_json(data: dict[str, Any]) -> Result:
    fields = {**data, "outcome": Outcome(data["outcome"])}
    return ProbeResult(**fields) if "probe" in data else DeliverResult(**fields)


def outcome_met(rnd: DeliverRound, reading: DeliverReading) -> bool | None:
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
    model = ROUND_FIXED_S + PLAY_S * rnd.plays
    pace = max((r.seconds / r.plays for r in done if r.outcome is Outcome.PLAYED and r.plays),
               default=0.0)
    return max(model, pace * rnd.plays)


def stop_before(rnd: Round, done: Sequence[RoundResult], now: datetime,
                until: datetime, power: Power | None) -> tuple[Stop, str] | None:
    """A rule that keeps this round from starting: window, upload cap, battery power.
    An unreadable power reading (None) keeps nothing from starting."""
    need = estimate_seconds(rnd, done)
    if now + timedelta(seconds=need) > until:
        return Stop.TIME, (f"round {rnd.name} needs about {need / 60:.0f} min "
                           f"and the window ends {until:%H:%M}")
    used = sum(r.uploads for r in done)
    if used + rnd.uploads_at_most > UPLOAD_CAP:
        return Stop.UPLOADS, (f"{used} uploaded tonight; round {rnd.name} may upload "
                              f"{rnd.uploads_at_most}, past {UPLOAD_CAP}")
    if power is not None and power.source is PowerSource.BATTERY:
        return Stop.ON_BATTERY, (f"round {rnd.name} would boot on "
                                 f"{power_words(power.source, power.percent)}")
    return None


# What ends a run of dead boots, or of checks not loaded: a boot that played (a grader
# alarm stops the night anyway). Each run sees through the other's rounds and through
# rounds that did not boot (s59-t37): a check not loaded neither counts toward nor ends
# a run of dead boots, and a dead boot does not end a run of checks not loaded. When
# each ended the other, a night of both reached neither stop.
ENDS_A_RUN = frozenset({Outcome.PLAYED, Outcome.GRADER_ALARM})


def in_a_row[R: RoundResult](done: Sequence[R], outcome: Outcome, n: int) -> list[R] | None:
    """The last `n` rounds with `outcome`, when no round that ends a run came after the
    first of them."""
    run = [r for r in done if r.outcome is outcome or r.outcome in ENDS_A_RUN][-n:]
    return run if len(run) == n and all(r.outcome is outcome for r in run) else None


def dead_boots_in_a_row(done: Sequence[RoundResult]) -> list[RoundResult] | None:
    """The last three dead boots, when no round played after the first of them."""
    return in_a_row(done, Outcome.DEAD_BOOT, DEAD_BOOTS_IN_A_ROW)


def dead_boots_stop(dead: Sequence[RoundResult], rnd: Round | None,
                    since_wait: Sequence[RoundResult] | None) -> tuple[Stop, str] | None:
    """The stop for three dead boots in a row that a swap wait cannot help: the plan has
    no round left to boot, or a wait already resumed the night (`since_wait` holds the
    rounds after it; None: no wait has) and no round has played since. None: Colby's
    swap wait decides."""
    rounds = ", ".join(str(r.index) for r in dead)
    if rnd is None:
        return Stop.DEAD_BOOTS, f"rounds {rounds}, the plan's last: no round left to boot"
    if since_wait is not None and not any(r.outcome is Outcome.PLAYED for r in since_wait):
        return Stop.DEAD_BOOTS, (f"rounds {rounds}, after a swap wait resumed the night, "
                                 "with no round played since: the wait did not cure them")
    return None


def stop_after(done: Sequence[Result]) -> tuple[Stop, str] | None:
    """A rule the rounds so far have met: grader alarm, two checks not loaded with no
    round played between (`in_a_row`), missed twice."""
    if not done:
        return None
    if done[-1].outcome is Outcome.GRADER_ALARM:
        return Stop.GRADER, f"round {done[-1].index}: {done[-1].detail}"
    unloaded = in_a_row(done, Outcome.CHECK_NOT_LOADED, CHECKS_NOT_LOADED_IN_A_ROW)
    if unloaded is not None:
        return Stop.CHECK_NOT_LOADED, "; ".join(
            f"round {r.index}: {r.detail}" for r in unloaded)
    judged = [r for r in done if isinstance(r, DeliverResult) and r.met is not None]
    judged = judged[-MISSES_IN_A_ROW:]
    if len(judged) == MISSES_IN_A_ROW and not any(r.met for r in judged):
        return Stop.MISSED_TWICE, "; ".join(
            f"round {r.index} {r.name}: {len(r.handed_out)} handed out, "
            f"{r.min_handed_out} declared" for r in judged)
    return None


# --- the night ------------------------------------------------------------------------


@dataclass(frozen=True)
class SwapCheck:
    at: str
    swap_mb: float | None  # None: unreadable, which never resumes the night
    memory_free_pct: float | None


@dataclass
class SwapWait:
    """One swap wait: Colby's s59 rule after three dead boots."""

    dead_rounds: list[int]  # the three dead boots, by round index
    started: str  # when the third one ended; the hour counts from here
    checks: list[SwapCheck] = field(default_factory=list)
    result: str | None = None  # "resumed", or the Stop that ended the night; None: waiting

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> SwapWait:
        return cls(**{**data, "checks": [SwapCheck(**c) for c in data["checks"]]})


def record_path(night_folder: Path, path: Path) -> str:
    """`path` as night.json holds it: relative to the night folder (s59-t19)."""
    return os.path.relpath(path, night_folder)


def resolve_path(night_folder: Path, recorded: str) -> Path:
    """Where a path night.json holds is, made absolute. An s58 night.json's absolute
    paths survive the join unchanged."""
    return Path(os.path.abspath(night_folder / recorded))


@dataclass
class Night:
    folder: Path
    plan: Plan
    until: datetime
    started: str
    rounds: list[Result] = field(default_factory=list)
    running: dict[str, Any] | None = None
    resumes: list[dict[str, object]] = field(default_factory=list)
    stopped: dict[str, object] | None = None
    swap_waits: list[SwapWait] = field(default_factory=list)

    @property
    def path(self) -> Path:
        return self.folder / "night.json"

    def round_file(self, i: int, suffix: str) -> Path:
        """Round `i`'s (from 0) LOG, PROBE_RESULTS or JUDGE_OUTPUT beside night.json."""
        return self.folder / f"round_{i + 1:02d}{suffix}"

    def to_json(self) -> dict[str, object]:
        return {
            "started": self.started,
            "until": self.until.isoformat(timespec="minutes"),
            "seed": self.plan.seed,
            "repeat": self.plan.repeat,
            "plan": [asdict(r) for r in self.plan.rounds],
            "upload_cap": UPLOAD_CAP,
            "uploads": sum(r.uploads for r in self.rounds),
            "swap_line_mb": SWAP_LINE_MB,
            "handed_out": [{**h, "round": r.index} for r in self.rounds
                           if isinstance(r, DeliverResult) for h in r.handed_out],
            "rounds": [asdict(r) for r in self.rounds],
            "swap_waits": [asdict(w) for w in self.swap_waits],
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
        """night.json as written. An s58 file's `swap_limit_mb` is dropped: its night
        goes on under the s59 rule."""
        data = json.loads((folder / "night.json").read_text())
        plan = Plan(tuple(round_from_json(r) for r in data["plan"]), data["repeat"],
                    data["seed"])
        return cls(folder, plan, datetime.fromisoformat(data["until"]), data["started"],
                   [result_from_json(r) for r in data["rounds"]], data.get("running"),
                   data.get("resumes", []), data.get("stopped"),
                   [SwapWait.from_json(w) for w in data.get("swap_waits", [])])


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


DeliverRunner = Callable[[list[str], Path], int]  # deliver's flags, its log
ProbeRunner = Callable[[list[str], Path, Path], int]  # the probe's arguments, log, results
JudgeRunner = Callable[[list[str], Path], int]  # the module and its flags, its output


def finish_round(night: Night, i: int, rnd: Round, started: datetime, now: datetime,
                 exit_code: int | None, judge_exit: int | None = None) -> Result:
    """Read what round `i` left, record it in night.json, and clear `running` (which
    holds a deliver round's folder)."""
    running = night.running or {}
    before = running.get("before")
    before = before if isinstance(before, dict) else {}
    common: dict[str, Any] = {
        "index": i + 1, "name": rnd.name, "started": started.isoformat(timespec="seconds"),
        "seconds": round((now - started).total_seconds(), 1), "exit_code": exit_code,
        "plays": rnd.plays, "swap_mb": before.get("swap_mb"),
        "memory_free_pct": before.get("memory_free_pct"), "read_at": before.get("read_at"),
        "load_avg": before.get("load_avg"), "power_source": before.get("power_source"),
        "battery_pct": before.get("battery_pct"),
    }

    def why(reading: DeliverReading | ProbeReading) -> dict[str, Any]:
        """The reading's cause and evidence as night.json holds them."""
        return {"cause": None if reading.cause is None else reading.cause.value,
                "evidence": (None if reading.evidence is None
                             else record_path(night.folder, Path(reading.evidence)))}

    result: Result
    match rnd:
        case DeliverRound():
            folder = str(running["folder"])  # kept as written: an s58 resume's is absolute
            reading = read_deliver(resolve_path(night.folder, folder), exit_code)
            result = DeliverResult(
                **common, **why(reading), outcome=reading.outcome, detail=reading.detail,
                uploads=reading.uploads, args=list(rnd.args), folder=folder,
                handed_out=reading.handed_out, min_handed_out=rnd.min_handed_out,
                min_verified=rnd.min_verified, met=outcome_met(rnd, reading))
        case ProbeRound():
            results = night.round_file(i, PROBE_RESULTS)
            probed = read_probe(results, exit_code)
            result = ProbeResult(
                **common, **why(probed), outcome=probed.outcome, detail=probed.detail, uploads=0,
                probe=list(rnd.probe), runs=rnd.runs, declared=rnd.declared,
                judge=rnd.judge, results=record_path(night.folder, results),
                frames=[record_path(night.folder, Path(f)) for f in probed.frames],
                loaded=probed.loaded, judge_exit=judge_exit,
                judge_output=(None if judge_exit is None
                              else record_path(night.folder, night.round_file(i, JUDGE_OUTPUT))))
    night.rounds.append(result)
    night.running = None
    night.write()
    return result


def summary(result: Result, night: Night) -> str:
    cause = f"; cause {result.cause}" if result.cause else ""
    match result:
        case DeliverResult():
            verified = sum(1 for h in result.handed_out if h["label"] == VERIFIED)
            met = {True: "met", False: "MISSED", None: "not judged"}[result.met]
            return (f"round {result.index} {result.name}: {result.outcome}{cause}; "
                    f"{len(result.handed_out)} handed out ({verified} verified), "
                    f"declared {result.min_handed_out}: {met}; {result.uploads} uploads "
                    f"({sum(r.uploads for r in night.rounds)} tonight); "
                    f"{result.seconds / 60:.1f} min; {result.detail}")
        case ProbeResult():
            judged = ("no judge" if result.judge is None
                      else "not judged" if result.judge_exit is None
                      else f"judge exit {result.judge_exit}, {result.judge_output}")
            return (f"round {result.index} {result.name}: {result.outcome}{cause}; "
                    f"{result.loaded} of {result.plays} plays loaded; {judged}; "
                    f"{result.seconds / 60:.1f} min; {result.detail}")


def wait_out_swap(night: Night, dead: Sequence[RoundResult], *,
                  swap_mb: Callable[[], float], memory_free: Callable[[], float | None],
                  now: Callable[[], datetime], sleep: Callable[[float], None],
                  out: Callable[[str], None]) -> tuple[Stop, str] | None:
    """Colby's s59 rule: swap and free memory read now and every 5 min after, each check
    written to night.json. None as soon as swap is at or under the line: the night
    resumes. Otherwise the stop: still over at the hour, the window's end, or Ctrl-C."""
    start = now()
    rounds = ", ".join(str(r.index) for r in dead)
    wait = SwapWait([r.index for r in dead], start.isoformat(timespec="seconds"))
    night.swap_waits.append(wait)
    out(f"three dead boots in a row (rounds {rounds}): reading swap every "
        f"{SWAP_CHECK_EVERY.seconds // 60} min for up to an hour")
    stop: tuple[Stop, str] | None = None
    try:
        while True:
            at = now()
            swap = read_or_none(swap_mb)
            wait.checks.append(SwapCheck(at.isoformat(timespec="seconds"), swap,
                                         read_or_none(memory_free)))
            out(f"swap check {len(wait.checks)} at {at:%H:%M}: {gb(swap)}")
            if swap is not None and swap <= SWAP_LINE_MB:
                break
            due = start + SWAP_CHECK_EVERY * len(wait.checks)
            if due - start > SWAP_WAIT_FOR:
                unread = sum(c.swap_mb is None for c in wait.checks)
                said = f"over {SWAP_LINE_MB // 1024} GB"
                if unread == len(wait.checks):
                    said = "unreadable"
                elif unread:
                    said += " or unreadable"
                stop = Stop.DEAD_BOOTS, (f"rounds {rounds}; swap {said} at every check for an "
                                         f"hour ({len(wait.checks)} checks, the last "
                                         f"{gb(swap)} at {at:%H:%M})")
                break
            if due > night.until:
                stop = Stop.TIME, (f"the window ends {night.until:%H:%M}, during the swap "
                                   f"wait after rounds {rounds}")
                break
            night.write()
            sleep(max(0.0, (due - now()).total_seconds()))
    except KeyboardInterrupt:
        stop = Stop.INTERRUPTED, f"during the swap wait after rounds {rounds}"
    wait.result = "resumed" if stop is None else stop[0].value
    night.write()
    return stop


def run_night(night: Night, *, since: int, deliver: DeliverRunner, probe: ProbeRunner,
              judge: JudgeRunner, swap_mb: Callable[[], float], now: Callable[[], datetime],
              sleep: Callable[[float], None], deliver_root: Path, out: Callable[[str], None],
              memory_free: Callable[[], float | None] = lambda: None,
              load_avg: Callable[[], list[float] | None] = lambda: None,
              power: Callable[[], Power | None] = lambda: None) -> Stop:
    """Rounds until a stop rule; `since` is the first round the after-round rules
    count (a resume restarts them). A swap wait that resumes restarts the dead-boot
    count alone, and the next three dead boots stop the night unless a round played
    between. Power is read on every pass, so after a swap wait it is read again."""
    i = len(night.rounds)
    dead_since = since
    waited = False  # a swap wait has resumed the night since `since`
    while True:
        stop = stop_after(night.rounds[since:])
        if stop is not None:
            break
        rnd = night.plan.round_at(i)
        dead = dead_boots_in_a_row(night.rounds[dead_since:])
        if dead is not None:
            stop = dead_boots_stop(dead, rnd, night.rounds[dead_since:] if waited else None)
            if stop is not None:
                break
        if rnd is None:
            stop = Stop.PLAN_DONE, f"{i} rounds"
            break
        power_now = read_or_none(power)
        stop = stop_before(rnd, night.rounds, now(), night.until, power_now)
        if stop is not None:
            break
        if power_now is None:  # the battery stop is off: say so on screen too (s59-t61)
            out(f"round {i + 1} {rnd.name}: power unreadable, so battery power "
                "cannot stop this boot")
        if dead is not None:
            stop = wait_out_swap(night, dead, swap_mb=swap_mb, memory_free=memory_free,
                                 now=now, sleep=sleep, out=out)
            if stop is not None:
                break
            dead_since, waited = len(night.rounds), True
            continue  # the wait took time: the window is checked again
        # Recorded only (s58-t31, t64): none of these stops a boot since s59. The power
        # reading is recorded here too; battery power stopped the boot in stop_before.
        before: dict[str, object] = {
            "swap_mb": read_or_none(swap_mb), "memory_free_pct": read_or_none(memory_free),
            "load_avg": read_or_none(load_avg),
            "power_source": UNREADABLE if power_now is None else power_now.source.value,
            "battery_pct": None if power_now is None else power_now.percent,
            "read_at": now().isoformat(timespec="seconds"),
        }
        started = now()
        night.running = {"index": i + 1, "started": started.isoformat(timespec="seconds"),
                         "before": before, "round": asdict(rnd)}
        if isinstance(rnd, DeliverRound):
            night.running["folder"] = record_path(night.folder,
                                                  fresh_folder(deliver_root, started))
        night.write()
        code: int | None = None
        judged: int | None = None
        try:
            match rnd:
                case DeliverRound():
                    folder = resolve_path(night.folder, night.running["folder"])
                    out(f"round {i + 1} {rnd.name}: deliver {shlex.join(rnd.args)} -> {folder}")
                    code = deliver([*rnd.args, "--out", str(folder)], night.round_file(i, LOG))
                case ProbeRound():
                    results = night.round_file(i, PROBE_RESULTS)
                    out(f"round {i + 1} {rnd.name}: probe {shlex.join(rnd.probe)} "
                        f"x{rnd.runs} -> {results}")
                    code = probe(rnd.probe_argv, night.round_file(i, LOG), results)
                    if rnd.judge and read_probe(results, code).outcome is Outcome.PLAYED:
                        judged = judge(shlex.split(rnd.judge),
                                       night.round_file(i, JUDGE_OUTPUT))
        except KeyboardInterrupt:
            finish_round(night, i, rnd, started, now(), code, judged)
            stop = Stop.INTERRUPTED, f"round {i + 1}"
            break
        result = finish_round(night, i, rnd, started, now(), code, judged)
        out(summary(result, night))
        i += 1
    reason, detail = stop
    night.stopped = {"reason": reason.value, "detail": detail,
                     "at": now().isoformat(timespec="seconds")}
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
        out(f"round {i + 1} {rnd.name} at {at:%H:%M}: {rnd.plan_line()}; "
            f"~{need / 60:.0f} min")
        at += timedelta(seconds=need)
        uploads += rnd.uploads_at_most
        i += 1
    kind = "repeating" if night.plan.repeat else "run once"
    out(f"{i - first} round(s) fit by estimate before {night.until:%Y-%m-%d %H:%M} "
        f"({len(night.plan.rounds)} in the plan, {kind}); up to {uploads} of "
        f"{UPLOAD_CAP} uploads")
    out(SWAP_RULE)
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
    probe: ProbeRunner = run_probe,
    judge: JudgeRunner = run_module,
    swap_mb: Callable[[], float] = read_swap_mb,
    memory_free: Callable[[], float | None] = read_memory_free_pct,
    load_avg: Callable[[], list[float] | None] = read_load_avg,
    power: Callable[[], Power | None] = read_power,
    now: Callable[[], datetime] = datetime.now,
    sleep: Callable[[float], None] = time.sleep,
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
                        help="seed for random palettes and each deliver round's --seed "
                             "(default: the night's stamp)")
    parser.add_argument("--resume", type=Path, default=None,
                        help="a night folder: carry on from its night.json")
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
    if args.dry_run:
        dry_run(night, start, night_command(argv), out)
        return 0
    if night.running is not None:  # the runner died mid-round: record what it left
        left = night.running
        finish_round(night, int(left["index"]) - 1, round_from_json(left["round"]),
                     datetime.fromisoformat(str(left["started"])), start, None)
    for wait in night.swap_waits:  # the runner died mid-wait: close it as Ctrl-C would
        if wait.result is None:
            wait.result = Stop.INTERRUPTED.value
    if args.resume is not None:
        night.resumes.append({"at": start.isoformat(timespec="seconds"),
                              "after_round": len(night.rounds)})
        night.stopped = None
    night.write()
    out(f"night: {night.path} until {night.until:%Y-%m-%d %H:%M}")
    stop = run_night(night, since=len(night.rounds) if args.resume else 0, deliver=deliver,
                     probe=probe, judge=judge, swap_mb=swap_mb, now=now, sleep=sleep,
                     deliver_root=deliver_root, out=out, memory_free=memory_free,
                     load_avg=load_avg, power=power)
    return EXIT_CODES[stop]


if __name__ == "__main__":
    raise SystemExit(main())
