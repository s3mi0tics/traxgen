# Path: traxgen/scripts/plan_unknowns.py
"""Rank what the track checker cannot judge yet, by what measuring it would unlock (s59-t16).

    uv run python -m scripts.plan_unknowns                  # the ranking, about 5 minutes
    uv run python -m scripts.plan_unknowns --stride 9973    # a thinner search sample
    uv run python -m scripts.plan_unknowns --boards         # build and check the boards only
    uv run python -m scripts.plan_unknowns --upload         # also upload boards with no code
    uv run python -m scripts.plan_unknowns --judge NAME     # read every run of a board's codes
    uv run python -m scripts.plan_unknowns --catch-rails    # which way saved rails at a CATCH fall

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
or why no single board can. A board never decides a rule: each test reads UNMEASURED on
exactly its one rule, VALID with that rule lifted, and validates against his set, until a
task builds the rule from its play; then it reads as the app played it (`Case.reads`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from unittest.mock import patch

from scripts.audit_checker_corpus import category, detail
from scripts.height_pieces import NE, NW, SE, E, Test, W, build, off, rot_for, starter_rot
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
from traxgen.graph import PlacedTile, course_plate_positions, placed_tiles
from traxgen.heights import NodeHeight, node_heights, tile_heights
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.route_search import basin_rotation
from traxgen.serializer import serialize_course
from traxgen.track_graph import SECOND_MARBLE, TrackStatus, TrackVerdict, check_course
from traxgen.types import RailKind
from traxgen.types import TileKind as K
from traxgen.validator import ValidationError, validate_strict

FRAMES_ROOT = Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"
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


@dataclass(frozen=True)
class SearchTally:
    candidates: int
    checked: int
    statuses: Counter
    labels: Counter
    forms: dict[str, Counter]
    steps: Counter = field(default_factory=Counter)  # Step -> sampled courses stopped there


def search_tally(courses: Iterable[Callable[[], Course]], stride: int = STRIDE) -> SearchTally:
    """Every `stride`-th course checked; `courses` yields builders, so the rest cost nothing."""
    n = checked = 0
    statuses: Counter = Counter()
    labels: Counter = Counter()
    forms: dict[str, Counter] = {}
    steps: Counter = Counter()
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
    return SearchTally(n, checked, statuses, labels, forms, steps)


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
    SIDE_BY_SIDE: Plan(("step-down", "step-closed", "step-open"),
                       "measured for a launch pad above the piece beside it (s59-t38): a "
                       "closed side is no connection, an open one is refused. What is left: "
                       "a pad below its neighbour, and any other piece above one"),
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
    return "\n".join(lines + step_report(search.steps))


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
    `side`, which takes no marble in, faces the pad. The pad's route leaves E down a 2-cell
    STRAIGHT rail falling `pad_up` into a GOAL_BASIN, as `straight_rail`; where `low` is
    the set's one GOAL_BASIN, into a CURVE turning SE to a GOAL_RAIL instead."""
    goal = ((K.CURVE, off(E, E), rot_for(0, W), 0),
            (K.GOAL_RAIL, off(E, E, SE), rot_for(track_graph.GOAL_RAIL_ENTRANCE, NW), 0)
            ) if low is K.GOAL_BASIN else ((K.GOAL_BASIN, off(E, E), basin_rotation(E), 0),)
    return build(Test(name, ((K.STARTER, (0, 0), starter_rot(E), pad_up),
                             (low, off(NW), rot_for(side, SE), low_up), *goal),
                      rails=(((0, 0), False, off(E, E), False, E),)))[1]


def open_curve(name: str, pad_up: int) -> Course:
    """A pad `pad_up` up, a CURVE at 0 beside it to the E entered by its side 2, which
    takes a marble in, and on NE to a GOAL_BASIN at 0."""
    return build(Test(name, ((K.STARTER, (0, 0), starter_rot(E), pad_up),
                             (K.CURVE, off(E), rot_for(2, W), 0),
                             (K.GOAL_BASIN, off(E, NE), basin_rotation(NE), 0))))[1]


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
            Case("curve_open", lambda: open_curve("unknowns-curve-open", 2),
                 "de5de5d5e71c5a22cf75bccb96126b43f98f51e50e3bab28fb063c320379323b", "UNFJB7TCKU",
                 "any", "pieces side by side at heights 2 and 0: unmeasured",
                 TrackStatus.INVALID),
            Case("curve_open_control", lambda: open_curve("unknowns-curve-open-control", 0),
                 "7e03e5bb511eddd9edea1f1035fdd874f23a58c2105faf7191300e4034bde754", "8SQ8YRC5V6",
                 FINISH),
        ),
        "curve_open_control (the pad and the CURVE at one height) finishes. curve_open is "
        "declared any: a pale play button says the app refuses a raised pad beside a lower "
        "open side on a CURVE too, as beside the basin (UZZS7P4JUP); a white button and a "
        "trail ending in the basin says a marble steps down 2 into a CURVE; a white button "
        "and a trail ending outside the basin says it loads and misses",
    ),
)


def board(name: str) -> Board:
    return next(b for b in BOARDS if b.name == name)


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


PALE = "inactive"  # the play button's reading when the app refuses the layout (#57)
REFUSED = "refused: a pale play button, the app refuses the layout"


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stride", type=int, default=STRIDE)
    parser.add_argument("--boards", action="store_true", help="the boards only, no ranking")
    parser.add_argument("--upload", action="store_true", help="upload boards with no code yet")
    parser.add_argument("--judge", metavar="BOARD", choices=[b.name for b in BOARDS])
    parser.add_argument("--catch-rails", action="store_true",
                        help="which way the app-saved rails at a CATCH fall")
    args = parser.parse_args(argv)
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
