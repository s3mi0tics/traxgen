# Path: traxgen/scripts/plan_unknowns.py
"""Rank what the track checker cannot judge yet, by what measuring it would unlock (s59-t16).

    uv run python -m scripts.plan_unknowns                  # the ranking, about 5 minutes
    uv run python -m scripts.plan_unknowns --stride 9973    # a thinner search sample
    uv run python -m scripts.plan_unknowns --boards         # build and check the boards only
    uv run python -m scripts.plan_unknowns --upload         # also upload boards with no code
    uv run python -m scripts.plan_unknowns --judge NAME     # read every run of a board's codes
    uv run python -m scripts.plan_unknowns --catch-rails    # which way saved rails at a CATCH fall
    uv run python -m scripts.plan_unknowns --played         # played courses against the checker
    uv run python -m scripts.plan_unknowns --shapes         # the pad-step shapes the app has played

`track_graph.check_course` answers UNMEASURED where no run has measured a rule. Each
unknown is counted in two pools:

- search: a sample of the courses `route_search` builds from Colby's set at deliver's
  widest depth (3 middle pieces, rails, levels, the standard square), every `stride`-th
  one checked. An UNMEASURED one stops at its first unknown, so measuring that rule
  lets deliver hand the course out, unless a second unknown waits further on.
- corpus: the app-saved tracks (`tower_census.blockers`, every whole-course reason,
  towers modelled; and the walk's reason where none stops the course first). Counted
  over all tracks and over tracks built only from kinds in Colby's set.

The ranking sorts by the search count, then the Colby-kind tracks, then all tracks:
the search's courses are the ones deliver would hand out. An unknown is buildable from
Colby's set where a course of his kinds holds it. `PLANS` says which board measures it,
or why no single board can. The report ends with the sample's pad steps: in each sampled
course, a launch pad above the piece beside one of its ports, by that piece, its side open
or closed, and the pad's height, with the board tests that hold each shape (s59-t42); a
shape no board holds is one s59-t38's rule reaches unplayed. A board never decides a rule:
each test reads UNMEASURED on exactly its one rule, VALID with that rule lifted, and
validates against his set, until a task builds the rule from its play; then it reads as
the app played it (`Case.reads`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from unittest.mock import patch

from scripts.audit_checker_corpus import category, detail
from scripts.height_pieces import NW, SE, E, Test, W, build, off, rot_for, starter_rot
from scripts.probe_rails import rail_end
from scripts.tower_census import (
    NOT_A_TRACK,
    TOWERS_LABEL,
    blockers,
    colbys_kinds_only,
    has_towers,
    modelled,
)
from traxgen import track_graph
from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.domain import Course, RailConstructionData
from traxgen.graph import (
    MEASURED_FINISHES,
    MEASURED_RUNS,
    PlacedTile,
    course_plate_positions,
    placed_tiles,
)
from traxgen.heights import NodeHeight, node_heights, tile_heights
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.parser import parse_course
from traxgen.route_search import basin_rotation
from traxgen.serializer import serialize_course
from traxgen.track_graph import SECOND_MARBLE, TrackStatus, TrackVerdict, check_course
from traxgen.types import RailKind
from traxgen.types import TileKind as K
from traxgen.validator import ValidationError, validate_strict

FRAMES_ROOT = Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"
# s59-t69's 18 side boards (`scripts.probe_step_sides.MANIFEST`; that module imports this one).
SIDES_MANIFEST = Path(DEFAULT_SCREENSHOT_DIR) / "step_sides" / "manifest.json"
STRIDE = 997  # prime, so the sample does not beat against the search's walk order
SIDE_BY_SIDE = "pieces side by side at two heights"

# A walk reason's label: the rule, without the cell and heights that vary course to course.
WALK_LABELS: tuple[tuple[str, str], ...] = (
    ("pieces side by side at heights", SIDE_BY_SIDE),
    (SECOND_MARBLE, "a second marble at a switch"),
    ("unmeasured: a rail into a CANNON", "a rail into a CANNON"),
    ("unmeasured: a cannon's rail climbing", "a cannon's rail climbing"),
    ("a route reaches", "a route back into a switch"),
)


def walk_label(reason: str) -> str:
    return next((label for start, label in WALK_LABELS if reason.startswith(start)),
                category(reason))


def unknowns_of(course: Course) -> frozenset[str]:
    """Every unknown that holds `course` back, in one vocabulary for both pools: each
    whole-course reason as `tower_census` labels it (towers modelled), and where none of
    those stops the course, the walk's first."""
    found = set(blockers(course))
    if not found - {TOWERS_LABEL, NOT_A_TRACK}:
        verdict = check_course(modelled(course))
        if verdict.status is TrackStatus.UNMEASURED:
            found.add(walk_label(verdict.reason))
    return frozenset(found)


# --- the two pools ---------------------------------------------------------------------

@dataclass(frozen=True)
class Step:
    """A step between heights where a walk stopped: the higher piece, the lower one beside
    it, the lower one's side turned to the higher (in its own frame), and whether that side
    takes a marble in by its rule (s59-t32)."""

    high: K
    high_up: int
    low: K
    low_up: int
    side: int
    opens: bool

    @property
    def lower(self) -> str:
        return f"{self.low.name}, {'open' if self.opens else 'closed'} side"

    def __str__(self) -> str:
        return (f"{self.high.name} {self.high_up} beside {self.low.name} {self.low_up}, "
                f"its side {self.side} {'open' if self.opens else 'closed'}")


def step_of(course: Course, verdict: TrackVerdict) -> Step | None:
    """The step a walk stopped on, or None for any other reason."""
    if verdict.at is None or not verdict.reason.startswith(WALK_LABELS[0][0]):
        return None
    heights = {(kind, cell): h for kind, cell, h in tile_heights(course)}
    top: dict[HexVector, tuple[int, PlacedTile]] = {}
    for tile in placed_tiles(course):
        h = heights.get((tile.kind, (tile.world_pos.y, tile.world_pos.x)), 0)
        if tile.world_pos not in top or h > top[tile.world_pos][0]:
            top[tile.world_pos] = (h, tile)
    door = verdict.at
    (hh, hi), (lh, lo) = top[door.cell.neighbor(door.side)], top[door.cell]
    board = track_graph.Board(frozenset(course_plate_positions(course)))
    opens = track_graph.PIECE_RULES[lo.kind](lo, door.side, board).accepts
    return Step(hi.kind, hh, lo.kind, lh, (door.side - lo.hex_rotation) % 6, opens)


def form_of(course: Course, verdict: TrackVerdict) -> str:
    """How the unknown looks in this course: for a step between heights, the step."""
    step = step_of(course, verdict)
    return detail(verdict.reason) if step is None else str(step)


@dataclass(frozen=True, order=True)
class Shape:
    """A launch pad `rise` small stackers above a `low` piece beside one of its ports, and
    whether that piece's side to the pad takes a marble in (s59-t42)."""

    low: K
    opens: bool
    rise: int

    def __str__(self) -> str:
        return f"{self.low.name}, {'open' if self.opens else 'closed'} side, pad {self.rise} up"


def launched(course: Course) -> list[tuple[track_graph._Walk, PlacedTile]]:
    """The checker's walk of `course` and its launch pad; empty where the checker stops
    before its walk."""
    walks: list[tuple[track_graph._Walk, PlacedTile]] = []
    launch = track_graph._Walk.launch

    def spy(walk: track_graph._Walk, pad: PlacedTile) -> TrackVerdict:
        walks.append((walk, pad))
        return launch(walk, pad)

    with patch.object(track_graph._Walk, "launch", spy):
        check_course(course)
    return walks


def pad_routes(course: Course) -> int:
    """How many of the launch pad's ports the checker counts as a way out for a marble."""
    return sum(walk._accepts(pad, side) for walk, pad in launched(course)
               for side in walk.rules[pad.kind](pad, None, walk.board).exits)


def pad_steps(course: Course) -> tuple[Step, ...]:
    """Each port of the launch pad with a lower piece beside it, joined by no rail and not the
    CATCH step: the steps s59-t38's rule reads (`_Walk._pad_step`), at every port, whatever
    the walk stopped on. Empty where the checker stops before its walk."""
    steps = []
    for walk, pad in launched(course):
        for side in sorted(walk.rules[pad.kind](pad, None, walk.board).exits):
            door, _blocked, low = walk._across(pad, side)
            if low is None or (opens := walk._pad_step(pad, side, low)) is None:
                continue
            steps.append(Step(pad.kind, walk._height(pad), low.kind, walk._height(low),
                              (door.side - low.hex_rotation) % 6, opens))
    return tuple(steps)


