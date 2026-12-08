"""How long does a marble spend in each piece? A fit over saved runs (s57-t13, s58-t26).

    uv run python -m scripts.piece_timing            # both fits, side by side
    uv run python -m scripts.piece_timing --runs     # plus each run, actual and predicted
    uv run python -m scripts.piece_timing --plan     # which courses to replay next (s58-t8)

Groundwork for race mode (vision.md): three tracks that take about equal time
need a time per piece. Offline, over runs already on disk; no renders.

**Two clocks, side by side (s58-t26).** Both count from the play tap. The stop
square's fit ends a run where the play button's stop square turns back into the
triangle. That comes 3.7 to 5.6 s after the marble rests in its goal (s58-t18),
so most of a stop-square duration is the wait after the finish. The trail's fit
ends a run where the marble's trail stopped moving inside its goal, read by
`race_result`'s reader on the run's one route (a one-route race). It is known
to half the frame gap (about 0.3 s), and a route that finishes before the first
frame (about 0.6 s after the tap, as cannon shots and two-piece routes do) reads
as 0.3 +- 0.3 s. A goal drawn under a level is out of sight: its trail stops
above the goal, so such runs are left out and counted. Each fit's held-out
error is leave one course out, so a replayed course's other plays never help
predict it.

**The replay plan (`--plan`, s58-t8).** Picks courses already known to finish
(a saved run finished, by the same rule as the fit, and none missed) so that,
replayed `--plays` times each, they separate the piece kinds the fit cannot yet
tell apart. It serves the trail's fit (s58-t26): it starts from the trail-timed
runs, and picks only courses whose goal the trail can see, so every replay can
be timed. Each pick is the course whose time the runs so far predict least
well (the sequential D-optimal rule), so the picks spread the kinds apart and
away from the total piece count. It prints the picks and why, how well the
design separates the terms (rank, smallest singular value and condition number,
columns scaled to unit length), each term's expected +- before and after, and
the replay command. A replay's frames sit under `finish_frames/`, with no
deliver.json beside them, so the fit judges a replayed run by its burst.

**The fit, in one sentence.** Each run's duration is treated as a fixed start-up
time plus a time for every piece the marble passes through, plus a time per rail
and per rail cell, and the script picks the piece times that make those sums
come closest to the measured durations (least squares).

**Durations.** Only runs whose frames.json carries s55-t59's clock (`tap_time`,
`frame_times`) are used. The stop square's fit times a run from the play tap to the
middle of the bracket where the stop square turns back into the triangle (s55-t65), so it is
known to about half the frame spacing (~0.25 s). Older runs, timed by file
mtimes, have a start uncertain by ~1.3 s and are left out (s55-t45). The base
term holds everything every run shares: the tap's latency, the launch pad, the
goal, and the start of the finish celebration, which the stop square outlasts.

**Routes.** Each run's course is rebuilt from its manifest (sha256-checked, as
`analyze_run_times` does) and walked by `track_graph.check_course`, once per
launch-pad exit, recording the pieces the marble enters in order. A run counts
only if its course is VALID and releases exactly one marble. A run with several
marbles ends when the slowest one ends, so its duration is not the sum of one
route; such runs are counted and left out, not fitted as max-over-routes. A run
counts only if the marble finished: the deliver verdict (by trail, D117) where
one exists, else the burst.

**Terms that cannot be told apart.** When a term is always a fixed combination
of others in the data (every CATCH sits under a DROP or SPIRAL; every route ends
in one goal, like the base), the fit cannot split them. It says so, names the
combination, and folds that term's time into the others. Pieces that always come
paired go last in the column order so they are the ones reported folded.

**Uncertainty.** Each estimate's +- is one standard error from the residual
scatter. Held out: each run is predicted from a fit to the other courses' runs,
and the error is compared with the simplest guess, those runs' mean duration. A
run whose pieces the other courses cannot cover is not predictable and is counted.
A coarse fit beside it -- base + time per piece of any kind + time per rail cell --
says whether knowing the kinds predicts better than knowing only how many.

Path: traxgen/scripts/piece_timing.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from itertools import pairwise
from pathlib import Path

from scripts.analyze_run_times import SCREENS, STALL_FACTOR, Run, Timing, is_code, runs
from scripts.analyze_run_times import course_index as _listed_course_index
from scripts.race_result import Outcome, lanes_for, read_run
from traxgen.domain import Course
from traxgen.graph import PlacedTile, placed_tiles
from traxgen.heights import tile_heights
from traxgen.hex import HexVector
from traxgen.parser import parse_course
from traxgen.track_graph import (
    PIECE_RULES,
    Board,
    PieceRule,
    Through,
    TrackStatus,
    check_course,
)
from traxgen.trail import TrailUnreadableError, layout_and_hidden
from traxgen.types import TileKind

BASE = "base"
RAIL = "rail"
RAIL_CELL = "rail cell"
RAIL_DROP = "rail drop (stacker)"
RAIL_CLIMB = "rail climb (stacker)"
PIECE = "piece"  # the coarse fit's one term for any piece

# Pieces that always come with another. A CATCH sits under every drop piece, so it
# goes after the kinds and is reported folded into them. A goal ends every route, so
# goals go last, rarest first: the commonest goal is then the one folded into the
# base, and any other goal's estimate is its difference from that one.
PAIRED = (TileKind.CATCH,)
GOALS = (TileKind.GOAL_RAIL, TileKind.GOAL_BASIN, TileKind.FINISH_TRIGGER,
         TileKind.FINISH_ARENA)

# A term seen in fewer courses than this is flagged thin in the table.
THIN_COURSES = 3

# Relative size of the leftover below which a column counts as a combination of
# earlier ones. The design matrix holds small integers, so exact ties are exact.
ALIAS_TOL = 1e-9


# --- the fit ---------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class Observation:
    """One run: its duration and how much of each term its route holds."""

    label: str
    code: str
    duration: float
    terms: Mapping[str, float]


@dataclass(frozen=True, slots=True)
class Fit:
    """A least-squares fit of duration on terms.

    `estimate` and `stderr` cover the fitted terms; `aliases` maps each term the
    data cannot separate to the combination of fitted terms it equals.
    `stderr` is empty when there are no spare runs to measure scatter with.
    """

    columns: tuple[str, ...]
    estimate: Mapping[str, float]
    stderr: Mapping[str, float]
    aliases: Mapping[str, Mapping[str, float]]
    runs: int
    rms: float | None  # residual root-mean-square over the fitted runs
    dof: int

    def predict(self, terms: Mapping[str, float]) -> float | None:
        """The fitted duration for `terms`, or None if it needs a term the fit could not
        separate in a combination the fitted runs never showed."""
        for name, combo in self.aliases.items():
            want = sum(c * terms.get(k, 0.0) for k, c in combo.items())
            if abs(terms.get(name, 0.0) - want) > 1e-6:
                return None
        return sum(b * terms.get(k, 0.0) for k, b in self.estimate.items())


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return math.fsum(x * y for x, y in zip(a, b, strict=True))


def _back(r: Sequence[Sequence[float]], b: Sequence[float]) -> list[float]:
    """Solve the upper-triangular system r x = b."""
    k = len(b)
    x = [0.0] * k
    for i in range(k - 1, -1, -1):
        x[i] = (b[i] - math.fsum(r[i][j] * x[j] for j in range(i + 1, k))) / r[i][i]
    return x


def fit(observations: Sequence[Observation], columns: Sequence[str]) -> Fit:
    """Least squares by Gram-Schmidt, column by column in the order given.

    A column that is (to ALIAS_TOL) a combination of the columns kept before it is
    not fitted; its combination is recorded instead. Pure stdlib.
    """
    n = len(observations)
    y = [o.duration for o in observations]
    q: list[list[float]] = []       # orthonormal columns kept so far
    r_cols: list[list[float]] = []  # each kept column's coefficients on q
    kept: list[str] = []
    aliases: dict[str, dict[str, float]] = {}
    for name in columns:
        a = [o.terms.get(name, 0.0) for o in observations]
        v = list(a)
        coef = [0.0] * len(q)
        for _ in range(2):  # twice, for numerical safety
            for i, qi in enumerate(q):
                c = _dot(qi, v)
                coef[i] += c
                v = [vj - c * qij for vj, qij in zip(v, qi, strict=True)]
        norm = math.sqrt(_dot(v, v))
        if norm <= ALIAS_TOL * max(1.0, math.sqrt(_dot(a, a))):
            r = _upper(r_cols)
            combo = _back(r, coef) if q else []
            aliases[name] = {k: c for k, c in zip(kept, combo, strict=True) if abs(c) > 1e-9}
            continue
        q.append([vj / norm for vj in v])
        r_cols.append([*coef, norm])
        kept.append(name)
    r = _upper(r_cols)
    beta = _back(r, [_dot(qi, y) for qi in q]) if q else []
    estimate = dict(zip(kept, beta, strict=True))
    resid = [o.duration - sum(estimate[k] * o.terms.get(k, 0.0) for k in kept)
             for o in observations]
    rss = math.fsum(e * e for e in resid)
    dof = n - len(kept)
    stderr: dict[str, float] = {}
    if dof > 0 and q:
        sigma2 = rss / dof
        # cov = sigma2 (R^T R)^-1 = sigma2 Rinv Rinv^T; Rinv's row m weighs the m-th estimate.
        k = len(kept)
        rinv_cols = [_back(r, [1.0 if i == j else 0.0 for i in range(k)]) for j in range(k)]
        for m, name in enumerate(kept):
            stderr[name] = math.sqrt(sigma2 * math.fsum(col[m] ** 2 for col in rinv_cols))
    rms = math.sqrt(rss / n) if n else None
    return Fit(tuple(columns), estimate, stderr, aliases, n, rms, dof)


def _upper(r_cols: Sequence[Sequence[float]]) -> list[list[float]]:
    """Square upper-triangular matrix from per-column coefficient lists."""
    k = len(r_cols)
    return [[r_cols[j][i] if i < len(r_cols[j]) else 0.0 for j in range(k)] for i in range(k)]


@dataclass(frozen=True, slots=True)
class HeldOut:
    """A run predicted from a fit to the other courses' runs; None where it cannot be."""

    label: str
    actual: float
    predicted: float | None
    mean_of_others: float


