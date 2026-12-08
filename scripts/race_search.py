"""Race search: boards of three long routes whose trail-timed finishes match (s58-t44).

    uv run python -m scripts.race_search            # the pinned boards: check, predict, write
    uv run python -m scripts.race_search --upload   # also upload boards with no code (at most 6)
    uv run python -m scripts.race_search --search   # search again; print boards to pin

vision.md's race mode: three tracks whose marbles finish at about the same
time. s58-t9's boards (`probe_race`) used routes that finished 0.6 to 2.1 s
after the tap, and frames come about 0.6 s apart, so an equal board's spread
could not be told from a 0.5 s one (s58-t29). These routes are longer: each is
predicted to finish at least MIN_FINISH_S after the tap.

**Times come from the trail fit only** (`piece_timing`, Timer.TRAIL, s58-t26):
the tap to the marble resting in its goal, refitted from the runs on disk each
time this runs. Never the stop square's fit, which mostly measures the wait
after the finish (s58-t18). Each route's time carries two errors. Its model
error is the fit's own uncertainty for that mix of pieces. It grows as a route
leaves the runs the fit has seen, and these routes leave them far: on
2026-12-08 the fit's runs held at most three middle pieces, one rail and four
rail cells, and finished at most 2.4 s after the tap. Its run error adds one
run's scatter about the fit. A board's spread (latest minus earliest) carries
the model error of that difference, in which whatever the two routes share
cancels, the base among it. A kind the fit has no trail time for (the funnel:
every funnel run hides its goal) or fewer than THIN_COURSES courses for is never
placed, and the command names them.

**The search.** From each usable launch pad on the standard square, a random
walk with backtracking places the measured middle pieces (`MIDDLE_TRACKS`) and
STRAIGHT rails (`RAIL_DROPS`, `CANNON_RAILS`), as `route_search` does, and keeps
routes whose predicted time lies in the window. Listing every route is not an
option: one pad has about 25,000 at three middle pieces and one rail, 110,000 at
two rails, and over 280,000 at four pieces and two rails. A route is kept only
if the checker calls it VALID and the validator passes it against Colby's set,
its one marble takes one way (no branch), and the trail can see its goal. No
levels: probe_race's merge takes plates, tiles and rails only, a level's 19
cells and pillars leave little room for two more long routes, and a level can
hide its own goal.

**Boards.** Three routes that come no closer than `probe_race.SPACING`, with
predicted spread under RACE_SPREAD_S. Preferred: middle kinds that differ, then
the smallest model error of the difference between two of its routes. No launch
pad starts routes on two race boards, or near-twins of one route fill them all.
The control is a staircase from CONTROL_MIN_S: each route at least
CONTROL_STEP_S after the one before. Boards are built and checked by
`probe_race` (each route VALID alone and in place, walking only its own tiles).

**Pinned.** The search draws at random and refits from a disk that grows, so
`--search` prints the boards as Python and they are pinned in BOARDS. A rerun
rebuilds the same bytes, keeps their codes, and re-predicts with today's fit.

Output: screenshots/race_search/<board>.course and race_search.json. Its rows
carry the fields `race_result` reads (name, kind, file, sha256, code, each
route's name and tiles), but `race_result` reads only `race/race.json`.

Path: traxgen/scripts/race_search.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
from collections import Counter
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from itertools import combinations, pairwise
from pathlib import Path

from scripts import probe_race as pr
from scripts.analyze_run_times import SCREENS
from scripts.piece_timing import (
    BASE,
    RAIL,
    RAIL_CELL,
    RAIL_CLIMB,
    RAIL_DROP,
    THIN_COURSES,
    Fit,
    Observation,
    Spectrum,
    Timer,
    collect,
    columns_for,
    fit,
    leave_one_course_out,
    rms,
    spectrum,
    walk_routes,
)
from traxgen.boards import STANDARD_SQUARE
from traxgen.graph import STARTER_INTRINSIC_PORTS, goal_rotation_for
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.ring_board import hex_distance, is_buildable, under_toolbar
from traxgen.route_search import (
    CANNON_RAILS,
    GOALS,
    MIDDLE_TRACKS,
    RAIL_DROPS,
    RAIL_LANDINGS,
    RAIL_SOURCES,
    Route,
    _is_valid,
    _plates,
    _steps,
    basin_rotation,
    course_of,
)
from traxgen.serializer import serialize_course
from traxgen.trail import TrailUnreadableError, layout_and_hidden
from traxgen.types import TileKind

MIN_FINISH_S = 3.0      # a race route predicted to finish at least this long after the tap
MAX_FINISH_S = 5.0      # the search window's top
RACE_SPREAD_S = 0.3     # a race board's predicted spread stays under this
CONTROL_MIN_S = 2.0     # the control's earliest route, still well after the first frames
CONTROL_STEP_S = 0.75   # the control: each route at least this much after the one before
CONTROL_BIN_S = 0.25    # the control is chosen from at most CONTROL_PER_BIN routes per bin of
CONTROL_PER_BIN = 25    # predicted time, smallest model error first
RACE_BOARDS = 3
MAX_UPLOADS = 6
MAX_MIDDLE = 7
MAX_RAILS = 2
WALKS_PER_PAD = 6       # fresh random walks from each pad
ROUTES_PER_WALK = 4     # routes a walk may keep before the next walk starts
NODES_PER_WALK = 400    # placements a walk may try
SEED = 44
OUT = "race_search"

T = TileKind
V = HexVector
Rail = tuple[int, HexVector, frozenset[HexVector]]  # drop, last cell under it, cells under it


# --- the trail fit ---------------------------------------------------------------

@dataclass(frozen=True)
class Model:
    """The trail fit, with what its predictions' errors need."""

    fit: Fit
    spectrum: Spectrum              # over the fitted columns, for x^T (X^T X)^-1 x
    columns: tuple[str, ...]        # the fitted columns, `spectrum`'s order
    sigma: float                    # one run's scatter about the fit: sqrt(rss / dof)
    held_out_rms: float             # leave one course out, by kind
    mean_rms: float                 # the same, guessing the other courses' mean
    courses: Mapping[str, int]      # term -> courses whose route holds it
    n_courses: int                  # courses (share codes) the runs come from

    @property
    def thin(self) -> frozenset[str]:
        return frozenset(k for k, n in self.courses.items() if n < THIN_COURSES)