def shape_of(step: Step) -> Shape:
    return Shape(step.low, step.opens, step.high_up - step.low_up)


@dataclass(frozen=True, order=True)
class PlayedShape:
    """A launch pad above the piece beside one of its ports, as the course has it and
    whatever the rule reads there: the lower piece, whether its side to the pad takes a
    marble in, which side that is (its own frame), the piece's own height (0: on the
    plate), the fall from the pad to it, and how the pad's marble leaves (s59-t67)."""

    low: K
    opens: bool
    side: int
    low_up: int
    fall: int
    way_out: str

    def __str__(self) -> str:
        where = "on the plate" if self.low_up == 0 else f"{self.low_up} up"
        return (f"{self.low.name}, {'open' if self.opens else 'closed'} side {self.side}, "
                f"{where}, pad {self.fall} above it, the pad's marble leaves by {self.way_out}")


NO_WAY_OUT = "no way"


def step_shapes(course: Course) -> tuple[PlayedShape, ...]:
    """Each port of the launch pad with a lower piece beside it, joined by no rail and not the
    CATCH step (`_Walk._pad_above`): geometry alone, so a shape the rule does not read is
    listed too. The pad's marble leaves by each other port the checker counts as a way out."""
    out = []
    for walk, pad in launched(course):
        here = (pad.world_pos.y, pad.world_pos.x)
        across = {side: walk._across(pad, side)
                  for side in sorted(walk.rules[pad.kind](pad, None, walk.board).exits)}
        steps = [side for side, (_, _, low) in across.items()
                 if walk._pad_above(pad, side, low)]
        ways = sorted({"a rail" if (here, side) in walk.rails else "a piece at its height"
                       for side in across if side not in steps and walk._accepts(pad, side)})
        for side in steps:
            door, _blocked, low = across[side]
            assert low is not None
            out.append(PlayedShape(
                low.kind, walk.rules[low.kind](low, door.side, walk.board).accepts,
                (door.side - low.hex_rotation) % 6, walk._height(low),
                walk._height(pad) - walk._height(low), " and ".join(ways) or NO_WAY_OUT))
    return tuple(out)


@dataclass(frozen=True)
class SearchTally:
    candidates: int
    checked: int
    statuses: Counter
    labels: Counter
    forms: dict[str, Counter]
    steps: Counter = field(default_factory=Counter)  # Step -> sampled courses stopped there
    pads: Counter = field(default_factory=Counter)  # Shape -> sampled courses holding it
    pad_courses: int = 0  # sampled courses holding one or more pad steps


def search_tally(courses: Iterable[Callable[[], Course]], stride: int = STRIDE) -> SearchTally:
    """Every `stride`-th course checked; `courses` yields builders, so the rest cost nothing."""
    n = checked = 0
    statuses: Counter = Counter()
    labels: Counter = Counter()
    forms: dict[str, Counter] = {}
    steps: Counter = Counter()
    pads: Counter = Counter()
    pad_courses = 0
    for make in courses:
        n += 1
        if n % stride:
            continue
        checked += 1
        course = make()
        verdict = check_course(course)
        statuses[verdict.status.name] += 1
        if verdict.status is TrackStatus.UNMEASURED:
            found = unknowns_of(course)
            labels.update(found)
            for label in found:
                forms.setdefault(label, Counter())[form_of(course, verdict)] += 1
            step = step_of(course, verdict)
            if step is not None:
                steps[step] += 1
        # Every verdict: since s59-t38 a pad step reads VALID or INVALID, not UNMEASURED.
        shapes = {shape_of(s) for s in pad_steps(course)}
        pads.update(shapes)
        pad_courses += bool(shapes)
    return SearchTally(n, checked, statuses, labels, forms, steps, pads, pad_courses)


def deliver_candidates() -> Iterator[Callable[[], Course]]:
    """The search's courses at deliver's widest depth: 3 middle pieces, one rail, levels."""
    from traxgen.boards import STANDARD_SQUARE
    from traxgen.route_search import _candidates, _plates, course_of

    for route in _candidates(PRO_VERTICAL_STARTER_SET, _plates(STANDARD_SQUARE), 3, True, 1, 0,
                             True):
        yield lambda route=route: course_of(route, plate_offsets=STANDARD_SQUARE)


@dataclass(frozen=True)
class CorpusTally:
    tracks: int
    colby_tracks: int
    labels: Counter
    colby_labels: Counter


def corpus_tally(courses: Iterable[Course]) -> CorpusTally:
    """Per unknown, the tracks it holds back; courses with no STARTER and no goal are not
    tracks."""
    tracks = colby = 0
    labels: Counter = Counter()
    colby_labels: Counter = Counter()
    for course in courses:
        found = unknowns_of(course)
        if NOT_A_TRACK in found:
            continue
        tracks += 1
        labels.update(found)
        if colbys_kinds_only(course):
            colby += 1
            colby_labels.update(found)
    return CorpusTally(tracks, colby, labels, colby_labels)


def app_saved_courses() -> list[Course]:
    from scripts.audit_checker_corpus import read_corpus

    corpus = read_corpus()
    return [a.course for a in corpus.courses if a.code not in corpus.generated]


# --- the ranking -----------------------------------------------------------------------

@dataclass(frozen=True)
class Plan:
    """The boards that measure an unknown, or none and why no single board can."""

    boards: tuple[str, ...]
    why: str


PLANS: Mapping[str, Plan] = {
    SIDE_BY_SIDE: Plan(("step-down", "step-closed", "step-open", "generalize-closed",
                        "generalize-open", "remaining-closed", "remaining-open"),
                       "measured for a launch pad above the piece beside it: no connection, "
                       "whichever way that piece's side faces (22 boards, s59-t38, s59-t42, "
                       "s59-t44; 36 search courses played, s59-t64). The 9 boards the app "
                       "refused had nothing else beside the pad. Every pad-step shape in the "
                       "sample has a board. What is left: a pad below its neighbour, and any "
                       "other piece above one"),
    "a second marble at a switch": Plan(
        (), "no board makes it a rule: which marble reaches the switch first is the app's "
        "timing. s58-t48's state search checks every order instead (branch s58-t48)"),
    "a rail and a piece on one side": Plan(
        ("rail-over",), "a rail from a pad 4 up passing over a CURVE at 0"),
    "towers": Plan((), "a model, not one rule: a tile on a tower, the tower's height and "
                   "rails to it are three unknowns, and the census finds no track that "
                   "towers alone hold back"),
    "rails at CATCH": Plan(("catch-rail",), "a flat rail out of a CATCH's way out"),
    "BERNOULLI_SMALL_LEFT rails": Plan(("bernoulli",), "a BERNOULLI_SMALL_LEFT rail falling 6"),
    "BERNOULLI_SMALL_RIGHT rails": Plan(("bernoulli",), "a BERNOULLI_SMALL_RIGHT rail falling 6"),
    "balconies": Plan((), "a model of walls and what stands on them, not one rule"),
    "double balconies": Plan((), "a model of walls and what stands on them, not one rule"),
    "rail ends on a balcony or light base": Plan(
        (), "part of the balcony model: where a balcony stands has to be known first"),
    "two tiles in one cell": Plan((), "a model of a level above occupied cells, not one rule"),
}


@dataclass(frozen=True)
class Unknown:
    label: str
    search: int  # sampled search courses it stops
    colby_tracks: int  # app-saved tracks of Colby's kinds it holds back
    tracks: int  # app-saved tracks it holds back

    @property
    def buildable(self) -> bool:
        """A course built from Colby's kinds holds it."""
        return bool(self.search or self.colby_tracks)


def rank(search: SearchTally, corpus: CorpusTally) -> list[Unknown]:
    labels = set(search.labels) | set(corpus.labels)
    unknowns = [Unknown(lb, search.labels[lb], corpus.colby_labels[lb], corpus.labels[lb])
                for lb in labels]
    return sorted(unknowns, key=lambda u: (-u.search, -u.colby_tracks, -u.tracks, u.label))


def plan_note(u: Unknown) -> str:
    plan = PLANS.get(u.label)
    if not u.buildable:
        return "not from his set: no course of his kinds holds it"
    if plan is None:
        return "not planned"
    if not plan.boards:
        return f"no board: {plan.why}"
    return f"board {', '.join(plan.boards)}: {plan.why}"