def leave_one_course_out(observations: Sequence[Observation],
                         columns: Sequence[str]) -> list[HeldOut]:
    """Refit without each course's runs in turn and predict them.

    Holding out a course, not a run, keeps a replayed course's other plays out of
    the fit that predicts it, so the error is never measured on training runs.
    """
    fits: dict[str, tuple[Fit, float]] = {}
    out = []
    for o in observations:
        if o.code not in fits:
            rest = [p for p in observations if p.code != o.code]
            mean = statistics.fmean(p.duration for p in rest) if rest else math.nan
            fits[o.code] = (fit(rest, columns), mean)
        f, mean = fits[o.code]
        out.append(HeldOut(o.label, o.duration, f.predict(o.terms), mean))
    return out


def rms(errors: Sequence[float]) -> float:
    return math.sqrt(math.fsum(e * e for e in errors) / len(errors)) if errors else math.nan


def columns_for(observations: Sequence[Observation]) -> list[str]:
    """Base, piece kinds by name, CATCH, rails, then goals rarest first (see GOALS)."""
    names = {k for o in observations for k in o.terms}
    paired = [k.name for k in PAIRED if k.name in names]
    runs_with = Counter(k for o in observations for k in o.terms)
    goals = sorted((k.name for k in GOALS if k.name in names), key=lambda g: (runs_with[g], g))
    rail = [RAIL, RAIL_CELL, RAIL_DROP, RAIL_CLIMB]
    kinds = sorted(n for n in names if n not in {*paired, *goals, *rail, BASE})
    return [BASE, *kinds, *paired, *rail, *goals]


