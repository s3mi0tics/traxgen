# Path: traxgen/scripts/eval_hidden_miss.py
"""Should a goal drawn under a level turn a last-frame miss into "cannot tell"? (s58-t6, #44)

    uv run python -m scripts.eval_hidden_miss              # the runs the rule can touch
    uv run python -m scripts.eval_hidden_miss --all        # every labelled run (~12 min)
    uv run python -m scripts.eval_hidden_miss --search 50  # the search, every 50th route

Offline: frames and course files already on disk, and the search. No device, no
upload. It changes neither `traxgen/trail.py` nor `scripts/deliver.py`: each rule
is a wrapper over `trail.read_run`, and the label is `trail.label_run`'s, as
`deliver.judge` calls it.

**The rules.** Under D134 a trail the last frame sees ending outside every goal is a
seen miss, and a seen miss is rejected whatever the rules say. A goal *under a level*
is one `occlusion_census.hidden_by` says a see-through level is drawn over (s57-t20).
- ``today``: D134 as built.
- ``cannot-tell``: on a course with a goal under a level, a seen miss becomes "cannot
  tell". Earlier frames may then verify it (`trail.earlier_frames`), and otherwise
  the track rules decide: unverified valid when they call it VALID, else rejected.
- ``earlier-only``: on such a course, earlier frames may overturn a seen miss to
  verified; when they cannot say, the miss stands and the run is rejected.

**The runs.** `score_trail_maps.labelled_runs()`, the 142 s57-t21 scored, with
`E6YBPSFZ9B` labelled finished as s57-t2 found (its manifest says missed). The play
button comes from each run's frames.json. A rule changes a run only where its
goal is under a level and the last frame reads a seen miss, so without `--all`
frames are read only for runs with a goal under a level; the rest keep today's
label by construction.

**The search.** deliver's depth (`--max-pieces 3 --max-rails 1`, rails and levels
on). Of the routes the checker calls VALID and the trail reader reads (deliver's
default `trail_readable` filter), how many have a goal under a level: there a seen
miss is rejected today and would not be under ``cannot-tell``.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from enum import StrEnum

from scripts import occlusion_census as oc
from scripts.score_trail_maps import Run, labelled_runs
from traxgen import trail
from traxgen.android import judge_finish, placement_of
from traxgen.domain import Course
from traxgen.heights import layer_base
from traxgen.hex import HexVector
from traxgen.parser import parse_course
from traxgen.track_graph import check_course

# s57-t2: its trail breaks under the level's frame, and the goal-side piece ends
# 20.8 px from the goal, heading the way the rail catches. Its manifest says missed.
RELABELLED = {"E6YBPSFZ9B": True}

Cell = tuple[int, int]


class Rule(StrEnum):
    TODAY = "today"
    CANNOT_TELL = "cannot-tell"
    EARLIER_ONLY = "earlier-only"


RULES = tuple(Rule)


def level_hidden(course: Course) -> tuple[Cell, ...]:
    """The goals a see-through level is drawn over (`occlusion_census.hidden_by`)."""
    if not oc.on_standard_square(course):
        return ()
    things = oc.hiders(course)
    return tuple(g.cell for g in oc.goals_of(course) if "level" in oc.hidden_by(g, things))


def plate_hidden(course: Course) -> tuple[Cell, ...]:
    """The goals within half a cell step of a level's cell, the level standing higher.

    The one part of `level_hidden` the reader lacks: its own hidden rule
    (`trail.layout_and_hidden`) already covers pieces on a level and the line from a
    raised pad to a drop piece. This is the candidate library change, about a dozen
    lines in `layout_and_hidden`; it agrees with `level_hidden` wherever the reader
    reads the course (`print_reach`, the tests).
    """
    out = []
    for g in oc.goals_of(course):
        for layer in course.layer_construction_data:
            r = oc.LEVEL_RADIUS.get(layer.layer_kind)
            if r is None or layer_base(layer) <= g.height:
                continue
            c = layer.world_hex_position
            cells = [
                HexVector(y=c.y + dy, x=c.x + dx)
                for dy in range(-r, r + 1)
                for dx in range(-r, r + 1)
                if HexVector(y=c.y + dy, x=c.x + dx).distance_to(c) <= r
            ]
            if any(
                math.dist(g.point, trail.screen_point((v.y, v.x), layer_base(layer)))
                < trail.HANDOFF_PX
                for v in cells
            ):
                out.append(g.cell)
                break
    return tuple(out)


def read_with(
    rule: Rule,
    before: bytes,
    frames: Sequence[bytes],
    course: Course,
    today: trail.TrailReading | None = None,
) -> trail.TrailReading:
    """`trail.read_run` under `rule`; `today` is its reading, when already made."""
    reading = trail.read_run(before, frames, course) if today is None else today
    if rule is Rule.TODAY or reading.finished is not False:
        return reading
    hidden = level_hidden(course)
    if not hidden:
        return reading
    layout, _ = trail.layout_and_hidden(course)  # read_run read it, so it does not raise
    seen = trail.earlier_frames(before, frames, layout)
    if seen is not None:
        return trail.TrailReading(True, seen.reason, reading.ends, seen.frame)
    if rule is Rule.EARLIER_ONLY:
        return reading
    return trail.TrailReading(
        None,
        f"goal {hidden[0]} is drawn under a level, so the last frame cannot tell"
        f" (it read: {reading.reason})",
        reading.ends,
    )


# --- The labelled runs --------------------------------------------------------------


@dataclass(frozen=True)
class Case:
    run: Run
    label: bool  # True: finished
    course: Course
    hidden: tuple[Cell, ...]  # goals under a level

    @property
    def name(self) -> str:
        return self.run.name


# The 142 runs s57-t21 scored are those on disk before s58's first deliver round; later
# deliver folders add labelled runs, so the default set stops there (s58-t14).
S58_FIRST_DELIVER = "20261207-224309"


def s57_runs() -> list[Run]:
    """`labelled_runs()` without the deliver folders saved from s58 on."""
    return [r for r in labelled_runs()
            if not (re.fullmatch(r"\d{8}-\d{6}", r.source) and r.source >= S58_FIRST_DELIVER)]


def cases(runs: Iterable[Run] | None = None) -> list[Case]:
    """The labelled runs, parsed, with E6YBPSFZ9B relabelled finished."""
    out = []
    for run in s57_runs() if runs is None else runs:
        course = parse_course(run.course.read_bytes())
        label = RELABELLED.get(run.name, run.label)
        out.append(Case(run, label, course, level_hidden(course)))
    return out


def _frames(case: Case) -> tuple[bytes, list[bytes], str | None]:
    """The frame before play, every frame after it up to the run's last, and the
    play button's reading from frames.json."""
    folder = case.run.last.parent
    n = int(case.run.last.stem.split("_")[1]) + 1
    meta = folder / "frames.json"
    record = json.loads(meta.read_text()) if meta.exists() else None
    shots = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(n)]
    return case.run.before.read_bytes(), shots, placement_of(record)