def ranking_report(search: SearchTally, stride: int, corpus: CorpusTally, top: int = 15) -> str:
    unknowns = rank(search, corpus)
    lines = [
        f"search: {search.candidates} courses at deliver's widest depth, every {stride}th "
        f"checked: {search.checked}; {dict(search.statuses)}",
        f"corpus: {corpus.tracks} app-saved tracks, {corpus.colby_tracks} built only from kinds "
        "in Colby's set",
        "",
        f"{'rank':>4}  {'unknown':40} {'search':>6} {'(est.)':>8} {'Colby':>6} {'all':>5}  plan",
    ]
    for i, u in enumerate(unknowns[:top], 1):
        lines.append(f"{i:4}  {u.label:40} {u.search:6} {u.search * stride:8} "
                     f"{u.colby_tracks:6} {u.tracks:5}  {plan_note(u)}")
    lines += ["", "forms in the search sample:"]
    for label, forms in sorted(search.forms.items(), key=lambda kv: -sum(kv[1].values())):
        lines.append(f"  {label}: " + "; ".join(f"{f} {n}" for f, n in forms.most_common(6)))
    return "\n".join(lines + step_report(search.steps)
                     + pad_step_report(search.pads, search.pad_courses, board_shapes()))


def step_report(steps: Counter) -> list[str]:
    """The steps between heights in the search sample, every one, then grouped by the lower
    piece and its side, and by how far the step falls."""
    if not steps:
        return []
    by_lower: Counter = Counter()
    by_fall: Counter = Counter()
    for step, n in steps.items():
        by_lower[step.lower] += n
        by_fall[step.high_up - step.low_up] += n
    every = sorted(steps.items(), key=lambda kv: (-kv[1], str(kv[0])))
    return ["", f"steps between heights in the search sample: {sum(steps.values())}",
            *(f"  {step} {n}" for step, n in every),
            "  by the lower piece: " + "; ".join(f"{k} {n}" for k, n in by_lower.most_common()),
            "  by the fall: " + "; ".join(f"{k} {n}" for k, n in sorted(by_fall.items()))]


def pad_step_report(pads: Counter, courses: int, boards: Mapping[Shape, list[str]]) -> list[str]:
    """The sampled courses by the pad step they hold, whatever their verdict, each shape with
    the board tests that hold it (s59-t42); "no board" is the rule's reach no play tested."""
    if not pads:
        return []
    every = sorted(pads.items(), key=lambda kv: (-kv[1], kv[0]))
    return ["", f"pad steps in the sample: {courses} courses hold one; "
                f"by shape ({sum(pads.values())} in all), with the board tests that hold it:",
            *(f"  {shape} {n}: {', '.join(boards.get(shape, ())) or 'no board'}"
              for shape, n in every)]


# --- which way saved rails at a CATCH fall (s59-t18) -----------------------------------
# s59-t16 read some saved rails as falling into a CATCH, by a read it did not keep. Keyed
# by kind and world cell, two CURVEs in one cell, a level's above a baseplate's, get one
# height. Here each tile has its own layer's height.

def catch_rail_falls(course: Course) -> Iterator[int]:
    """Per rail end at a CATCH, how far the rail's other end stands above the CATCH, in
    small stackers; above 0, the rail falls into it. An end not on a layer is skipped."""
    cells: dict[tuple[int, HexVector], list[NodeHeight]] = {}
    for n in node_heights(course):
        cells.setdefault((n.layer.layer_id, n.cell.local_hex_position), []).append(n)
    for rail in course.rail_construction_data:
        ends = [cells.get((e.retainer_id, e.cell_local_hex_pos), [])
                for e in (rail.exit_1_identifier, rail.exit_2_identifier)]
        for here, there in (ends, ends[::-1]):
            catch = [n.height for n in here if n.kind is K.CATCH]
            if catch and there:
                yield max(n.height for n in there) - catch[0]


def catch_rail_report(courses: Iterable[Course]) -> list[str]:
    ways: Counter = Counter()
    into: Counter = Counter()
    for course in courses:
        towers, colby = has_towers(course), colbys_kinds_only(course)
        for fall in catch_rail_falls(course):
            way = "into" if fall > 0 else "flat" if fall == 0 else "out of"
            ways[way] += 1
            if way == "into":
                into["colby"] += colby
                into["towers"] += towers
    return [
        f"rail ends at a CATCH: {sum(ways.values())}; falling out of it {ways['out of']}, "
        f"flat {ways['flat']}, falling into it {ways['into']}",
        f"of the {ways['into']} falling into it: in tracks of Colby's kinds "
        f"{into['colby']}, in courses with towers {into['towers']}",
    ]


# --- the boards ------------------------------------------------------------------------
# Each test is one course from Colby's set, with one unknown; its control is the same
# course with that one term changed back to something measured.

STEP_HEIGHTS = (2, 5)  # the search's commonest steps (this script's forms)
RAIL_OVER_PAD = 4  # the corpus' commonest: a rail end 4 up beside a CURVE at 0
BERNOULLI_FALL = 6  # the corpus' commonest BERNOULLI fall, over 2 cells
# Where a BERNOULLI rail leaving a cell by side s lands, as most app-saved ones do (s59-t16,
# a one-off corpus read: LEFT 158 of 170, RIGHT 137 of 151; the rest turn the other way):
# LEFT at dir(s) + dir(s - 1), arriving by side s + 2; RIGHT at dir(s) + dir(s + 1),
# arriving by side s + 4.
TURNS: Mapping[RailKind, tuple[int, int]] = {
    RailKind.BERNOULLI_SMALL_LEFT: (-1, 2),
    RailKind.BERNOULLI_SMALL_RIGHT: (1, 4),
}


def pad_beside_goal(name: str, pad_up: int) -> Course:
    """A launch pad `pad_up` small stackers up, a GOAL_BASIN at 0 beside it to the E."""
    return build(Test(name, ((K.STARTER, (0, 0), starter_rot(E), pad_up),
                             (K.GOAL_BASIN, off(E), basin_rotation(E), 0))))[1]


def closed_beside(name: str, low: K, side: int, pad_up: int, low_up: int) -> Course:
    """A pad `pad_up` up with a `low` piece `low_up` up at its NW port, turned so its side
    `side`, which takes no marble in, faces the pad. The pad's route leaves E down the
    shortest STRAIGHT rail whose limit carries a fall of `pad_up` (2 cells up to 5, 3 cells
    to 7) into a GOAL_BASIN, as `straight_rail`; where `low` is the set's one GOAL_BASIN,
    into a CURVE turning SE to a GOAL_RAIL instead."""
    length = min(n for n, drop in track_graph.RAIL_MAX_DROP.items() if drop >= pad_up)
    end = off(*(E,) * length)
    goal = ((K.CURVE, end, rot_for(0, W), 0),
            (K.GOAL_RAIL, off(*(E,) * length, SE), rot_for(track_graph.GOAL_RAIL_ENTRANCE, NW),
             0)) if low is K.GOAL_BASIN else ((K.GOAL_BASIN, end, basin_rotation(E), 0),)
    return build(Test(name, ((K.STARTER, (0, 0), starter_rot(E), pad_up),
                             (low, off(NW), rot_for(side, SE), low_up), *goal),
                      rails=(((0, 0), False, end, False, E),)))[1]


# Each piece of fixed tracks, in its own frame: the side it leaves by, entered by a side.
TRACKS: Mapping[K, Mapping[int, int | None]] = {
    K.CURVE: track_graph.CURVE_TRACKS,
    K.CROSS: track_graph.CROSS_TRACKS,
    K.THREEWAY: track_graph.THREEWAY_TRACKS,
    K.SWITCH_LEFT: track_graph.SWITCH_LEFT_TRACKS,
    K.SWITCH_RIGHT: track_graph.SWITCH_RIGHT_TRACKS,
}


def open_beside(name: str, low: K, side: int, pad_up: int) -> Course:
    """A pad `pad_up` up, a `low` piece at 0 beside it to the E entered by its side `side`,
    which takes a marble in, and on by that track's other end to a GOAL_BASIN at 0."""
    rot = rot_for(side, W)
    leave = TRACKS[low][side]
    if leave is None:
        raise ValueError(f"{low.name} holds a marble entered by its side {side}")
    out = (leave + rot) % 6
    return build(Test(name, ((K.STARTER, (0, 0), starter_rot(E), pad_up),
                             (low, off(E), rot, 0),
                             (K.GOAL_BASIN, off(E, out), basin_rotation(out), 0))))[1]


def rail_over(name: str, with_curve: bool) -> Course:
    """A pad 4 up, a 3-cell rail E falling 4 into a GOAL_BASIN; under its first cell, a CURVE
    at 0 turned so the side facing the pad has no way in."""
    curve = ((K.CURVE, off(E), rot_for(1, W), 0),) if with_curve else ()
    goal = off(E, E, E)
    return build(Test(name, ((K.STARTER, (0, 0), starter_rot(E), RAIL_OVER_PAD),
                             (K.GOAL_BASIN, goal, basin_rotation(E), 0), *curve),
                      rails=(((0, 0), False, goal, False, E),)))[1]