def model_of(observations: Sequence[Observation]) -> Model:
    columns = columns_for(observations)
    f = fit(observations, columns)
    kept = tuple(k for k in columns if k in f.estimate)
    held = leave_one_course_out(observations, columns)
    assert f.rms is not None and f.dof > 0
    return Model(
        f,
        spectrum(observations, kept),
        kept,
        f.rms * math.sqrt(f.runs / f.dof),
        rms([e.actual - e.predicted for e in held if e.predicted is not None]),
        rms([e.actual - e.mean_of_others for e in held]),
        Counter(k for k, _ in {(k, o.code) for o in observations for k in o.terms}),
        len({o.code for o in observations}),
    )


def trail_model(screens: Path = SCREENS) -> Model:
    """The trail fit over the runs on disk, refitted now (about 40 s)."""
    return model_of(collect(screens, Timer.TRAIL).observations)


def whiten(m: Model, terms: Mapping[str, float]) -> tuple[float, ...]:
    """`terms` in the fit's error frame: the fitted columns turned onto the eigenvectors of
    X^T X and divided by the root of each eigenvalue. Its squared length is x^T (X^T X)^-1 x,
    how far `terms` lies from the runs; times `m.sigma` it is the model error, and the
    distance between two routes' is the model error of their difference."""
    s = m.spectrum
    x = [terms.get(k, 0.0) * sc for k, sc in zip(m.columns, s.scale, strict=True)]
    return tuple(math.fsum(s.vectors[j][i] * xj for j, xj in enumerate(x)) / math.sqrt(s.values[i])
                 for i in s.live)


def _leverage(m: Model, terms: Mapping[str, float]) -> float:
    return math.fsum(y * y for y in whiten(m, terms))


@dataclass(frozen=True)
class Prediction:
    seconds: float
    error: float        # one run: the model error and one run's scatter together
    model_error: float  # the fit's uncertainty for this mix of pieces


def predict(m: Model, terms: Mapping[str, float]) -> Prediction | str:
    """The trail fit's time for a route's terms, or why it has none."""
    unknown = sorted(k for k in terms if not m.courses.get(k))
    if unknown:
        return f"no trail time for {', '.join(unknown)}"
    thin = sorted(k for k in terms if k in m.thin)
    if thin:
        return f"too few courses for {', '.join(thin)}"
    seconds = m.fit.predict(terms)
    if seconds is None:
        return "a mix of pieces the fit cannot separate"
    q = _leverage(m, terms)
    return Prediction(seconds, m.sigma * math.sqrt(1 + q), m.sigma * math.sqrt(q))


def spread_error(m: Model, a: Mapping[str, float], b: Mapping[str, float]) -> float:
    """The model error of `a`'s time minus `b`'s. What both routes hold equally, the base
    among it, cancels."""
    return m.sigma * math.dist(whiten(m, a), whiten(m, b))