# --- routes ----------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class Walked:
    """One marble's route: the pieces it enters, in order, starting with the launch pad."""

    tiles: tuple[PlacedTile, ...]
    branches: bool = False  # a piece offered more than one way on


def _recording(rules: Mapping[TileKind, PieceRule],
               log: list[tuple[PlacedTile, int, Through]]) -> dict[TileKind, PieceRule]:
    def wrap(rule: PieceRule) -> PieceRule:
        def recorded(tile: PlacedTile, entered: int | None, board: Board) -> Through:
            through = rule(tile, entered, board)
            if entered is not None:
                log.append((tile, entered, through))
            return through
        return recorded
    return {k: wrap(r) for k, r in rules.items()}


def _one_exit(exit_side: int) -> PieceRule:
    def rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
        base = PIECE_RULES[TileKind.STARTER](tile, entered, board)
        if entered is not None:
            return base
        return Through(exits=frozenset({exit_side}), only_where_joined=True)
    return rule


def walk_routes(course: Course) -> list[Walked] | str:
    """Each marble's route, or why the course's routes are not known.

    The checker probes a neighbour before it enters it, so a rule can be called
    twice for one doorway; a route enters each doorway once (a second entry is a
    loop, which the checker refuses), so repeats are dropped.
    """
    verdict = check_course(course)
    if verdict.status is not TrackStatus.VALID:
        return f"checker: {verdict.status.value} ({verdict.reason})"
    starter = next(t for t in placed_tiles(course) if t.kind is TileKind.STARTER)
    launch = PIECE_RULES[TileKind.STARTER](starter, None, Board(frozenset()))
    routes: list[Walked] = []
    for side in sorted(launch.exits):
        log: list[tuple[PlacedTile, int, Through]] = []
        rules = _recording(PIECE_RULES, log)
        rules[TileKind.STARTER] = _one_exit(side)
        v = check_course(course, rules)
        if v.status is not TrackStatus.VALID:
            continue  # no valid connection that way: no marble loads there
        seen: set[tuple[PlacedTile, int]] = set()
        tiles: list[PlacedTile] = [starter]
        branches = False
        for tile, entered, through in log:
            if (tile, entered) in seen:
                continue
            seen.add((tile, entered))
            tiles.append(tile)
            branches |= not through.caught and len(through.exits) > 1
        routes.append(Walked(tuple(tiles), branches))
    return routes


def route_terms(course: Course, route: Walked) -> dict[str, float]:
    """How much of each term one route holds: its pieces by kind, and its rails."""
    terms: Counter[str] = Counter({BASE: 1})
    for tile in route.tiles[1:]:
        terms[tile.kind.name] += 1
    layers = {layer.layer_id: layer.world_hex_position for layer in course.layer_construction_data}
    rails: dict[frozenset[tuple[int, int]], int] = {}
    for rail in course.rail_construction_data:
        ends: list[HexVector] = []
        for end in (rail.exit_1_identifier, rail.exit_2_identifier):
            ends.append(layers.get(end.retainer_id, HexVector(0, 0)) + end.cell_local_hex_pos)
        a, b = ends
        length = max(abs(a.y - b.y), abs(a.x - b.x), abs(a.y - b.y + a.x - b.x))
        rails[frozenset({(a.y, a.x), (b.y, b.x)})] = length
    height = {(k, cell): h for k, cell, h in tile_heights(course)}

    def h(t: PlacedTile) -> int:
        return height.get((t.kind, (t.world_pos.y, t.world_pos.x)), 0)

    for near, far in pairwise(route.tiles):
        key = frozenset({(near.world_pos.y, near.world_pos.x), (far.world_pos.y, far.world_pos.x)})
        if key in rails and len(key) == 2:
            terms[RAIL] += 1
            terms[RAIL_CELL] += rails[key]
            drop = h(near) - h(far)
            terms[RAIL_DROP] += max(drop, 0)
            terms[RAIL_CLIMB] += max(-drop, 0)
    return {k: float(v) for k, v in terms.items() if v}


# --- the data on disk ------------------------------------------------------------

@dataclass(slots=True)
class Collected:
    observations: list[Observation] = field(default_factory=list)
    left_out: Counter[str] = field(default_factory=Counter)
    several_marbles: list[str] = field(default_factory=list)


def trail_verdict(screens: Path, run: Run) -> str | None:
    """The deliver verdict (by trail, D117) for this run's code, from the deliver.json
    beside its frames folder, if there is one."""
    path = screens / run.folder
    manifest = path.parent / "deliver.json"
    if not manifest.is_file():
        return None
    try:
        doc = json.loads(manifest.read_text())
    except (OSError, ValueError):
        return None
    rows = doc.get("rows", []) if isinstance(doc, dict) else doc
    for row in rows if isinstance(rows, list) else []:
        if isinstance(row, dict) and row.get("code") == run.code and "verdict" in row:
            return str(row["verdict"])
    return None


class Timer(StrEnum):
    """What ends a run's duration. Both count from the play tap."""

    STOP_SQUARE = "stop square"  # the stop square turns back into the triangle (s57-t13)
    TRAIL = "trail"              # the trail stops moving inside the goal (s58-t26)


def _stop_square_problem(t: Timing) -> str | None:
    """Why the stop square cannot time this run, or None."""
    if not t.ran:
        return "never showed the stop square"
    if not t.ended or t.after_tap is None:
        return "never ended within its frames"
    if t.gapped:
        return "stop square not contiguous"
    if t.stalled:
        return "closing bracket stalled"
    return None