def catch_out(name: str, rail: bool) -> Course:
    """`probe_spiral_height`'s measured level at its NW corner, with a DROP: a pad on the
    level, the DROP at the corner, a CATCH 7 below out NW, and a GOAL_BASIN beside the
    CATCH, or two cells on at the end of a flat rail."""
    catch = off(NW, NW)
    goal = off(NW, NW, NW, NW) if rail else off(NW, NW, NW)
    rails = ((catch, False, goal, False, NW),) if rail else ()
    return build(Test(name, ((K.CATCH, catch, rot_for(2, NW), 0),
                             (K.GOAL_BASIN, goal, basin_rotation(NW), 0)),
                      level=((K.STARTER, off(NW), starter_rot(NW)),
                             (K.DROP, catch, rot_for(2, (NW + 3) % 6))),
                      rails=rails))[1]


def bernoulli(name: str, kind: RailKind) -> Course:
    """A pad 6 up and a rail of `kind` out of its E side, falling 6 into a GOAL_BASIN."""
    step, arrive = TURNS[kind]
    far = HexVector(0, 0).neighbor(E).neighbor((E + step) % 6)
    side = (E + arrive) % 6
    centre, course = build(Test(name, ((K.STARTER, (0, 0), starter_rot(E), BERNOULLI_FALL),
                                       (K.GOAL_BASIN, (far.y, far.x),
                                        basin_rotation((side + 3) % 6), 0))))
    rail = RailConstructionData(rail_end(course, centre, E), rail_end(course, centre + far, side),
                                kind)
    return replace(course, rail_construction_data=(rail,))


def straight_rail(name: str, fall: int) -> Course:
    """A pad `fall` up and a 2-cell STRAIGHT rail E falling `fall` into a GOAL_BASIN."""
    goal = off(E, E)
    return build(Test(name, ((K.STARTER, (0, 0), starter_rot(E), fall),
                             (K.GOAL_BASIN, goal, basin_rotation(E), 0)),
                      rails=(((0, 0), False, goal, False, E),)))[1]


# --- lifting one rule: the checker's reading with that rule measured as "it joins" ------

def step_joins(course: Course) -> TrackVerdict:
    """A step between heights read as a join, as at one height."""
    with patch.object(track_graph._Walk, "_unmeasured_step", lambda *_: None):
        return check_course(course)


def rail_wins(course: Course) -> TrackVerdict:
    """A rail leaving by a side with a piece beside it carries the marble as if none were."""
    with patch.object(track_graph, "_side_by_side_at_two_heights", lambda *_: None):
        return check_course(course)


def catch_takes_rails(course: Course) -> TrackVerdict:
    """A CATCH joins a rail as the pieces in RAIL_PIECES do."""
    with patch.object(track_graph, "RAIL_PIECES", track_graph.RAIL_PIECES | {K.CATCH}):
        return check_course(course)


def bernoulli_carries(course: Course) -> TrackVerdict:
    """A BERNOULLI rail carries the marble as a STRAIGHT one does, down BERNOULLI_FALL over 2."""
    rails = tuple(replace(r, rail_kind=RailKind.STRAIGHT) for r in course.rail_construction_data)
    drops = {**track_graph.RAIL_MAX_DROP, 2: BERNOULLI_FALL}
    with patch.object(track_graph, "RAIL_MAX_DROP", drops):
        return check_course(replace(course, rail_construction_data=rails))


@dataclass(frozen=True)
class Case:
    """One course. A test has `refusal`, its UNMEASURED reason with cells blanked (the audit's
    `detail`); a control has None and reads VALID. `reads` is what a test reads once a task
    has built its rule from the play: VALID where it finished, INVALID where the app refused
    it; None while the rule is unbuilt."""

    name: str
    make: Callable[[], Course]
    sha256: str
    code: str | None
    declared: str
    refusal: str | None = None
    reads: TrackStatus | None = None


@dataclass(frozen=True)
class Board:
    """One unknown's courses, played in one night round, and the reading that lifts it."""

    name: str
    lift: Callable[[Course], TrackVerdict]
    cases: tuple[Case, ...]
    declared: str