@dataclass(frozen=True)
class Scored:
    case: Case
    readings: dict[Rule, trail.TrailReading]
    labels: dict[Rule, trail.RunLabel]


def score(case: Case) -> Scored:
    """One run under every rule, labelled as `deliver.judge` labels it."""
    before, shots, placement = _frames(case)
    burst = judge_finish(before, shots)
    rules = check_course(case.course)
    today = trail.read_run(before, shots, case.course)
    readings = {r: read_with(r, before, shots, case.course, today) for r in RULES}
    labels = {
        r: trail.label_run(readings[r], burst, placement=placement, rules=rules) for r in RULES
    }
    return Scored(case, readings, labels)


HANDED = {label.value for label in trail.HANDED_OUT}


@dataclass
class Table:
    """Counts by (rule, truth, label)."""

    counts: Counter[tuple[Rule, bool, str]] = field(default_factory=Counter)

    def add(self, s: Scored) -> None:
        for r in RULES:
            self.counts[(r, s.case.label, s.labels[r].label.value)] += 1

    def row(self, rule: Rule, truth: bool) -> tuple[int, int, int]:
        return tuple(
            self.counts[(rule, truth, lab.value)] for lab in trail.FinishLabel
        )  # type: ignore[return-value]

    def misses_out(self, rule: Rule) -> int:
        return sum(self.counts[(rule, False, v)] for v in HANDED)