def trail_blind(course: Course) -> str | None:
    """Why the trail cannot see this course's finish, or None."""
    try:
        _, hidden = layout_and_hidden(course)
    except TrailUnreadableError as e:
        return f"trail: {e}"
    if hidden:
        # The trail stops on the level above the goal: s58-t26's three funnel runs
        # read 0.25-0.32 s this way, against 7.9-9.6 s by the stop square.
        return "trail: goal drawn under a level, finish out of sight"
    return None


def trail_time(screens: Path, run: Run, course: Course, route: Walked) -> float | str:
    """The play tap to the marble resting in its goal, read from its trail, or why not.

    `race_result`'s reader, on one lane: the route's pieces from the launch pad to
    the goal. The time is the middle of the frame gap in which the trail's far end
    stopped moving inside the goal. The burst is never read.
    """
    blind = trail_blind(course)
    if blind is not None:
        return blind
    cells = [(t.kind, (t.world_pos.y, t.world_pos.x)) for t in route.tiles]
    read = read_run(screens / run.folder, lanes_for([("route", cells)], course), screens)
    if read.problem or not read.finishes:
        return f"trail: {read.problem or 'no frames'}"
    if read.clock is None or read.clock.start != run.timing.tap:
        return "trail: not timed from the tap"
    f = read.finishes[0]
    match f.outcome:
        case Outcome.OUTSIDE:
            return "trail: ends outside its goal"
        case Outcome.UNREAD:
            return f"trail: {f.reason}"
    assert f.time is not None and f.error is not None
    spacing = run.timing.median_interval
    if spacing and 2 * f.error > STALL_FACTOR * spacing:
        return "trail: finish bracket stalled"
    return f.time


def _board_entries(doc: object, manifest: Path) -> Iterator[tuple[str, Path, str | None]]:
    """(code, course file, sha256) for the manifest shapes `course_index` does not read.

    "boards": a list of entries; "pairs": entries nested under "with" and "without";
    a single top-level object, whose file is named by "file" or sits beside the
    manifest with the same stem and a .course suffix. Each is a (code, file) record;
    the sha256, where there is one, is checked by the caller.
    """
    if not isinstance(doc, dict):
        return
    cands: list[object] = [doc]
    cands += doc["boards"] if isinstance(doc.get("boards"), list) else []
    for pair in doc["pairs"] if isinstance(doc.get("pairs"), list) else []:
        if isinstance(pair, dict):
            cands += [pair.get("with"), pair.get("without")]
    for e in cands:
        if not isinstance(e, dict) or not isinstance(e.get("code"), str):
            continue
        name = e.get("file")
        path = manifest.parent / name if isinstance(name, str) else manifest.with_suffix(".course")
        yield e["code"], path, e.get("sha256")


def course_index(screens: Path = SCREENS) -> dict[str, tuple[bytes, str]]:
    """analyze_run_times' index plus the "boards", "pairs" and single-object manifests (s58-t57).

    The first course found for a code stands (s58-t52's rule); a course whose bytes
    do not hash to the manifest's sha256 is never taken.
    """
    found = dict(_listed_course_index(screens))
    for manifest in sorted(screens.rglob("*.json")):
        if manifest.name in ("frames.json", "played.json"):
            continue
        try:
            doc = json.loads(manifest.read_text())
        except (OSError, ValueError):
            continue
        for code, path, want in _board_entries(doc, manifest):
            if code in found or not is_code(code) or not path.is_file():
                continue
            data = path.read_bytes()
            if want is None or hashlib.sha256(data).hexdigest() == want:
                found[code] = (data, str(path.relative_to(screens)))
    return found


def collect(screens: Path = SCREENS, timer: Timer = Timer.STOP_SQUARE) -> Collected:
    """Every saved run `timer` can time and the route walk can fit; the rest counted by reason."""
    index = course_index(screens)
    out = Collected()
    walked: dict[str, list[Walked] | str] = {}
    for run in runs(screens):
        t = run.timing
        reason = None
        if not t.recorded:
            reason = "no tap_time: frame spacing would set the clock (s55-t45)"
        elif timer is Timer.STOP_SQUARE:
            reason = _stop_square_problem(t)
        if reason is None and run.code not in index:
            reason = "no known course"
        if reason is None:
            verdict = trail_verdict(screens, run) or run.finish
            if verdict != "finished":
                reason = f"did not finish ({verdict})"
        if reason is None:
            if run.code not in walked:
                walked[run.code] = walk_routes(parse_course(index[run.code][0]))
            routes = walked[run.code]
            if isinstance(routes, str):
                reason = "more than one launch pad" if "starters;" in routes else routes
            elif len(routes) != 1:
                reason = f"{len(routes)} marbles: the run ends with the slowest"
                out.several_marbles.append(run.folder)
            elif routes[0].branches:
                reason = "route branches"
        if reason is not None:
            out.left_out[reason] += 1
            continue
        course = parse_course(index[run.code][0])
        routes = walked[run.code]
        assert not isinstance(routes, str)
        if timer is Timer.TRAIL:
            duration = trail_time(screens, run, course, routes[0])
            if isinstance(duration, str):
                out.left_out[duration] += 1
                continue
        else:
            assert t.after_tap is not None  # _stop_square_problem saw it ended
            duration = t.after_tap
        out.observations.append(Observation(run.folder, run.code, duration,
                                            route_terms(course, routes[0])))
    return out


# --- the table -------------------------------------------------------------------

def _combo(combo: Mapping[str, float]) -> str:
    if not combo:
        return "0 (no run has it)"
    parts = []
    for k, c in combo.items():
        mag = abs(c)
        term = k if abs(mag - 1) < 1e-6 else f"{mag:.2g} x {k}"
        parts.append(("- " if c < 0 else "+ ") + term)
    s = " ".join(parts)
    return s[2:] if s.startswith("+ ") else s