FINISH = "finished: the trail ends in the GOAL_BASIN"
FINISH_ROUTE = "finished: one trail, ending in the route's goal"
PALE = "inactive"  # the play button's reading when the app refuses the layout (#57)
REFUSED = "refused: a pale play button, the app refuses the layout"
# Uploaded 2026-12-17 (s59-t16). scripts/night_plans/s60-unknowns.json plays each board in
# one round, tests first, then the control.
BOARDS: tuple[Board, ...] = (
    Board(
        "step-down", step_joins,
        (
            Case("step2", lambda: pad_beside_goal("unknowns-step2", 2),
                 "18cc693a128efa36a81f62d374d89fed990ff9606c72bf7315db46cfa9456e5e", "UZZS7P4JUP",
                 "any", "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.INVALID),
            Case("step5", lambda: pad_beside_goal("unknowns-step5", 5),
                 "86fd67c062d93f673e25e80c1d47cbbcc975b198f2ea969511e8f7c610c4d412", "G8N55XYU7J",
                 "any", "pieces side by side at heights 5 and 0: unmeasured",
                 TrackStatus.INVALID),
            Case("step0", lambda: pad_beside_goal("unknowns-step0", 0),
                 "d14983fc5574a03d1c22b55b5b0fe62c73cbce740c7d4537986a1bf71dc16031", "PKASEE5GTD",
                 FINISH),
        ),
        "step0 (the control, pad and basin at one height) finishes. step2 and step5 are "
        "declared any: a trail ending in the basin says a marble steps down that far into the "
        "piece beside; no trail says the pad loads no marble there (no connection); a trail "
        "ending outside the basin says it loads and falls short",
    ),
    Board(
        "rail-over", rail_wins,
        (
            Case("rail_over_curve", lambda: rail_over("unknowns-rail-over", True),
                 "0551e20d895bde4288f866116250f89eab6bc505195c69c5274f457e99160308", "ZO4GOXNRB9",
                 "any", "cell (y, x) has a rail and a piece beside it on side 0"),
            Case("rail_clear", lambda: rail_over("unknowns-rail-clear", False),
                 "0429631ba8cc1d61ced08b5f7b4e75bbe42166865e5ef6c9639ecc0e88aafed7", "3RZDMBJI54",
                 FINISH),
        ),
        "rail_clear (the control, no CURVE under the rail) finishes. rail_over_curve is "
        "declared any: a trail ending in the basin says the rail carries the marble over a "
        "lower piece beside it; a trail stopping at the CURVE's cell, or no trail, says the "
        "piece beside it gets in the way; a pale play button says the app refuses the layout",
    ),
    Board(
        "catch-rail", catch_takes_rails,
        (
            Case("catch_rail", lambda: catch_out("unknowns-catch-rail", True),
                 "5237338860cf15e033f7289257b2eaa55976f7995789aa23e0d6220ee19da8d8", "IWG9UZCJCF",
                 "any", "a rail end at CATCH: no run has measured one"),
            Case("catch_beside", lambda: catch_out("unknowns-catch-beside", False),
                 "e54fa28b4be15bf19d99ae3a882c7a007c76a3a5d5bc5ea53d0a2be0c8e06a51", "WJEF6IGLCO",
                 FINISH),
        ),
        "catch_beside (the control, the basin beside the CATCH) finishes. catch_rail is "
        "declared any: a trail out of the CATCH ending in the basin two cells on says a rail "
        "carries the marble out of a CATCH; a trail stopping at the CATCH says it does not",
    ),
    Board(
        "bernoulli", bernoulli_carries,
        (
            Case("bernoulli_left", lambda: bernoulli("unknowns-bernoulli-left",
                                                     RailKind.BERNOULLI_SMALL_LEFT),
                 "dc264648307c0b632d68c306e2f50ea42baca0cf2952d4cfb1a566dc84bf1b46", "53BGHGUWAD",
                 "any", "a BERNOULLI_SMALL_LEFT rail: only STRAIGHT is measured"),
            Case("bernoulli_right", lambda: bernoulli("unknowns-bernoulli-right",
                                                      RailKind.BERNOULLI_SMALL_RIGHT),
                 "acc51d0c322e63b2ed00e724f40a9fa391ef2583fb2d937c151f1c387c5ad0d0", "R4TEGL8DMT",
                 "any", "a BERNOULLI_SMALL_RIGHT rail: only STRAIGHT is measured"),
            Case("straight5", lambda: straight_rail("unknowns-straight5", 5),
                 "5d0ad44aff726f53682ad00f776041fda9e02fa7afd1d6ddd4f822728850f5ce", "KSI4JZPSIC",
                 FINISH),
        ),
        "straight5 (the control, a STRAIGHT rail falling 5, its measured limit) finishes. "
        "bernoulli_left and bernoulli_right are declared any, each read alone: a trail ending "
        "in the basin says that rail, turning as the corpus lays it, carries the marble down 6; "
        "no trail, or one ending short of the basin, says it does not as laid here",
    ),
    # s59-t32: the search's steps by the lower piece's side (this script's step report).
    # step-down above tried an open basin side, 3 of 65; a closed side is 48 of 65.
    # Uploaded 2026-12-18; scripts/night_plans/s59-followup.json plays them.
    Board(
        "step-closed", step_joins,
        (
            Case("basin_closed",
                 lambda: closed_beside("unknowns-basin-closed", K.GOAL_BASIN, 3, 2, 0),
                 "92f0f2e172f7cdc94378848a67a36612054591f01f9802108ee026dbb2e7f9ce", "FAMAHTUWHZ",
                 "any", "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("basin_closed_control",
                 lambda: closed_beside("unknowns-basin-closed-control", K.GOAL_BASIN, 3, 2, 2),
                 "d38dd76fdac03418ec0054ae5812d2f84b43b00c3d4775da8796bb649c5e6456", "NDE5HB6N9V",
                 FINISH_ROUTE),
            Case("curve_closed",
                 lambda: closed_beside("unknowns-curve-closed", K.CURVE, 1, 5, 0),
                 "26c38fbfb45356411f79b77b03fbaf404d642c788f8f5515ba2e0acf3d7d1ed7", "JEQ3HSZ7WB",
                 "any", "pieces side by side at heights 5 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("curve_closed_control",
                 lambda: closed_beside("unknowns-curve-closed-control", K.CURVE, 1, 5, 5),
                 "ed9f478a45858adc476561680cda455013918cba070bf66cb23ed8754a58be0e", "DYF6XKBKGB",
                 FINISH_ROUTE),
            Case("goal_rail_closed",
                 lambda: closed_beside("unknowns-goal-rail-closed", K.GOAL_RAIL, 3, 2, 0),
                 "6a8d0aa70a009259e58d9203df90f07aba8d286fda43286be5011e99576b3181", "MEQGF78C5P",
                 "any", "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("goal_rail_closed_control",
                 lambda: closed_beside("unknowns-goal-rail-closed-control", K.GOAL_RAIL, 3, 2, 2),
                 "97a1d4d73041095af37a6f9bbe44121303594b3836c0c4367bb8ba06e3615ef6", "U5VXOOQ72S",
                 FINISH_ROUTE),
        ),
        "each control (the lower piece raised to the pad's height) finishes, one trail ending "
        "in the route's goal. basin_closed, curve_closed and goal_rail_closed are declared any, "
        "each read alone: a white play button and one trail ending in the route's goal says a "
        "lower piece whose side to a raised pad takes no marble in is no connection, as at one "
        "height; a pale play button says the app refuses the layout; a second trail, from the "
        "pad's NW port, says the pad loads a marble toward that closed side",
    ),
    Board(
        "step-open", step_joins,
        (
            Case("curve_open", lambda: open_beside("unknowns-curve-open", K.CURVE, 2, 2),
                 "de5de5d5e71c5a22cf75bccb96126b43f98f51e50e3bab28fb063c320379323b", "UNFJB7TCKU",
                 "any", "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.INVALID),
            Case("curve_open_control",
                 lambda: open_beside("unknowns-curve-open-control", K.CURVE, 2, 0),
                 "7e03e5bb511eddd9edea1f1035fdd874f23a58c2105faf7191300e4034bde754", "8SQ8YRC5V6",
                 FINISH),
        ),
        "curve_open_control (the pad and the CURVE at one height) finishes. curve_open is "
        "declared any: a pale play button says the app refuses a raised pad beside a lower "
        "open side on a CURVE too, as beside the basin (UZZS7P4JUP); a white button and a "
        "trail ending in the basin says a marble steps down 2 into a CURVE; a white button "
        "and a trail ending outside the basin says it loads and misses",
    ),
    # s59-t42: s59-t38's rule reaches 47 of the 80 sampled courses through a piece or a
    # height no board played (this script's pad-step report). One test per shape, the
    # commonest by count, with the three pieces no board put below a pad; each test is
    # declared by the rule. Uploaded 2026-12-18; scripts/night_plans/s59-generalize.json.
    # Played 2026-12-18 (screenshots/night/20261218-143110): every test as declared, every
    # control finished; `reads` is that play.
    Board(
        "generalize-closed", step_joins,
        (
            Case("switch_right_closed2",
                 lambda: closed_beside("unknowns-switch-right-closed2", K.SWITCH_RIGHT, 3, 2, 0),
                 "c8a28bd26c287cf39b19230e1e72f9c591f03e56cc5975157617a8c6ad0c2b3e", "W7TBQ9GM7M",
                 FINISH_ROUTE, "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("switch_right_closed2_control",
                 lambda: closed_beside("unknowns-switch-right-closed2-control", K.SWITCH_RIGHT,
                                       3, 2, 2),
                 "ec66912d0874d35ea389f82b0368877b6c72585f5b6b8888ff3a1d1bb6f6b9b5", "4G444Z94J7",
                 FINISH_ROUTE),
            Case("switch_right_closed5",
                 lambda: closed_beside("unknowns-switch-right-closed5", K.SWITCH_RIGHT, 3, 5, 0),
                 "6aaeb1fdb2390355a49ebb27d6a4a0ad88b3fd441dd01230d0fde8cb6a4f31d0", "XI2C68LFDJ",
                 FINISH_ROUTE, "pieces side by side at heights 5 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("switch_right_closed5_control",
                 lambda: closed_beside("unknowns-switch-right-closed5-control", K.SWITCH_RIGHT,
                                       3, 5, 5),
                 "c653f14b231ae4eae3df41b20c0c7074ccdc26d6d3a48cc5d7673e792fc78566", "SHOT5RLOQL",
                 FINISH_ROUTE),
            Case("curve_closed2",
                 lambda: closed_beside("unknowns-curve-closed2", K.CURVE, 1, 2, 0),
                 "466457fa853d3df6e23374c1d00827a280a5ac36af683f35ff1954e08ca10902", "6DYRBP6KTV",
                 FINISH_ROUTE, "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("curve_closed2_control",
                 lambda: closed_beside("unknowns-curve-closed2-control", K.CURVE, 1, 2, 2),
                 "03cdd51df48baa234474cf8a93cf9324e3d282f3de27fa4a44fcf3effad5267b", "DEM2Q4L267",
                 FINISH_ROUTE),
            Case("basin_closed5",
                 lambda: closed_beside("unknowns-basin-closed5", K.GOAL_BASIN, 3, 5, 0),
                 "54f2ad7ea0e06c2849bf745b1296da530602a03ebc922735913833614841fd3a", "UI3EYKFXGP",
                 FINISH_ROUTE, "pieces side by side at heights 5 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("basin_closed5_control",
                 lambda: closed_beside("unknowns-basin-closed5-control", K.GOAL_BASIN, 3, 5, 5),
                 "47fd0b2d824016494995cabf6aefaf5d26688c581aa1f1cb3983ca363aa2af4e", "GUUEOO84D2",
                 FINISH_ROUTE),
            Case("goal_rail_closed5",
                 lambda: closed_beside("unknowns-goal-rail-closed5", K.GOAL_RAIL, 3, 5, 0),
                 "55abfe263aee99d888babab65e4eb0b0634e6667c4c1e294a759895620dd53ac", "PNY899VFEK",
                 FINISH_ROUTE, "pieces side by side at heights 5 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("goal_rail_closed5_control",
                 lambda: closed_beside("unknowns-goal-rail-closed5-control", K.GOAL_RAIL,
                                       3, 5, 5),
                 "3cfc985130cb3d5ed4be147e00216fdd17e4d4a3e1931cca0b8ed81d621291e2", "XCVE4C5QA8",
                 FINISH_ROUTE),
        ),
        "s59-t38's rule, built from closed sides played 2 and 5 up, declares each test: "
        "finished, one trail ending in the route's goal, because a lower piece whose side to a "
        "raised pad takes no marble in is no connection, as at one height. Each control (the "
        "lower piece raised to the pad's height) finishes the same way. Each test is read "
        "alone, beside its own control. A pale play button on a test says the app refuses that "
        "piece at that height even with a closed side: the rule's closed half does not reach "
        "it. A second trail, from the pad's NW port, says the pad loads a marble toward the "
        "closed side. A control that does not finish voids its test's reading",
    ),
    Board(
        "generalize-open", step_joins,
        (
            Case("threeway_open2",
                 lambda: open_beside("unknowns-threeway-open2", K.THREEWAY, 1, 2),
                 "668e29125e3cbba7e62ae41dd8f97919de7ab62f8150bf15de0fb5e9958eb730", "A4Y7IGZ9TA",
                 REFUSED, "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.INVALID),
            Case("threeway_open2_control",
                 lambda: open_beside("unknowns-threeway-open2-control", K.THREEWAY, 1, 0),
                 "52835392ad1fc00653bf59ad68b6ac46c47123d3430fad20b433bd70a455d874", "JWQWV22CJQ",
                 FINISH),
            Case("cross_open5", lambda: open_beside("unknowns-cross-open5", K.CROSS, 1, 5),
                 "d5f2f96b565b34895b75b3d2eb62858ed4b5e0c7c072713c407988977f3224d6", "Z63IVUZ72I",
                 REFUSED, "pieces side by side at heights 5 and 0: unmeasured",
                 TrackStatus.INVALID),
            Case("cross_open5_control",
                 lambda: open_beside("unknowns-cross-open5-control", K.CROSS, 1, 0),
                 "231fb17fa1610b736aa83f39bd32b519f14dcc9c044126d252e72960f22f8b20", "JRQP4DCWIK",
                 FINISH),
            Case("curve_open5", lambda: open_beside("unknowns-curve-open5", K.CURVE, 2, 5),
                 "ba680b071eb4f4f8e2028d3fa89f11999b0b6ede1ce25cdc34569014d9f17066", "CCAUOMFJ2F",
                 REFUSED, "pieces side by side at heights 5 and 0: unmeasured",
                 TrackStatus.INVALID),
            Case("curve_open5_control",
                 lambda: open_beside("unknowns-curve-open5-control", K.CURVE, 2, 0),
                 "fb4549f2bf9457ebbf8f3adc71f47b034cf0d614011bbafcd15444570bf62482", "L69UZODEOX",
                 FINISH),
        ),
        "s59-t38's rule, built from open sides played on the GOAL_BASIN 2 and 5 up and the "
        "CURVE 2 up, declares each test: refused, a pale play button. Each control (the pad "
        "lowered to the piece's height) finishes, its trail ending in the GOAL_BASIN. Each test "
        "is read alone, beside its own control. A white button and a trail ending in the basin "
        "says a marble steps down into that piece: the rule's open half does not reach it, and "
        "courses the rule calls invalid would play. A white button and a trail ending outside "
        "the basin says the marble loads and misses. A control that does not finish voids its "
        "test's reading",
    ),
    # s59-t44: the 8 shapes s59-t42 left with no board, 14 of the 80 sampled courses, one
    # test each. Uploaded 2026-12-18; scripts/night_plans/s59-remaining-steps.json.
    # Played 2026-12-18 (screenshots/night/20261218-150632): every test as declared, every
    # control finished; `reads` is that play.
    Board(
        "remaining-closed", step_joins,
        (
            Case("basin_closed7",
                 lambda: closed_beside("unknowns-basin-closed7", K.GOAL_BASIN, 3, 7, 0),
                 "ec0d64fcd21984196fbec91e597e7580d2b598d5257d174094bc593f8cdea1c4", "K28BJ44OCN",
                 FINISH_ROUTE, "pieces side by side at heights 7 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("basin_closed7_control",
                 lambda: closed_beside("unknowns-basin-closed7-control", K.GOAL_BASIN, 3, 7, 7),
                 "4fdca6eaf18c55ab3246a4bfac8e9dc8e11dfba07b8f4d1aa180c4aca5cc6be6", "5PV3FNLXPS",
                 FINISH_ROUTE),
            Case("switch_left_closed2",
                 lambda: closed_beside("unknowns-switch-left-closed2", K.SWITCH_LEFT, 1, 2, 0),
                 "5c29bd5276cca4822d7977317ebeac8d331548461a7d17826f0acf1a026eaedf", "KIQDVEVEX3",
                 FINISH_ROUTE, "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("switch_left_closed2_control",
                 lambda: closed_beside("unknowns-switch-left-closed2-control", K.SWITCH_LEFT,
                                       1, 2, 2),
                 "60e1d155205962853e8fe28771e2bc8af12dfac370a3b717d858b33328aea0a9", "M4DALZOPY8",
                 FINISH_ROUTE),
            Case("basin_closed4",
                 lambda: closed_beside("unknowns-basin-closed4", K.GOAL_BASIN, 3, 4, 0),
                 "46366e58e2d946fcc4bb5fd8782819d4f2e686d110635c4dea96a905d8b49b45", "2QMB978F6H",
                 FINISH_ROUTE, "pieces side by side at heights 4 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("basin_closed4_control",
                 lambda: closed_beside("unknowns-basin-closed4-control", K.GOAL_BASIN, 3, 4, 4),
                 "6e4f1a253dd49d2b9ee93984c75f7136323ca9233fd4af3272a26439272c12e4", "HOTAD8ESTV",
                 FINISH_ROUTE),
            Case("cross_closed2",
                 lambda: closed_beside("unknowns-cross-closed2", K.CROSS, 3, 2, 0),
                 "d9cbb43fb365a384c02e1f6caf83dd57ec8f2f85d8824ba09fa31e927e863bcf", "GIV24FTLQL",
                 FINISH_ROUTE, "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("cross_closed2_control",
                 lambda: closed_beside("unknowns-cross-closed2-control", K.CROSS, 3, 2, 2),
                 "3314f19816394085214eab9c08955e1981f6371cf49382bd3a92718bd1749df0", "YKCF66F7Z2",
                 FINISH_ROUTE),
            Case("goal_rail_closed4",
                 lambda: closed_beside("unknowns-goal-rail-closed4", K.GOAL_RAIL, 3, 4, 0),
                 "0aeff35f16edebbe58b41d2d97b5d7d1c5ac9a998a1ece2ede59b915f752f453", "RV2467HHTB",
                 FINISH_ROUTE, "pieces side by side at heights 4 and 0: unmeasured",
                 TrackStatus.VALID),
            Case("goal_rail_closed4_control",
                 lambda: closed_beside("unknowns-goal-rail-closed4-control", K.GOAL_RAIL,
                                       3, 4, 4),
                 "f94705b238604124d3edc3f0da8d1ffbb95265108ff6c370c42471358e6d936b", "J2RLKWCSBC",
                 FINISH_ROUTE),
        ),
        "s59-t38's rule, which every played step board agreed with (closed sides of the "
        "GOAL_BASIN, CURVE, GOAL_RAIL and SWITCH_RIGHT, 2 and 5 up), declares each test: "
        "finished, one trail ending in the route's goal, because a lower piece whose side to a "
        "raised pad takes no marble in is no connection, as at one height. Each control (the "
        "lower piece raised to the pad's height) finishes the same way. Each test is read "
        "alone, beside its own control. A pale play button on a test says the app refuses that "
        "piece or that height even with a closed side: the rule's closed half does not reach "
        "a pad 4 or 7 up, a SWITCH_LEFT or a CROSS, whichever the test changed, and deliver "
        "would hand out courses that do not play. A second trail, from the pad's NW port, says "
        "the pad loads a marble toward the closed side. A control that does not finish voids "
        "its test's reading; basin_closed7's route is a 3-cell rail falling 7, its length's "
        "limit",
    ),
    Board(
        "remaining-open", step_joins,
        (
            Case("switch_right_open5",
                 lambda: open_beside("unknowns-switch-right-open5", K.SWITCH_RIGHT, 4, 5),
                 "ccb8294d1775d96b58a15e77d18eb1a4df0b32ab551bb861267998515d154a05", "PIKFZA3HCV",
                 REFUSED, "pieces side by side at heights 5 and 0: unmeasured",
                 TrackStatus.INVALID),
            Case("switch_right_open5_control",
                 lambda: open_beside("unknowns-switch-right-open5-control", K.SWITCH_RIGHT, 4, 0),
                 "9446d0e876bb333e555ea042dce56c6b2e922374b434cb8eed0ff59263e9603a", "7O7ATLT3EZ",
                 FINISH),
            Case("threeway_open5",
                 lambda: open_beside("unknowns-threeway-open5", K.THREEWAY, 1, 5),
                 "be4db1b24b30a9900a839e99821d91182444224a1d759242bb193975a1106b3e", "PB58NQFKR8",
                 REFUSED, "pieces side by side at heights 5 and 0: unmeasured",
                 TrackStatus.INVALID),
            Case("threeway_open5_control",
                 lambda: open_beside("unknowns-threeway-open5-control", K.THREEWAY, 1, 0),
                 "3d6799cc375a5d1df6ee7984786fe6a1a6a6f4ece4d9daebeac46527e3eba572", "6URVD2OP24",
                 FINISH),
            Case("cross_open2", lambda: open_beside("unknowns-cross-open2", K.CROSS, 1, 2),
                 "2e523b002ee80a41be8d7e61abadd27ef7c317c486467a87d14d060ab5eeebd2", "IVT28AQ8HT",
                 REFUSED, "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.INVALID),
            Case("cross_open2_control",
                 lambda: open_beside("unknowns-cross-open2-control", K.CROSS, 1, 0),
                 "59c98ac2fe15b7974ed87ff9b753723812d0209685a4e4b330c3fe8ecb8bbc93", "6IJBDX49OZ",
                 FINISH),
        ),
        "s59-t38's rule, which every played step board agreed with (open sides of the "
        "GOAL_BASIN 2 and 5 up, the CURVE 2 and 5 up, the THREEWAY 2 up and the CROSS 5 up), "
        "declares each test: refused, a pale play button. Each control (the pad lowered to the "
        "piece's height) finishes, its trail ending in the GOAL_BASIN. Each test is read alone, "
        "beside its own control. A white button and a trail ending in the basin says a marble "
        "steps down into that piece: the rule's open half does not reach a switch's open side, "
        "a THREEWAY 5 up or a CROSS 2 up, whichever the test changed, and courses the rule "
        "calls invalid would play. A white button and a trail ending outside the basin says "
        "the marble loads and misses. A control that does not finish voids its test's reading",
    ),
)


def board(name: str) -> Board:
    return next(b for b in BOARDS if b.name == name)


def board_shapes() -> dict[Shape, list[str]]:
    """Each pad step shape a board's test holds, with those tests as 'name code'."""
    out: dict[Shape, list[str]] = {}
    for b in BOARDS:
        for case in b.cases:
            if case.refusal is not None:
                for step in pad_steps(case.make()):
                    out.setdefault(shape_of(step), []).append(f"{case.name} {case.code}")
    return out


def errors(course: Course) -> list[str]:
    """What `validate_strict` raises on against Colby's set."""
    try:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    except ValidationError as e:
        return [f"{v.rule.name}: {v.message}" for v in e.violations]
    return []


def problems(b: Board, case: Case, course: Course) -> list[str]:
    """Why the case is not ready to play: empty when it isolates its one unknown."""
    out = errors(course)
    plain = check_course(course)
    expected = TrackStatus.VALID if case.refusal is None else case.reads
    if expected is not None:
        if plain.status is not expected:
            out.append(f"reads {plain.status.name} ({plain.reason}), not {expected.name}")
        return out
    if plain.status is not TrackStatus.UNMEASURED or detail(plain.reason) != case.refusal:
        out.append(f"reads {plain.status.name} ({plain.reason}), not '{case.refusal}'")
    lifted = b.lift(course)
    if lifted.status is not TrackStatus.VALID:
        out.append(f"with {b.lift.__name__}: {lifted.status.name} ({lifted.reason})")
    return out


def sha256_of(course: Course) -> str:
    return hashlib.sha256(serialize_course(course)).hexdigest()


def boards_report(upload: bool = False) -> list[str]:
    out = []
    for b in BOARDS:
        for case in b.cases:
            course = case.make()
            sha = sha256_of(course)
            wrong = problems(b, case, course)
            code = case.code
            if upload and code is None and not wrong and sha == case.sha256:
                from traxgen.uploader import upload_course_with_retry

                code, _attempts = upload_course_with_retry(serialize_course(course))
            verdict = check_course(course)
            out.append(f"{b.name}/{case.name}: sha256 {sha} (pinned: {sha == case.sha256}); "
                       f"checker {verdict.status.name} ({verdict.reason}); "
                       f"lifted {b.lift(course).status.name}; "
                       f"{'; '.join(wrong) or 'ready'}; code {code}")
    return out


def runs_of(folder: Path) -> list[Path]:
    """Every run `probe_finish_frames` wrote for one code, oldest first: the code's own
    folder, then run_<n> by n. A replay with `runs` 2 writes two, and both are read."""
    numbered = sorted((p for p in folder.glob("run_*") if (p / "frames.json").exists()),
                      key=lambda p: int(p.name.split("_")[1]))
    own = [folder] if (folder / "frames.json").exists() else []
    return own + numbered


def run_line(case: Case, course: Course, run: Path) -> str:
    """One run's readings: the play button, the trail, the burst, and what they say."""
    from traxgen.trail import read_run

    meta = json.loads((run / "frames.json").read_text())
    placement = placement_of(meta)
    head = f"{case.name} {case.code} [{run.name}]"
    frames = int(meta.get("frames") or 0)
    if placement != PALE and ("error" in meta or not frames):
        return f"{head}: no run ({meta.get('error', 'no frames')})"
    seen = "no frames"
    finished = None
    if frames:
        after = [(run / f"after_{i:02d}.png").read_bytes() for i in range(frames)]
        trail = read_run((run / "before.png").read_bytes(), after, course)
        seen, finished = trail.reason, trail.finished
    reading = REFUSED if placement == PALE else {
        True: "finished", False: "not finished", None: "unread"}[finished]
    return (f"{head}: placement {placement}; trail {seen}; burst {meta.get('finish')} "
            f"({meta.get('finish_sparkles')} sparkles); reads as: {reading}; "
            f"declared {case.declared}")


def judge(name: str, frames_root: Path = FRAMES_ROOT) -> list[str]:
    """One line per run of each course of board `name`, oldest first, and what was declared."""
    b = board(name)
    out = [f"{b.name}: {b.declared}"]
    for case in b.cases:
        course = case.make()
        if sha256_of(course) != case.sha256:
            out.append(f"{case.name}: the course no longer builds to its pinned sha256")
            continue
        runs = runs_of(frames_root / case.code) if case.code else []
        if not runs:
            out.append(f"{case.name} {case.code}: no run (no frames)")
        out += [run_line(case, course, run) for run in runs]
    return out


# --- every played course against the checker, one row each (s59-t64) -------------------

@dataclass(frozen=True)
class PlayedRow:
    """One played course against the checker: its pad steps, how many ways out the checker
    counts for the pad's marbles (a step is none), the checker's reading and what the app
    did. `result` is the play in one word: finished, missed, refused (a pale play button)
    or unread. `play` counts a course's saved runs from 1, oldest first: a course played
    again has a row per play (s59-t67)."""

    code: str
    source: str
    steps: str
    ways_out: int
    status: TrackStatus
    result: str
    played: str
    play: int = 1

    @property
    def agrees(self) -> bool | None:
        """Whether the checker reads the course as it played; None where either is silent."""
        if self.result == "unread" or self.status is TrackStatus.UNMEASURED:
            return None
        return (self.status is TrackStatus.VALID) == (self.result == "finished")

    def __str__(self) -> str:
        said = {True: "as played", False: "NOT AS PLAYED", None: "no reading"}[self.agrees]
        return (f"{self.code} | {self.source} | play {self.play} | {self.steps or 'none'} | "
                f"{self.ways_out} | {self.status.name} | {self.played} | {said}")


def played_rows(code: str, source: str, course: Course, frames_root: Path,
                recorded: tuple[str, str] | None = None) -> list[PlayedRow]:
    """A row per saved run of `code`, oldest first, each read from its frames (`read_play`).
    With no run on this machine, one row: `recorded`, the play its case records, marked as
    such, or unread."""
    steps = "; ".join(sorted({str(shape_of(s)) for s in pad_steps(course)}))
    ways, status = pad_routes(course), check_course(course).status
    plays = [read_play(course, run) for run in runs_of(frames_root / code)]
    if not plays and recorded is not None:
        plays = [(recorded[0], f"{recorded[1]} (as recorded: no frames here)")]
    return [PlayedRow(code, source, steps, ways, status, result, played, play)
            for play, (result, played) in enumerate(plays or [read_play(course, None)], 1)]


def read_play(course: Course, run: Path | None) -> tuple[str, str]:
    """One saved run as `probe_step_sample`'s judge reads it: the play in one word and in
    full. A pale play button is refused; else the trail decides finished or missed (D117)."""
    from scripts import probe_step_sample as sample  # it imports this module

    play = sample.play_of(course, run)
    if isinstance(play, str):
        return "unread", f"no run ({play})"
    if play.placement == PALE:
        return "refused", REFUSED
    return ({True: "finished", False: "missed", None: "unread"}[play.trail.finished],
            f"placement {play.placement}; trail {play.trail.reason}; burst "
            f"{play.burst.status.value}, {play.burst.peak_sparkles} sparkles")


def board_rows(frames_root: Path = FRAMES_ROOT) -> list[PlayedRow]:
    """The step boards, tests and controls, each saved run read from its frames. Where a
    course has no frames on this machine, its row takes the play its case records:
    `Case.reads` for a test, finished for a control."""
    out = []
    for b in BOARDS:
        built = [(case, case.make()) for case in b.cases]
        if not any(case.reads is not None and pad_steps(course) for case, course in built):
            continue
        for case, course in built:
            refused = case.reads is TrackStatus.INVALID
            recorded = ("refused", REFUSED) if refused else ("finished", FINISH_ROUTE)
            out += played_rows(str(case.code), f"{b.name}/{case.name}", course, frames_root,
                               recorded)
    return out


def manifest_courses(manifest: Path, source: str) -> Iterator[tuple[str, str, Course]]:
    """Each row of a probe's manifest as (code, where from, course), the course parsed from
    its uploaded file. Nothing where the files are not on this machine."""
    if not manifest.exists():
        return
    for row in json.loads(manifest.read_text())["courses"]:
        data = (manifest.parent / row["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise ValueError(f"{row['file']} does not match the manifest's sha256")
        yield row["code"], f"{source}/{row['name']}", parse_course(data)


def sample_rows(frames_root: Path = FRAMES_ROOT) -> list[PlayedRow]:
    """s59-t60's sample courses, read from the uploaded files, each saved run read from its
    frames. Empty where the files are not on this machine."""
    from scripts import probe_step_sample as sample  # it imports this module

    return [row for code, source, course in manifest_courses(sample.MANIFEST, "sample")
            for row in played_rows(code, source, course, frames_root)]


def side_rows(frames_root: Path = FRAMES_ROOT) -> list[PlayedRow]:
    """s59-t69's side boards, read as `sample_rows` reads the sample: the uploaded files,
    and each saved run from its frames (played twice, night 20261221-030840)."""
    return [row for code, source, course in manifest_courses(SIDES_MANIFEST, "sides")
            for row in played_rows(code, source, course, frames_root)]


def record_rows() -> list[PlayedRow]:
    """The record's finishes (`graph.MEASURED_FINISHES`): a pad and a goal rail, played by
    `scripts.finish_record`, read by the app's finish burst."""
    from scripts.finish_record import Cell, build_cell_course

    out = []
    for entry in MEASURED_FINISHES:
        cell = Cell(MEASURED_RUNS.index(entry.run), entry.run, entry.direction)
        course = build_cell_course(cell)
        if sha256_of(course) != entry.course_sha256:
            raise ValueError(f"{entry.share_code} no longer builds to its recorded sha256")
        result = "finished" if entry.finished else "missed"
        steps = "; ".join(sorted({str(shape_of(s)) for s in pad_steps(course)}))
        out.append(PlayedRow(entry.share_code, f"record/{cell.label}", steps,
                             pad_routes(course), check_course(course).status, result,
                             f"{result}: by the finish burst"))
    return out


def played_table(rows: Sequence[PlayedRow]) -> list[str]:
    """The rows; per play, how many the checker reads as played, with the others named;
    and the courses holding a pad step by whether the pad has another way out."""
    lines = ["code | from | play | pad step: lower piece, its side to the pad, pad height | "
             "the pad's other ways out | checker | the app | the checker reads it",
             *map(str, rows)]
    for play in sorted({row.play for row in rows}):
        mine = [row for row in rows if row.play == play]
        said = Counter(row.agrees for row in mine)
        lines.append(
            f"play {play}, {len(mine)} courses: {said[True]} as played, {said[False]} not, "
            f"{said[None]} with no reading"
            + "".join(f"; not as played: {row.code}" for row in mine if row.agrees is False))
    steps = Counter((row.ways_out, row.status.name)
                    for row in rows if row.steps and row.play == 1)
    lines.append(
        f"{sum(steps.values())} hold a pad step; by the pad's other ways out and the "
        "checker's reading: "
        + "; ".join(f"{ways}, {status}: {n}" for (ways, status), n in sorted(steps.items())))
    return lines


# --- the shapes the app has played (s59-t67) --------------------------------------------

def played_step_courses() -> Iterator[tuple[str, str, Course]]:
    """Every played course holding a pad step, as (code, where from, course): the step
    boards' tests, then s59-t60's sample and s59-t69's side boards from their uploaded files
    where they are on this machine. What the app did with each is `--played`'s table."""
    from scripts import probe_step_sample as sample  # it imports this module

    for b in BOARDS:
        for case in b.cases:
            course = case.make()
            if case.reads is not None and step_shapes(course):
                yield str(case.code), f"{b.name}/{case.name}", course
    yield from manifest_courses(sample.MANIFEST, "sample")
    yield from manifest_courses(SIDES_MANIFEST, "sides")


def played_envelope(shapes: Iterable[PlayedShape]) -> dict[str, dict[str, list[object]]]:
    """What the played steps span, in three groups: an open side below a pad with another
    way out, an open side below a pad with none, and a closed side. Per group, the lower
    pieces' kinds, their heights, the falls, how the pad's marble left, and each piece's own
    side to the pad with the falls it was played at (s59-t70: the side is part of a shape)."""
    out: dict[str, dict[str, set[object]]] = {}
    sides: dict[str, dict[str, set[int]]] = {}
    for shape in shapes:
        group = ("closed side" if not shape.opens
                 else "open side, the pad has no other way out" if shape.way_out == NO_WAY_OUT
                 else "open side, the pad has another way out")
        spans = out.setdefault(group, {"kinds": set(), "heights": set(), "falls": set(),
                                       "ways out": set()})
        spans["kinds"].add(shape.low.name)
        spans["heights"].add(shape.low_up)
        spans["falls"].add(shape.fall)
        spans["ways out"].add(shape.way_out)
        sides.setdefault(group, {}).setdefault(
            f"{shape.low.name} {shape.side}", set()).add(shape.fall)
    return {group: {**{name: sorted(values, key=str) for name, values in spans.items()},
                    "sides": [f"{side} at {'/'.join(map(str, sorted(falls)))}"
                              for side, falls in sorted(sides[group].items())]}
            for group, spans in sorted(out.items())}


def shapes_table(courses: Iterable[tuple[str, str, Course]]) -> list[str]:
    """One row per played pad step, then what the rows span (`played_envelope`)."""
    rows = [(code, source, shape) for code, source, course in courses
            for shape in step_shapes(course)]
    lines = ["code | from | lower piece, its side to the pad, its height, the fall, the pad's "
             "way out", *(f"{code} | {source} | {shape}" for code, source, shape in rows),
             f"{len(rows)} played pad steps; they span:"]
    for group, spans in played_envelope(shape for _, _, shape in rows).items():
        lines.append(f"  {group}: " + "; ".join(
            f"{name} {', '.join(map(str, values))}" for name, values in spans.items()))
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--shapes", action="store_true",
                        help="every played pad step's shape, and what the shapes span")
    parser.add_argument("--played", action="store_true",
                        help="the step boards, the step sample, the side boards and the "
                             "record's finishes, each against the checker")
    parser.add_argument("--stride", type=int, default=STRIDE)
    parser.add_argument("--boards", action="store_true", help="the boards only, no ranking")
    parser.add_argument("--upload", action="store_true", help="upload boards with no code yet")
    parser.add_argument("--judge", metavar="BOARD", choices=[b.name for b in BOARDS])
    parser.add_argument("--catch-rails", action="store_true",
                        help="which way the app-saved rails at a CATCH fall")
    args = parser.parse_args(argv)
    if args.shapes:
        print("\n".join(shapes_table(played_step_courses())))
        return 0
    if args.played:
        print("\n".join(played_table(
            board_rows() + sample_rows() + side_rows() + record_rows())))
        return 0
    if args.judge:
        print("\n".join(judge(args.judge)))
        return 0
    if args.catch_rails:
        print("\n".join(catch_rail_report(app_saved_courses())))
        return 0
    if not (args.boards or args.upload):
        search = search_tally(deliver_candidates(), args.stride)
        print(ranking_report(search, args.stride, corpus_tally(app_saved_courses())))
        print()
    print("\n".join(boards_report(args.upload)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