def rules_only(scored: Iterable[Scored], rule: Rule) -> list[str]:
    """Labelled misses rejected with no seen miss: only the track rules caught them."""
    return [
        s.case.name
        for s in scored
        if not s.case.label
        and s.labels[rule].label is trail.FinishLabel.REJECTED
        and s.readings[rule].finished is not False
    ]


def last_frame(s: Scored) -> str:
    """What the last frame alone said today: a reading earlier frames made was 'cannot
    tell' there (`trail.read_run`)."""
    r = s.readings[Rule.TODAY]
    if r.frame is not None or r.finished is None:
        return "cannot tell"
    return "finished" if r.finished else "seen miss"


def changed(scored: Iterable[Scored], rule: Rule) -> list[Scored]:
    return [s for s in scored if s.labels[rule].label != s.labels[Rule.TODAY].label]


def print_runs(all_cases: Sequence[Case], scored: Sequence[Scored], everything: bool) -> None:
    hidden = [c for c in all_cases if c.hidden]
    misses = sum(1 for c in all_cases if not c.label)
    print(
        f"LABELLED RUNS: {len(all_cases)} ({len(all_cases) - misses} finished,"
        f" {misses} missed; E6YBPSFZ9B counted finished)"
    )
    print(
        f"goal under a level: {len(hidden)} runs"
        f" ({sum(1 for c in hidden if c.label)} finished,"
        f" {sum(1 for c in hidden if not c.label)} missed)"
    )
    print(
        f"{'run':<40}{'truth':<10}{'last frame':<13}{'reader':<9}{'earlier frames':<16}"
        + "".join(f"{r.value:<18}" for r in RULES)
    )
    by = {s.case.run.last: s for s in scored}
    for c in hidden:
        s = by[c.run.last]
        early = s.readings[Rule.CANNOT_TELL].frame
        print(
            f"{c.name:<40}{'finished' if c.label else 'missed':<10}{last_frame(s):<13}"
            f"{'refuses' if oc.reader_refusal(c.course) else 'reads':<9}"
            f"{'-' if early is None else f'in at f{early}':<16}"
            + "".join(f"{s.labels[r].label.value:<18}" for r in RULES)
        )
    readable = [c for c in hidden if oc.reader_refusal(c.course) is None]
    print(
        f"the reader refuses {len(hidden) - len(readable)} of them as hidden already;"
        f" plate_hidden finds the same goals on"
        f" {sum(1 for c in readable if plate_hidden(c.course) == c.hidden)} of the"
        f" {len(readable)} it reads, and flags"
        f" {sum(1 for c in all_cases if plate_hidden(c.course) and not c.hidden)}"
        " labelled runs level_hidden does not"
    )
    print()
    table = Table()
    for s in scored:
        table.add(s)
    scope = "every labelled run" if everything else "the runs with a goal under a level"
    print(f"labels over {scope} ({len(scored)}): verified / unverified valid / rejected")
    for r in RULES:
        fin, miss = table.row(r, True), table.row(r, False)
        print(
            f"  {r.value:<14} finished {fin[0]}/{fin[1]}/{fin[2]}"
            f"   missed {miss[0]}/{miss[1]}/{miss[2]}"
            f"   misses handed out {table.misses_out(r)}"
            f"   misses caught only by the rules {len(rules_only(scored, r))}"
        )
    for r in (Rule.CANNOT_TELL, Rule.EARLIER_ONLY):
        moved = changed(scored, r)
        print(
            f"  {r.value} changes {len(moved)} label(s): "
            + (
                ", ".join(
                    f"{s.case.name} {s.labels[Rule.TODAY].label.value} -> "
                    f"{s.labels[r].label.value}"
                    for s in moved
                )
                or "none"
            )
        )
    for s in scored:
        if s.case.name in RELABELLED:
            for r in RULES:
                print(f"  {s.case.name} {r.value}: {s.labels[r].line()}")
    for r in RULES:
        print(f"  misses caught only by the rules, {r.value}: " + ", ".join(rules_only(scored, r)))