Fitted = tuple[str, Sequence[Observation], Fit]  # a fit's name, its runs, the fit


def _row(name: str, observations: Sequence[Observation], f: Fit,
         thin: int) -> tuple[str, str]:
    """One term's cells (seconds, +-, runs, courses) in one fit, and its note."""
    with_it = [o for o in observations if o.terms.get(name, 0.0)]
    n_runs, n_courses = len(with_it), len({o.code for o in with_it})
    if name in f.estimate:
        se = f.stderr.get(name)
        se_s = "-" if se is None else f"{se:.2f}"
        note = f"thin: fewer than {thin} courses" if 0 < n_courses < thin else ""
        return f"{f.estimate[name]:>7.2f} {se_s:>5} {n_runs:>4} {n_courses:>4}", note
    combo = f.aliases.get(name, {})
    if not n_runs:
        note = "no run has it"
    elif name in {k.name for k in GOALS} and BASE in combo:
        note = "a goal ends every route: its time is in the base"
    else:
        note = f"not separable: always = {_combo(combo)}; its time is inside theirs"
    return f"{'-':>7} {'-':>5} {n_runs:>4} {n_courses:>4}", note


def table(fits: Sequence[Fitted], thin: int = THIN_COURSES) -> str:
    """Each term's time in each fit, side by side; a note names the fit only where they differ."""
    names = list(dict.fromkeys(k for _, _, f in fits for k in f.columns))
    width = 24  # one fit's cells: seconds, +-, runs, courses
    head = "".join(f"{label:^{width}}" for label, _, _ in fits)
    sub = "".join(f"{'s':>7} {'+-':>5} {'runs':>4} {'crs':>4} " for _ in fits)
    lines = [f"  {'':<22} {head}", f"  {'term':<22} {sub} note"]
    for name in names:
        cells, notes = [], []
        for label, obs, f in fits:
            cell, note = _row(name, obs, f, thin)
            cells.append(cell + " ")
            notes.append((label, note))
        said = {n for _, n in notes if n}
        note = (said.pop() if len(said) == 1 and all(n for _, n in notes)
                else "; ".join(f"{label}: {n}" for label, n in notes if n))
        lines.append(f"  {name:<22} {''.join(cells)} {note}".rstrip())
    return "\n".join(lines)


def coarse(o: Observation) -> Observation:
    """The same run described by how many pieces and rail cells it has, not which kinds."""
    goals = {k.name for k in GOALS}
    pieces = sum(v for k, v in o.terms.items()
                 if k not in goals and k not in {BASE, RAIL, RAIL_CELL, RAIL_DROP, RAIL_CLIMB})
    return Observation(o.label, o.code, o.duration,
                       {BASE: 1.0, PIECE: pieces, RAIL_CELL: o.terms.get(RAIL_CELL, 0.0)})


def _route_text(terms: Mapping[str, float]) -> str:
    return " ".join(f"{k}x{int(v)}" if v != 1 else k for k, v in sorted(terms.items()) if k != BASE)


# --- the replay plan (s58-t8) ----------------------------------------------------

NOISE = 0.25       # s: one duration's own +- (half the frame spacing, s55-t65)
PLAN_COUNT = 12
PLAN_PLAYS = 3
RIDGE = 1e-9       # stands in for zero information until every term is separable
EIG_TOL = 1e-12    # an eigenvalue this small, relative to the largest, is zero

Matrix = list[list[float]]


@dataclass(frozen=True, slots=True)
class Candidate:
    """A course known to finish, and the one route its marble takes."""

    code: str
    terms: Mapping[str, float]
    source: str        # its course file, relative to screenshots/
    handed_out: bool   # in a deliver run's handed-out list
    fitted: int        # its tap-timed runs already in the fit


def finish_record(screens: Path = SCREENS) -> tuple[set[str], set[str]]:
    """Codes with a saved run that finished, and codes with one that did not (`collect`'s rule)."""
    finished: set[str] = set()
    missed: set[str] = set()
    for run in runs(screens):
        verdict = trail_verdict(screens, run) or run.finish
        if verdict == "finished":
            finished.add(run.code)
        elif verdict == "not_finished":
            missed.add(run.code)
    return finished, missed


def candidates(screens: Path, fitted: Sequence[Observation], *, handed_out_only: bool = False
               ) -> tuple[list[Candidate], Counter[str]]:
    """Every course on disk known to finish whose one route the trail fit can time; the
    rest counted.

    Handed-out codes come first, so a tie in the plan goes to the product's own courses.
    """
    from scripts.night_coverage import handed_out

    given = {h.code for h in handed_out(screens / "deliver")}
    finished, missed = finish_record(screens)
    played = Counter(o.code for o in fitted)
    pool: list[Candidate] = []
    left: Counter[str] = Counter()
    for code, (data, source) in sorted(course_index(screens).items()):
        reason = None
        if handed_out_only and code not in given:
            reason = "not handed out"
        elif code in missed:
            reason = "a saved run did not finish"
        elif code not in finished:
            reason = "no saved run finished"
        if reason is None:
            course = parse_course(data)
            routes = walk_routes(course)
            if isinstance(routes, str):
                reason = routes.split(" (")[0]
            elif len(routes) != 1:
                reason = "several marbles"
            elif routes[0].branches:
                reason = "route branches"
            elif (blind := trail_blind(course)) is not None:
                reason = blind
            else:
                pool.append(Candidate(code, route_terms(course, routes[0]), source,
                                      code in given, played[code]))
        if reason is not None:
            left[reason] += 1
    pool.sort(key=lambda c: (not c.handed_out, c.code))
    return pool, left


def _gram(rows: Sequence[Mapping[str, float]], columns: Sequence[str]) -> Matrix:
    """X^T X, X holding each row's terms in `columns` order."""
    g = [[0.0] * len(columns) for _ in columns]
    for row in rows:
        x = [row.get(c, 0.0) for c in columns]
        for i, xi in enumerate(x):
            if xi:
                for j, xj in enumerate(x):
                    g[i][j] += xi * xj
    return g