def no_trail_time(m: Model) -> list[str]:
    """Pieces in Colby's set the trail fit has no time of their own for, and why."""
    out = []
    for kind in PRO_VERTICAL_STARTER_SET.tiles:
        n = m.courses.get(kind.name, 0)
        combo = m.fit.aliases.get(kind.name, {})
        if kind in (T.STARTER, T.STACKER, T.STACKER_SMALL) or BASE in combo:
            continue  # the launch pad and the commonest goal are in the base
        if n == 0:
            out.append(f"{kind.name}: no trail-timed run")
        elif kind.name in m.fit.aliases:
            out.append(f"{kind.name}: always with {' + '.join(combo)} in the runs; its time is "
                       "inside theirs")
        elif n < THIN_COURSES:
            out.append(f"{kind.name}: {n} course(s), fewer than {THIN_COURSES}")
    return out


# --- routes ----------------------------------------------------------------------

def terms_of(route: Route) -> dict[str, float]:
    """`piece_timing.route_terms` for a route on the ground, from the route alone."""
    t: Counter[str] = Counter({BASE: 1})
    for kind, _, _ in route.tiles[1:]:
        t[kind.name] += 1
    for index, _, drop in route.rails:
        t[RAIL] += 1
        t[RAIL_CELL] += hex_distance(route.tiles[index][1], route.tiles[index + 1][1])
        t[RAIL_DROP] += max(drop, 0)
        t[RAIL_CLIMB] += max(-drop, 0)
    return {k: float(v) for k, v in t.items() if v}


@dataclass(frozen=True)
class Candidate:
    route: Route
    terms: Mapping[str, float]
    prediction: Prediction
    cells: frozenset[HexVector]  # its tiles and the cells under its rails
    halo: frozenset[HexVector]   # every cell nearer than pr.SPACING to one of them
    whitened: tuple[float, ...]  # `whiten(model, terms)`

    @property
    def kinds(self) -> tuple[str, ...]:
        return tuple(sorted(k.name for k, _, _ in self.route.middle))


def halo(cells: frozenset[HexVector]) -> frozenset[HexVector]:
    """Every cell fewer than `pr.SPACING` steps from one of `cells`."""
    out = set(cells)
    for _ in range(pr.SPACING - 1):
        out |= {c.neighbor(side) for c in out for side in range(6)}
    return frozenset(out)


def walks(
    pad: HexVector,
    rng: random.Random,
    time_of: Callable[[Route], float],
    *,
    inventory: Inventory = PRO_VERTICAL_STARTER_SET,
    plates: Sequence[HexVector] = _plates(STANDARD_SQUARE),
    low: float = MIN_FINISH_S,
    high: float = MAX_FINISH_S,
    max_middle: int = MAX_MIDDLE,
    max_rails: int = MAX_RAILS,
    nodes: int = NODES_PER_WALK,
    keep: int = ROUTES_PER_WALK,
) -> Iterator[Route]:
    """Routes from `pad` whose `time_of` lies in [low, high], unchecked, by one random walk
    with backtracking: `route_search`'s moves (its pieces, rotations, rails and landings),
    tried in random order. Stops after `nodes` placements or `keep` routes."""
    goals = [k for k in GOALS if inventory.has_tile(k)]
    middle = {k: t for k, t in MIDDLE_TRACKS.items() if inventory.has_tile(k)}
    spent = 0
    kept = 0

    def usable(cell: HexVector) -> bool:
        return is_buildable(plates, cell) and not under_toolbar(cell)

    def rails_from(cell: HexVector, travel: int, kind: TileKind, used: frozenset[HexVector]
                   ) -> list[Rail]:
        """Each rail out of `cell` heading `travel`: (drop, its last cell under, the cells
        under it). The piece it lands on goes one cell past the last under it."""
        out = []
        for length, drops in (CANNON_RAILS if kind is T.CANNON else RAIL_DROPS).items():
            under = [cell]
            for _ in range(length - 1):
                under.append(under[-1].neighbor(travel))
            if any(c in used or not usable(c) for c in under[1:]):
                continue
            out += [(drop, under[-1], frozenset(under[1:])) for drop in drops]
        return out

    def place(last: HexVector, travel: int, tiles: tuple, used: frozenset[HexVector],
              left: Counter[TileKind], rails: tuple, only: frozenset[TileKind] | None
              ) -> Iterator[Route]:
        nonlocal spent, kept
        spent += 1
        nxt = last.neighbor(travel)
        if spent > nodes or kept >= keep or nxt in used or not usable(nxt):
            return
        for goal in goals:
            if only is None or goal in only:
                turn = goal_rotation_for(travel) if goal is T.GOAL_RAIL else basin_rotation(travel)
                route = Route((*tiles, (goal, nxt, turn)), rails)
                if low <= time_of(route) <= high:
                    kept += 1
                    yield route
        if len(tiles) - 1 >= max_middle:
            return
        steps = [(kind, turn, leave) for kind, tracks in middle.items()
                 if left[kind] and (only is None or kind in only)
                 for turn, leave in _steps(tracks, travel)]
        rng.shuffle(steps)
        for kind, turn, leave in steps:
            here = (*tiles, (kind, nxt, turn))
            if time_of(Route(here, rails)) > high:
                continue
            rest = left.copy()
            rest[kind] -= 1
            yield from onward(nxt, leave, kind, here, used | {nxt}, rest, rails)

    def onward(cell: HexVector, travel: int, kind: TileKind, tiles: tuple,
               used: frozenset[HexVector], left: Counter[TileKind], rails: tuple
               ) -> Iterator[Route]:
        """On from the piece on `cell`: flat to its neighbour, or by a rail, in random order."""
        ways: list[Rail | None] = [None]
        if kind in RAIL_SOURCES and len(rails) < max_rails:
            ways += rails_from(cell, travel, kind, used)
        rng.shuffle(ways)
        for way in ways:
            if way is None:
                yield from place(cell, travel, tiles, used, left, rails, None)
            else:
                drop, last, under = way
                yield from place(last, travel, tiles, used | under, left,
                                 (*rails, (len(tiles) - 1, travel, drop)), RAIL_LANDINGS)

    budget = Counter({k: inventory.tile_count(k) for k in middle})
    ports = sorted(STARTER_INTRINSIC_PORTS)
    rng.shuffle(ports)
    for port in ports:
        yield from onward(pad, port, T.STARTER, ((T.STARTER, pad, 0),), frozenset({pad}),
                          budget, ())