# --- The search ---------------------------------------------------------------------


@dataclass
class Reach:
    walked: int = 0
    checked: int = 0
    valid: int = 0
    readable: int = 0  # VALID and read by the trail reader: deliver's default plays
    under_level: int = 0  # readable, with a goal under a level: where the rule acts
    plate_agrees: int = 0  # of those, the routes `plate_hidden` finds the same goals on
    plate_extra: int = 0  # readable routes `plate_hidden` flags and `level_hidden` does not
    by_shape: Counter[str] = field(default_factory=Counter)  # under_level, by route shape
    by_goal: Counter[tuple[str, int]] = field(default_factory=Counter)
    readable_by_shape: Counter[str] = field(default_factory=Counter)


def search_reach(
    *, max_middle: int = 3, max_rails: int = 1, stride: int = 1, routes: Iterable | None = None
) -> Reach:
    """Over every `stride`-th route the search walks, where the rule would act."""
    from traxgen.__main__ import SETS
    from traxgen.plates import STANDARD_SQUARE
    from traxgen.route_search import _candidates, _is_valid, _plates, course_of

    inventory = SETS["vertical-starter"]
    if routes is None:
        routes = _candidates(
            inventory, _plates(STANDARD_SQUARE), max_middle, True, max_rails, 0, True
        )
    out = Reach()
    for i, route in enumerate(routes):
        out.walked += 1
        if i % stride:
            continue
        out.checked += 1
        if not _is_valid(route, inventory, STANDARD_SQUARE):
            continue
        out.valid += 1
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        if oc.reader_refusal(course) is not None:
            continue
        form = oc.shape(route)
        out.readable += 1
        out.readable_by_shape[form] += 1
        under, plate = level_hidden(course), plate_hidden(course)
        if plate and not under:
            out.plate_extra += 1
        if under:
            kind, _, rotation = route.tiles[-1]
            out.under_level += 1
            out.plate_agrees += plate == under
            out.by_shape[form] += 1
            out.by_goal[(kind.name, rotation)] += 1
    return out


def print_reach(r: Reach, stride: int, max_middle: int, max_rails: int) -> None:
    print()
    print(
        f"SEARCH (max-pieces {max_middle}, max-rails {max_rails}, rails and levels on;"
        f" every {stride} of {r.walked} routes walked, {r.checked} checked)"
    )
    share = f"{100 * r.under_level / r.readable:.2f}%" if r.readable else "-"
    print(
        f"VALID {r.valid}; read by the trail reader {r.readable};"
        f" of those, a goal under a level {r.under_level} ({share})"
    )
    print(
        "by route shape: "
        + ", ".join(
            f"{f} {r.by_shape[f]} of {r.readable_by_shape[f]}" for f in ("flat", "rails", "level")
        )
    )
    print(
        "by goal: "
        + (", ".join(f"{k}@r{rot} {n}" for (k, rot), n in sorted(r.by_goal.items())) or "none")
    )
    print(
        f"plate_hidden finds the same goals on {r.plate_agrees} of {r.under_level};"
        f" flags {r.plate_extra} readable routes level_hidden does not"
    )


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--all", action="store_true", help="read every labelled run (~12 min)")
    ap.add_argument("--search", type=int, metavar="STRIDE", help="walk every STRIDE-th route")
    ap.add_argument("--max-pieces", type=int, default=3, help="as deliver's default")
    ap.add_argument("--max-rails", type=int, default=1, help="as deliver's default")
    args = ap.parse_args(argv)
    all_cases = cases()
    picked = all_cases if args.all else [c for c in all_cases if c.hidden]
    print_runs(all_cases, [score(c) for c in picked], args.all)
    if args.search:
        t = time.monotonic()
        reach = search_reach(
            max_middle=args.max_pieces, max_rails=args.max_rails, stride=args.search
        )
        print_reach(reach, args.search, args.max_pieces, args.max_rails)
        print(f"(search took {time.monotonic() - t:.0f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