def _unit(g: Matrix) -> list[float]:
    """Each column's scale to unit length; 0 for a column no row has."""
    return [1 / math.sqrt(g[i][i]) if g[i][i] > 0 else 0.0 for i in range(len(g))]


def _scaled(g: Matrix, scale: Sequence[float]) -> Matrix:
    return [[g[i][j] * scale[i] * scale[j] for j in range(len(g))] for i in range(len(g))]


def _eigen(a: Matrix) -> tuple[list[float], Matrix]:
    """Eigenvalues of a symmetric matrix and its eigenvectors (the columns of the second
    result), by cyclic Jacobi rotations. Pure stdlib; the matrices here are ~15 wide."""
    n = len(a)
    a = [list(row) for row in a]
    v = [[float(i == j) for j in range(n)] for i in range(n)]
    size = math.fsum(x * x for row in a for x in row)
    for _ in range(64):
        if math.fsum(a[i][j] ** 2 for i in range(n) for j in range(i + 1, n)) <= 1e-30 * size:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if a[p][q] == 0.0:
                    continue
                theta = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = math.copysign(1.0, theta) / (abs(theta) + math.sqrt(theta * theta + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                for m in (*a, *v):  # columns p and q of a and v
                    m[p], m[q] = c * m[p] - s * m[q], s * m[p] + c * m[q]
                ap, aq = a[p], a[q]  # rows p and q of a
                a[p] = [c * x - s * y for x, y in zip(ap, aq, strict=True)]
                a[q] = [s * x + c * y for x, y in zip(ap, aq, strict=True)]
    return [a[i][i] for i in range(n)], v


@dataclass(frozen=True, slots=True)
class Design:
    """How well a set of runs separates the terms, every column scaled to unit length."""

    courses: int
    runs: int
    rank: int
    columns: int
    smallest: float    # smallest singular value; 0 when rank < columns
    condition: float   # largest over smallest; inf when rank < columns


@dataclass(frozen=True, slots=True)
class Spectrum:
    """X^T X with unit-length columns, taken apart: `live` indexes its nonzero eigenvalues."""

    scale: list[float]
    values: list[float]
    vectors: Matrix
    live: list[int]


def spectrum(obs: Sequence[Observation], columns: Sequence[str]) -> Spectrum:
    g = _gram([o.terms for o in obs], columns)
    scale = _unit(g)
    values, vectors = _eigen(_scaled(g, scale))
    top = max(values, default=0.0)
    return Spectrum(scale, values, vectors, [i for i, v in enumerate(values) if v > EIG_TOL * top])


def design(obs: Sequence[Observation], columns: Sequence[str]) -> Design:
    s = spectrum(obs, columns)
    sv = sorted(math.sqrt(max(v, 0.0)) for v in s.values)
    full = 0 < len(s.live) == len(columns)
    return Design(len({o.code for o in obs}), len(obs), len(s.live), len(columns),
                  sv[0] if full else 0.0, sv[-1] / sv[0] if full else math.inf)


def errors_of(s: Spectrum, columns: Sequence[str], noise: float = NOISE) -> dict[str, float | None]:
    """Each term's expected +- if every run is known to `noise`, or None where the runs
    cannot separate it: noise x sqrt of the term's diagonal entry of (X^T X)^-1."""
    out: dict[str, float | None] = {}
    for j, name in enumerate(columns):
        if s.scale[j] == 0.0 or 1.0 - math.fsum(s.vectors[j][i] ** 2 for i in s.live) > 1e-6:
            out[name] = None  # part of the term lies where no run looks
            continue
        var = math.fsum(s.vectors[j][i] ** 2 / s.values[i] for i in s.live)
        out[name] = noise * s.scale[j] * math.sqrt(var)
    return out


def expected_errors(obs: Sequence[Observation], columns: Sequence[str],
                    noise: float = NOISE) -> dict[str, float | None]:
    return errors_of(spectrum(obs, columns), columns, noise)


@dataclass(frozen=True, slots=True)
class Pick:
    candidate: Candidate
    why: str


def _observed(c: Candidate) -> Observation:
    return Observation(c.code, c.code, 0.0, c.terms)


def _why(c: Candidate, before: Mapping[str, float | None], after: Mapping[str, float | None],
         grew: bool) -> str:
    """Why `c` was picked: the terms it made separable; else that it opened a new
    direction; else which of its own terms' +- it shrank most."""
    new = [k for k, v in after.items() if v is not None and before.get(k) is None]
    if new:
        return "separates " + ", ".join(new)
    if grew:
        return "a mix of terms no run had; a later pick separates them"
    shrunk = [(b / a, k) for k, a in after.items()
              if c.terms.get(k) and a and (b := before.get(k))]
    if not shrunk:
        return "repeats what the runs already hold"
    _, k = max(shrunk)
    return f"{k} +-{before[k]:.2f} -> {after[k]:.2f} s"


def choose(pool: Sequence[Candidate], fitted: Sequence[Observation], columns: Sequence[str],
           count: int = PLAN_COUNT, plays: int = PLAN_PLAYS) -> list[Pick]:
    """Pick up to `count` courses, each the one the runs so far predict least well.

    Adding the route x with the largest x^T M^-1 x (M = X^T X of the runs so far)
    grows det M the most: the sequential D-optimal rule. A route along a direction
    no run covers scores 1/RIDGE, so new directions are taken first. Columns are
    scaled by their length over everything, so no term wins by its units.
    """
    scale = _unit(_gram([*(o.terms for o in fitted), *(c.terms for c in pool)], columns))
    info = _scaled(_gram([o.terms for o in fitted], columns), scale)
    obs = list(fitted)
    now = spectrum(obs, columns)
    before = errors_of(now, columns)
    left = list(pool)
    picks: list[Pick] = []

    def x_of(c: Candidate) -> list[float]:
        return [c.terms.get(k, 0.0) * s for k, s in zip(columns, scale, strict=True)]

    while left and len(picks) < count:
        values, vectors = _eigen(info)
        axes = [([row[i] for row in vectors], 1 / (max(v, 0.0) + RIDGE))
                for i, v in enumerate(values)]
        gains = [math.fsum(_dot(u, x_of(c)) ** 2 * w for u, w in axes) for c in left]
        best = left[gains.index(max(gains))]  # the first of equals: handed-out codes come first
        left.remove(best)
        x = x_of(best)
        info = [[info[i][j] + plays * x[i] * x[j] for j in range(len(x))] for i in range(len(x))]
        obs += [_observed(best)] * plays
        then = spectrum(obs, columns)
        after = errors_of(then, columns)
        picks.append(Pick(best, _why(best, before, after, len(then.live) > len(now.live))))
        now, before = then, after
    return picks


@dataclass(frozen=True, slots=True)
class Plan:
    columns: tuple[str, ...]                     # the terms this pool can separate
    aliases: Mapping[str, Mapping[str, float]]  # the terms no choice from it can
    picks: tuple[Pick, ...]
    plays: int
    designs: tuple[tuple[str, Design], ...]
    errors: tuple[tuple[str, Mapping[str, float | None]], ...]  # label -> term -> +-


def make_plan(fitted: Sequence[Observation], pool: Sequence[Candidate],
              count: int = PLAN_COUNT, plays: int = PLAN_PLAYS) -> Plan:
    every = [*fitted, *(_observed(c) for c in pool)]
    cols = columns_for(every)
    whole = fit(every, cols)
    columns = tuple(k for k in cols if k in whole.estimate)
    picks = choose(pool, fitted, columns, count, plays)
    chosen = [_observed(p.candidate) for p in picks]
    every_x = [*fitted, *(o for o in every[len(fitted):] for _ in range(plays))]
    with_chosen = [*fitted, *(o for o in chosen for _ in range(plays))]
    designs = (
        ("runs already fitted", design(fitted, columns)),
        ("chosen courses", design(chosen, columns)),
        ("all candidates", design(every[len(fitted):], columns)),
        (f"fitted + chosen x{plays}", design(with_chosen, columns)),
        (f"fitted + all candidates x{plays}", design(every_x, columns)),
    )
    errors = (("now", expected_errors(fitted, columns)),
              (f"+ chosen x{plays}", expected_errors(with_chosen, columns)),
              (f"+ all x{plays}", expected_errors(every_x, columns)))
    return Plan(columns, whole.aliases, tuple(picks), plays, designs, errors)


def replay_command(plan: Plan) -> str:
    """The live batch: every pick played `plays` times by share link in one boot; frames.json
    records `tap_time` and `frame_times` (s55-t59), so `collect` can time each run."""
    codes = " ".join(p.candidate.code for p in plan.picks)
    return f"uv run python -m scripts.probe_finish_frames --link --runs {plan.plays} {codes}"


def format_plan(plan: Plan, pool: Sequence[Candidate], left_out: Counter[str]) -> str:
    n = len(plan.picks)
    left = ", ".join(f"{k} {r}" for r, k in left_out.most_common()) or "none"
    out = [f"replay plan: {n} courses x {plan.plays} plays = {n * plan.plays} runs, no uploads",
           f"pool: {len(pool)} courses known to finish, {sum(c.handed_out for c in pool)} of them "
           f"handed out; left out: {left}"]
    for name, combo in plan.aliases.items():
        why = ("a goal ends every route: its time is in the base"
               if BASE in combo else f"always = {_combo(combo)}" if combo else "no course has it")
        out.append(f"  no choice from this pool separates {name}: {why}")
    out.append("\nchosen, in pick order (each the course the runs so far predict least well):")
    for p in plan.picks:
        c = p.candidate
        tag = "handed out" if c.handed_out else ""
        k = int(coarse(_observed(c)).terms[PIECE])
        out.append(f"  {c.code}  {tag:<10} {k} piece{'' if k == 1 else 's'}  "
                   f"{_route_text(c.terms):<44} fitted {c.fitted}  {p.why}")
        out.append(f"  {'':10}  {c.source}")
    out.append("\nhow well each design separates the terms (columns scaled to unit length):")
    out.append(f"  {'design':<30} {'courses':>7} {'runs':>5} {'rank':>7} {'smallest sv':>12} "
               f"{'condition':>10}")
    for label, d in plan.designs:
        cond = "inf" if math.isinf(d.condition) else f"{d.condition:.1f}"
        out.append(f"  {label:<30} {d.courses:>7} {d.runs:>5} {f'{d.rank}/{d.columns}':>7} "
                   f"{d.smallest:>12.3f} {cond:>10}")
    out.append(f"\nexpected +- per term, s, if each run is known to +-{NOISE} s "
               "(- = not separable):")
    head = "".join(f"{label:>14}" for label, _ in plan.errors)
    out.append(f"  {'term':<22} {'chosen':>6}{head}")
    for term in plan.columns:
        k = sum(1 for p in plan.picks if p.candidate.terms.get(term))
        cells = "".join(f"{'-' if e[term] is None else f'{e[term]:.2f}':>14}"
                        for _, e in plan.errors)
        out.append(f"  {term:<22} {k:>6}{cells}")
    out.append("\nreplay (one cold boot; then rerun `uv run python -m scripts.piece_timing`):")
    out.append(f"  {replay_command(plan)}")
    return "\n".join(out)


def _held_line(held: Sequence[HeldOut]) -> str:
    ok = [e for e in held if e.predicted is not None]
    err = [e.actual - e.predicted for e in ok if e.predicted is not None]
    mean = [e.actual - e.mean_of_others for e in ok]
    med = statistics.median(abs(e) for e in err) if err else math.nan
    return (f"{len(ok)} of {len(held)} runs predictable; rms error {rms(err):.2f} s, "
            f"median |error| {med:.2f} s; guessing the other courses' mean: rms {rms(mean):.2f} s")


COARSE = [BASE, PIECE, RAIL_CELL]


def _coarse_line(observations: Sequence[Observation]) -> str:
    cf = fit([coarse(o) for o in observations], COARSE)
    return ", ".join(f"{k} {cf.estimate[k]:.2f} +- {cf.stderr.get(k, math.nan):.2f} s"
                     for k in COARSE if k in cf.estimate) + f"; residual rms {cf.rms:.2f} s"


def _waits(stop: Sequence[Observation], trail: Sequence[Observation]) -> list[float]:
    """Per run timed both ways: how long the stop square outlasts the trail's finish."""
    finished = {o.label: o.duration for o in trail}
    return [o.duration - finished[o.label] for o in stop if o.label in finished]


def compare(stop: Sequence[Observation], trail: Sequence[Observation]) -> list[str]:
    """Both fits side by side: the table, each fit's scatter, held-out errors and the wait."""
    fits: list[Fitted] = [(Timer.STOP_SQUARE.value, stop, fit(stop, columns_for(stop))),
                          (Timer.TRAIL.value, trail, fit(trail, columns_for(trail)))]
    out = ["Run time from the play tap, s: base + time per piece + time per rail "
           "(least squares; +- one standard error)", table(fits), ""]
    for label, _, f in fits:
        out.append(f"{label}: {len(f.estimate)} terms from {f.runs} runs ({f.dof} spare); "
                   f"residual rms {f.rms:.2f} s")
    out.append("held out, one course at a time (its runs predicted from a fit to the other "
               "courses'):")
    labels = {o.label for o in trail}
    same = [o for o in stop if o.label in labels]
    # The third row asks whether a difference comes from the clock or from which runs.
    rows = [*((label, obs) for label, obs, _ in fits),
            (f"stop square on the trail's {len(same)} runs", same)]
    for label, obs in rows:
        held = leave_one_course_out(obs, columns_for(obs))
        out.append(f"  {label}, by piece kind: {_held_line(held)}")
        stuck = [e.label for e in held if e.predicted is None]
        if stuck:
            out.append(f"    not predictable (a piece no other course separates): "
                       f"{', '.join(stuck)}")
        out.append(f"  {label}, by piece count and rail cells: "
                   f"{_held_line(leave_one_course_out([coarse(o) for o in obs], COARSE))}")
    for label, obs, _ in fits:
        out.append(f"coarse fit, {label}: {_coarse_line(obs)}")
    waits = _waits(stop, trail)
    if len(waits) > 1:
        out.append(f"the stop square ends after the trail's finish, on the {len(waits)} runs "
                   f"timed both ways: mean {statistics.fmean(waits):.2f} s, sd "
                   f"{statistics.stdev(waits):.2f} s, {min(waits):.2f} to {max(waits):.2f} s")
    return out


def per_run(stop: Sequence[Observation], trail: Sequence[Observation]) -> list[str]:
    """Each run's duration by both clocks, with each one's held-out prediction."""
    held = {}
    for name, obs in ((Timer.STOP_SQUARE, stop), (Timer.TRAIL, trail)):
        held[name] = {e.label: e for e in leave_one_course_out(obs, columns_for(obs))}
    terms = {o.label: o.terms for o in (*stop, *trail)}
    out = ["Per run: each clock's duration, then its held-out prediction, s",
           f"  {'run':<42} {'stop square':>13} {'trail':>13}"]
    for label in sorted(terms):
        cells = []
        for name in Timer:
            e = held[name].get(label)
            if e is None:
                cells.append(f"{'-':>13}")
            else:
                pred = "-" if e.predicted is None else f"{e.predicted:.2f}"
                cells.append(f"{e.actual:>7.2f} {pred:>5}")
        out.append(f"  {label:<42} {' '.join(cells)}  {_route_text(terms[label])}")
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--screens", type=Path, default=SCREENS)
    ap.add_argument("--runs", action="store_true", help="also print each run, actual and predicted")
    ap.add_argument("--plan", action="store_true", help="pick courses to replay; print the command")
    ap.add_argument("--count", type=int, default=PLAN_COUNT, help="with --plan: courses to pick")
    ap.add_argument("--plays", type=int, default=PLAN_PLAYS, help="with --plan: plays per course")
    ap.add_argument("--handed-out-only", action="store_true",
                    help="with --plan: only codes a deliver run handed out")
    args = ap.parse_args(argv)

    if args.plan:
        obs = collect(args.screens, Timer.TRAIL).observations
        pool, left = candidates(args.screens, obs, handed_out_only=args.handed_out_only)
        if not pool:
            print("no course on disk is known to finish")
            return 1
        print(format_plan(make_plan(obs, pool, args.count, args.plays), pool, left))
        return 0
    data = {timer: collect(args.screens, timer) for timer in Timer}
    for timer, d in data.items():
        obs = d.observations
        print(f"timed by the {timer.value}: {len(obs)} runs ({len({o.code for o in obs})} "
              f"courses); left out:")
        for reason, n in d.left_out.most_common():
            print(f"  {n:>4}  {reason}")
    stop, trail = data[Timer.STOP_SQUARE].observations, data[Timer.TRAIL].observations
    if not stop or not trail:
        print("nothing to fit")
        return 1
    print("\n" + "\n".join(compare(stop, trail)))
    several = data[Timer.STOP_SQUARE].several_marbles
    if several:
        print(f"several-marble runs left out: {', '.join(several)}")
    if args.runs:
        print("\n" + "\n".join(per_run(stop, trail)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