def route_problem(route: Route) -> str | None:
    """Why a route cannot race, or None: not VALID, a branch or several marbles, a hidden goal."""
    if not _is_valid(route, PRO_VERTICAL_STARTER_SET, STANDARD_SQUARE):
        return "not VALID, or the validator refuses it"
    course = course_of(route, plate_offsets=STANDARD_SQUARE)
    walked = walk_routes(course)
    if isinstance(walked, str) or len(walked) != 1 or walked[0].branches:
        return "not one marble on one way"
    try:
        _, hidden = layout_and_hidden(course)
    except TrailUnreadableError as e:
        return f"trail: {e}"
    return "goal hidden from the trail" if hidden else None


def candidates(m: Model, seed: int = SEED, *, low: float = MIN_FINISH_S,
               high: float = MAX_FINISH_S, walks_per_pad: int = WALKS_PER_PAD,
               pads: Sequence[HexVector] | None = None, nodes: int = NODES_PER_WALK
               ) -> list[Candidate]:
    """Routes from every usable pad (or `pads`) that can race and whose trail-fit time lies in
    [low, high], each with its prediction. Deterministic for a seed and a fit."""
    rng = random.Random(seed)
    plates = _plates(STANDARD_SQUARE)
    if pads is None:
        pads = sorted({p + V(y=y, x=x) for p in plates for y in range(-6, 1) for x in range(6)},
                      key=lambda c: (c.y, c.x))
        pads = [p for p in pads if is_buildable(plates, p) and not under_toolbar(p)]

    def time_of(route: Route) -> float:
        terms = terms_of(route)
        return sum(b * terms.get(k, 0.0) for k, b in m.fit.estimate.items())

    seen: set[Route] = set()
    out = []
    for pad in pads:
        for _ in range(walks_per_pad):
            for route in walks(pad, rng, time_of, low=low, high=high, nodes=nodes):
                if route in seen:
                    continue
                seen.add(route)
                terms = terms_of(route)
                p = predict(m, terms)
                if isinstance(p, str) or not low <= p.seconds <= high:
                    continue
                if route_problem(route) is None:
                    cells = pr.occupied(route)
                    out.append(Candidate(route, terms, p, cells, halo(cells), whiten(m, terms)))
    return out


# --- boards ----------------------------------------------------------------------

def apart(a: Candidate, b: Candidate) -> bool:
    return not a.halo & b.cells


Trio = tuple[Candidate, Candidate, Candidate]


def race_score(trio: Trio) -> tuple:
    """Lower is better: middle kinds that differ first, then the largest model error of a
    difference between two of its routes (in the fit's error frame), then the spread."""
    times = [c.prediction.seconds for c in trio]
    worst = max(math.dist(a.whitened, b.whitened) for a, b in combinations(trio, 2))
    return (-len({c.kinds for c in trio}), round(worst, 2), max(times) - min(times))


def control_score(trio: Trio) -> tuple:
    """Lower is better: the largest model error of a route on it."""
    return (round(max(c.prediction.model_error for c in trio), 2),)


def by_time(pool: Sequence[Candidate], per_bin: int = CONTROL_PER_BIN,
            width: float = CONTROL_BIN_S) -> list[Candidate]:
    """At most `per_bin` routes per `width` seconds of predicted time, smallest model error
    first: few enough to try every trio, spread over every time the pool reaches."""
    bins: dict[int, list[Candidate]] = {}
    for c in sorted(pool, key=lambda c: c.prediction.model_error):
        b = bins.setdefault(int(c.prediction.seconds // width), [])
        if len(b) < per_bin:
            b.append(c)
    return [c for b in bins.values() for c in b]


def best_trio(pool: Sequence[Candidate], score: Callable[[Trio], tuple], *,
              within: float | None = None, step: float | None = None) -> Trio | None:
    """The trio of mutually apart candidates that scores lowest. With `within`, its predicted
    times all lie closer than that; with `step`, each is at least that after the one before."""
    order = sorted(pool, key=lambda c: c.prediction.seconds)
    best: tuple[tuple, Trio] | None = None

    def gap(a: Candidate, b: Candidate) -> float:
        return b.prediction.seconds - a.prediction.seconds

    for i, a in enumerate(order):
        later = [b for b in order[i + 1:] if (within is None or gap(a, b) < within)
                 and (step is None or gap(a, b) >= step) and apart(a, b)]
        for j, b in enumerate(later):
            for c in later[j + 1:]:
                if (step is None or gap(b, c) >= step) and apart(b, c):
                    s = score((a, b, c))
                    if best is None or s < best[0]:
                        best = (s, (a, b, c))
    return best[1] if best else None


def pick_boards(race_pool: Sequence[Candidate], control_pool: Sequence[Candidate],
                races: int = RACE_BOARDS) -> list[tuple[pr.BoardKind, Trio]]:
    """Up to `races` race boards, then one control. No launch pad starts a route on two race
    boards, so the boards differ: near-twins of one route otherwise fill every board."""
    boards: list[tuple[pr.BoardKind, Trio]] = []
    taken: set[HexVector] = set()
    for _ in range(races):
        left = [c for c in race_pool if c.route.tiles[0][1] not in taken]
        trio = best_trio(left, race_score, within=RACE_SPREAD_S)
        if trio is None:
            break
        boards.append((pr.BoardKind.RACE, trio))
        taken |= {c.route.tiles[0][1] for c in trio}
    raced = {c.route for _, trio in boards for c in trio}
    left = by_time([c for c in (*control_pool, *race_pool) if c.route not in raced])
    trio = best_trio(left, control_score, step=CONTROL_STEP_S)
    if trio is not None:
        boards.append((pr.BoardKind.CONTROL, trio))
    return boards


def timing_problems(kind: pr.BoardKind, times: Sequence[float | None]) -> list[str]:
    """Why a board's predicted times do not make it the board it is meant to be."""
    if None in times:
        return ["a route has no trail time"]
    t = sorted(x for x in times if x is not None)
    if kind is pr.BoardKind.RACE:
        out = [f"a route predicted under {MIN_FINISH_S} s"] if t[0] < MIN_FINISH_S else []
        return out + ([f"spread {t[-1] - t[0]:.2f} >= {RACE_SPREAD_S}"]
                      if t[-1] - t[0] >= RACE_SPREAD_S else [])
    out = [f"earliest under {CONTROL_MIN_S} s"] if t[0] < CONTROL_MIN_S else []
    return out + ([f"steps under {CONTROL_STEP_S} s"]
                  if min(b - a for a, b in pairwise(t)) < CONTROL_STEP_S else [])


def pinnable(boards: Sequence[tuple[pr.BoardKind, Trio]]) -> str:
    """The boards as BOARDS' Python, to paste in place of the pinned ones."""
    lines = ["BOARDS: tuple[pr.RaceBoard, ...] = ("]
    for n, (kind, trio) in enumerate(boards, 1):
        name = "long_control" if kind is pr.BoardKind.CONTROL else f"long_{n}"
        lines.append(f'    _board("{name}", pr.BoardKind.{kind.name},')
        for c in trio:
            tiles = [f"(T.{k.name}, ({p.y}, {p.x}), {r})" for k, p, r in c.route.tiles]
            rows = [", ".join(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]
            lines.append(f"           ([{rows[0]},")
            lines += [f"             {r}," for r in rows[1:]]
            lines[-1] = lines[-1].removesuffix(",") + "],"
            lines.append(f"            {c.route.rails!r}),")
        lines.append("    ),")
    lines.append(")")
    return "\n".join(lines)


# --- the pinned boards -----------------------------------------------------------

Pinned = tuple[Sequence[tuple[TileKind, tuple[int, int], int]], tuple[tuple[int, int, int], ...]]


def _board(name: str, kind: pr.BoardKind, *routes: Pinned) -> pr.RaceBoard:
    """A board named `long_<n>`, its routes `<n>a`, `<n>b`, `<n>c` (`c...` for the control)."""
    short = "c" if kind is pr.BoardKind.CONTROL else name.rsplit("_", 1)[-1]
    return pr.RaceBoard(name, kind, tuple(
        pr.RaceRoute(f"{short}{'abc'[i]}", pr._route(tiles, rails))
        for i, (tiles, rails) in enumerate(routes)
    ))


# Found by `--search` (seed 44) on 2026-12-08 against the trail fit over the 49 runs on disk
# then. Race boards: three routes of seven middle pieces and two rails, every goal a basin,
# predicted 3.0 to 3.3 s. The control: 2.1, 2.9 and 3.8 s.
BOARDS: tuple[pr.RaceBoard, ...] = (
    _board("long_1", pr.BoardKind.RACE,
           ([(T.STARTER, (-6, 4), 0), (T.CURVE, (-2, 0), 4), (T.CURVE, (-4, 0), 1),
             (T.THREEWAY, (-3, -1), 4), (T.CURVE, (-3, -2), 2), (T.CURVE, (-2, -2), 2),
             (T.CURVE, (-1, -3), 3), (T.SWITCH_RIGHT, (-1, -2), 1), (T.GOAL_BASIN, (-2, -1), 0)],
            ((0, 4, 0), (1, 2, 2))),
           ([(T.STARTER, (2, 4), 0), (T.SWITCH_RIGHT, (-2, 4), 1), (T.CURVE, (-2, 3), 4),
             (T.CROSS, (-1, 2), 0), (T.THREEWAY, (0, 1), 0), (T.CURVE, (1, 1), 4),
             (T.CURVE, (-1, 3), 1), (T.CURVE, (0, 3), 2), (T.GOAL_BASIN, (1, 2), 1)],
            ((0, 2, 0), (5, 1, 2))),
           ([(T.STARTER, (2, -2), 0), (T.SWITCH_RIGHT, (6, -6), 3), (T.CURVE, (7, -6), 4),
             (T.CURVE, (5, -4), 4), (T.THREEWAY, (5, -3), 1), (T.SWITCH_LEFT, (5, -2), 1),
             (T.CURVE, (6, -2), 4), (T.CURVE, (5, -1), 4), (T.GOAL_BASIN, (5, 0), 1)],
            ((0, 4, 0), (2, 1, 2))),
    ),
    _board("long_2", pr.BoardKind.RACE,
           ([(T.STARTER, (-1, -3), 0), (T.CROSS, (-1, -2), 1), (T.THREEWAY, (-1, -1), 0),
             (T.SWITCH_LEFT, (0, -1), 0), (T.SWITCH_LEFT, (1, -2), 1), (T.CURVE, (1, -3), 4),
             (T.CURVE, (3, -5), 5), (T.CURVE, (4, -5), 4), (T.GOAL_BASIN, (2, -3), 0)],
            ((5, 4, 0), (7, 1, 0))),
           ([(T.STARTER, (6, -2), 0), (T.CURVE, (4, -2), 2), (T.CURVE, (4, 0), 1),
             (T.THREEWAY, (3, 1), 1), (T.CROSS, (3, 2), 1), (T.CURVE, (3, 3), 0),
             (T.SWITCH_LEFT, (4, 2), 1), (T.SWITCH_RIGHT, (4, 1), 2), (T.GOAL_BASIN, (5, 0), 1)],
            ((0, 2, 0), (1, 0, 0))),
           ([(T.STARTER, (-3, 3), 0), (T.CURVE, (-2, 2), 3), (T.SWITCH_LEFT, (-2, 5), 1),
             (T.THREEWAY, (-1, 5), 0), (T.CURVE, (0, 5), 5), (T.CURVE, (0, 3), 3),
             (T.CURVE, (-1, 4), 0), (T.CROSS, (-1, 3), 1), (T.GOAL_BASIN, (-1, 2), 0)],
            ((1, 0, 0), (4, 3, 0))),
    ),
    _board("long_3", pr.BoardKind.RACE,
           ([(T.STARTER, (1, -3), 0), (T.CURVE, (-2, -3), 5), (T.SWITCH_LEFT, (-3, -2), 2),
             (T.THREEWAY, (-3, -1), 1), (T.CANNON, (-3, 0), 1), (T.CURVE, (-3, 2), 1),
             (T.CROSS, (-4, 3), 0), (T.SWITCH_RIGHT, (-5, 4), 0), (T.GOAL_BASIN, (-6, 4), 1)],
            ((0, 2, 0), (4, 0, 0))),
           ([(T.STARTER, (-1, 5), 0), (T.CURVE, (3, 1), 4), (T.CANNON, (2, 1), 3),
             (T.THREEWAY, (1, 1), 2), (T.SWITCH_LEFT, (0, 2), 2), (T.CURVE, (0, 3), 1),
             (T.CURVE, (-2, 5), 0), (T.SWITCH_RIGHT, (-2, 4), 2), (T.GOAL_BASIN, (-1, 3), 1)],
            ((0, 4, 0), (5, 1, 0))),
           ([(T.STARTER, (6, -3), 0), (T.CURVE, (6, -2), 5), (T.CURVE, (4, -2), 3),
             (T.CURVE, (4, -5), 2), (T.CROSS, (5, -5), 0), (T.SWITCH_LEFT, (6, -5), 0),
             (T.THREEWAY, (7, -6), 0), (T.CURVE, (8, -6), 4), (T.GOAL_BASIN, (7, -5), 0)],
            ((1, 2, 0), (2, 3, 0))),
    ),
    _board("long_control", pr.BoardKind.CONTROL,
           ([(T.STARTER, (4, -3), 0), (T.CURVE, (4, 1), 0), (T.THREEWAY, (5, 0), 4),
             (T.CURVE, (5, -1), 4), (T.GOAL_RAIL, (6, -2), 5)],
            ((0, 0, 0),)),
           ([(T.STARTER, (-4, 2), 0), (T.CURVE, (-5, 2), 2), (T.SWITCH_RIGHT, (-5, 4), 1),
             (T.CURVE, (-6, 5), 1), (T.CURVE, (-2, 5), 2), (T.CURVE, (-1, 4), 4),
             (T.GOAL_BASIN, (-2, 4), 1)],
            ((1, 0, 2), (3, 5, 0))),
           ([(T.STARTER, (7, -5), 0), (T.CURVE, (8, -6), 4), (T.SWITCH_LEFT, (4, -6), 3),
             (T.CURVE, (3, -5), 2), (T.CURVE, (2, -5), 5), (T.GOAL_BASIN, (-2, -1), 0)],
            ((1, 2, 0), (4, 1, 0))),
    ),
)


# --- output ----------------------------------------------------------------------

def _r(x: float | None) -> float | None:
    return None if x is None else round(x, 2)


def row(check: pr.BoardCheck, m: Model, data: bytes) -> dict[str, object]:
    board = check.board
    routes, predictions = [], []
    for rr, rc in zip(board.routes, check.routes, strict=True):
        p = predict(m, rc.terms)
        predictions.append(p)
        routes.append({
            "name": rr.name,
            "kinds": [k.name for k, _, _ in rr.route.middle],
            "tiles": [[k.name, [c.y, c.x], r] for k, c, r in rr.route.tiles],
            "rails": [{"from": i, "direction": d, "drop": h} for i, d, h in rr.route.rails],
            "pad": [rr.route.tiles[0][1].y, rr.route.tiles[0][1].x],
            "goal": [rr.route.tiles[-1][1].y, rr.route.tiles[-1][1].x],
            "checker_alone": rc.alone.status.value,
            "checker_in_place": rc.in_place.status.value,
            "walks_only_its_own_tiles": rc.walks_own_tiles,
            "pieces": rc.pieces,
            "rail_cells": rc.rail_cells,
            "terms": dict(rc.terms),
            "predicted_s": _r(p.seconds) if isinstance(p, Prediction) else None,
            "error_s": _r(p.error) if isinstance(p, Prediction) else None,
            "model_error_s": _r(p.model_error) if isinstance(p, Prediction) else None,
            "no_prediction": p if isinstance(p, str) else None,
        })
    timed = [(p.seconds, rc.terms) for p, rc in zip(predictions, check.routes, strict=True)
             if isinstance(p, Prediction)]
    spread = s_err = None
    if len(timed) == len(predictions):
        (_, early), (_, late) = min(timed, key=lambda t: t[0]), max(timed, key=lambda t: t[0])
        spread = max(t for t, _ in timed) - min(t for t, _ in timed)
        s_err = spread_error(m, late, early)
    return {
        "name": board.name,
        "kind": board.kind.value,
        "file": f"{board.name}.course",
        "title": board.title,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "checker_board": {"status": check.whole.status.value, "reason": check.whole.reason},
        "spacing": check.spacing,
        "trail_pads": list(check.pads),
        "trail_goals": [list(g) for g in check.goals],
        "validator_inventory_errors": list(check.inventory_errors),
        "validator_other_errors": list(check.other_errors),
        "predicted_spread_s": _r(spread),
        "spread_model_error_s": _r(s_err),
        "routes": routes,
    }


def model_doc(m: Model) -> dict[str, object]:
    return {
        "source": "scripts/piece_timing.py's trail fit (Timer.TRAIL), refitted when this ran",
        "runs": m.fit.runs,
        "courses": m.n_courses,
        "estimate_s": {k: round(v, 3) for k, v in m.fit.estimate.items()},
        "stderr_s": {k: round(v, 3) for k, v in m.fit.stderr.items()},
        "folded": {k: dict(v) for k, v in m.fit.aliases.items()},
        "courses_per_term": dict(m.courses),
        "run_scatter_s": _r(m.sigma),
        "held_out_rms_s": _r(m.held_out_rms),
        "guessing_the_mean_rms_s": _r(m.mean_rms),
        "no_trail_time": no_trail_time(m),
    }


def commands(rows: Sequence[Mapping[str, object]], manifest: Path) -> list[str]:
    codes = " ".join(str(r["code"]) for r in rows if "code" in r)
    if not codes:
        return ["no codes yet: rerun with --upload"]
    return [
        f"play: uv run python -m scripts.probe_finish_frames --link --runs 3 {codes}",
        "read: race_result reads only screenshots/race/race.json. It needs a --manifest option "
        f"to read these boards; this manifest's rows carry the fields it reads. Then: "
        f"uv run python -m scripts.race_result --manifest {manifest} {codes}",
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--upload", action="store_true", help=f"upload boards with no code "
                        f"(at most {MAX_UPLOADS})")
    parser.add_argument("--search", action="store_true", help="search again; print boards to pin")
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--screens", type=Path, default=SCREENS)
    args = parser.parse_args(argv)

    m = trail_model(args.screens)
    print(f"trail fit over {m.fit.runs} runs: one run's scatter {m.sigma:.2f} s; held out one "
          f"course at a time {m.held_out_rms:.2f} s (guessing the mean {m.mean_rms:.2f} s)")
    for line in no_trail_time(m):
        print(f"  no trail time: {line}")
    print("  not searched: levels, so no SPIRAL, DROP, CATCH or THREE_ENTRANCE_FUNNEL")
    if args.search:
        pool = candidates(m, args.seed)
        print(f"{len(pool)} routes can race, predicted {MIN_FINISH_S}-{MAX_FINISH_S} s")
        slow = candidates(m, args.seed + 1, low=CONTROL_MIN_S, walks_per_pad=2)
        print(f"{len(slow)} more for the control, predicted {CONTROL_MIN_S}-{MAX_FINISH_S} s")
        boards = pick_boards(pool, slow)
        for kind, trio in boards:
            print(f"{kind.value}: " + "; ".join(
                f"{' '.join(c.kinds)} rails {len(c.route.rails)} -> {c.prediction.seconds:.2f} "
                f"+- {c.prediction.model_error:.2f}" for c in trio))
        print(pinnable(boards))
        return 0 if len(boards) == RACE_BOARDS + 1 else 1

    out_dir = args.screens / OUT
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = out_dir / "race_search.json"
    known = pr.known_codes(manifest)
    rows, failed, uploads = [], [], 0
    for board in BOARDS:
        check = pr.check_board(board)
        data = serialize_course(check.course)
        r = row(check, m, data)
        print(f"\n{board.name} ({board.kind.value}): {len(data)} B, sha256 {r['sha256'][:12]}, "
              f"spacing {check.spacing}, whole board {check.whole.status.value}")
        for route in r["routes"]:  # type: ignore[union-attr]
            timed = (f"predicted {route['predicted_s']} +- {route['error_s']} s (model "
                     f"{route['model_error_s']})" if route["predicted_s"] is not None
                     else str(route["no_prediction"]))
            print(f"  {route['name']:<3} {' '.join(route['kinds']):<62} rail cells "
                  f"{route['rail_cells']}  checker alone {route['checker_alone']}, in place "
                  f"{route['checker_in_place']}  {timed}")
        print(f"  predicted spread {r['predicted_spread_s']} +- {r['spread_model_error_s']} s "
              "(the model error of latest minus earliest)")
        problems = ([] if check.ok else ["checks"]) + timing_problems(
            board.kind, [x["predicted_s"] for x in r["routes"]])  # type: ignore[union-attr]
        if problems:
            failed.append(f"{board.name}: {', '.join(problems)}")
            continue
        (out_dir / str(r["file"])).write_bytes(data)
        if r["sha256"] in known:
            r["code"] = known[str(r["sha256"])]
        elif args.upload and uploads < MAX_UPLOADS:
            from traxgen.uploader import upload_course_with_retry

            r["code"], _attempts = upload_course_with_retry(data)
            uploads += 1
        if "code" in r:
            print(f"  code: {r['code']}")
        rows.append(r)
    manifest.write_text(json.dumps({"task": "s58-t44", "model": model_doc(m), "rows": rows},
                                   indent=2) + "\n")
    print(f"\nmanifest: {manifest}")
    for line in commands(rows, manifest):
        print(line)
    for line in failed:
        print(f"FAILED {line}")
    return 1 if failed or not BOARDS else 0


if __name__ == "__main__":
    raise SystemExit(main())
