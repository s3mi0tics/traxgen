"""How long does a marble spend in each piece? A fit over saved runs (s57-t13).

    uv run python -m scripts.piece_timing            # the table
    uv run python -m scripts.piece_timing --runs     # plus each run, actual and predicted

Groundwork for race mode (vision.md): three tracks that take about equal time
need a time per piece. Offline, over runs already on disk; no renders.

**The fit, in one sentence.** Each run's duration is treated as a fixed start-up
time plus a time for every piece the marble passes through, plus a time per rail
and per rail cell, and the script picks the piece times that make those sums
come closest to the measured durations (least squares).

**Durations.** Only runs whose frames.json carries s55-t59's clock (`tap_time`,
`frame_times`) are used: the run is timed from the play tap to the middle of the
bracket where the stop square turns back into the triangle (s55-t65), so it is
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
scatter. Leave-one-out: each run is predicted from a fit to all the others, and
the error is compared with the simplest guess, the other runs' mean duration. A
run whose pieces the other runs cannot cover is not predictable and is counted.
A coarse fit beside it -- base + time per piece of any kind + time per rail cell --
says whether knowing the kinds predicts better than knowing only how many.

Path: traxgen/scripts/piece_timing.py
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from itertools import pairwise
from pathlib import Path

from scripts.analyze_run_times import SCREENS, Run, course_index, runs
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
class LeaveOneOut:
    """Each run predicted from a fit to the others; None where it cannot be."""

    label: str
    actual: float
    predicted: float | None
    mean_of_others: float


def leave_one_out(observations: Sequence[Observation], columns: Sequence[str]) -> list[LeaveOneOut]:
    """Refit without each run in turn and predict it."""
    out = []
    for i, o in enumerate(observations):
        rest = [p for j, p in enumerate(observations) if j != i]
        f = fit(rest, columns)
        mean = statistics.fmean(p.duration for p in rest) if rest else math.nan
        out.append(LeaveOneOut(o.label, o.duration, f.predict(o.terms), mean))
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


def collect(screens: Path = SCREENS) -> Collected:
    """Every saved run that can be fitted, and a count of the rest by reason."""
    index = course_index(screens)
    out = Collected()
    walked: dict[str, list[Walked] | str] = {}
    for run in runs(screens):
        t = run.timing
        reason = None
        if not t.recorded:
            reason = "no tap_time: frame spacing would set the clock (s55-t45)"
        elif not t.ran:
            reason = "never showed the stop square"
        elif not t.ended or t.after_tap is None:
            reason = "never ended within its frames"
        elif t.gapped:
            reason = "stop square not contiguous"
        elif t.stalled:
            reason = "closing bracket stalled"
        elif run.code not in index:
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
        out.observations.append(Observation(run.folder, run.code, t.after_tap,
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


def table(observations: Sequence[Observation], f: Fit, thin: int = THIN_COURSES) -> str:
    lines = [f"  {'term':<22} {'seconds':>8} {'+-':>6} {'runs':>5} {'courses':>8}  note"]
    for name in f.columns:
        with_it = [o for o in observations if o.terms.get(name, 0.0)]
        n_runs, n_courses = len(with_it), len({o.code for o in with_it})
        if name in f.estimate:
            se = f.stderr.get(name)
            note = f"thin: fewer than {thin} courses" if n_courses < thin else ""
            se_s = "-" if se is None else f"{se:.2f}"
            lines.append(f"  {name:<22} {f.estimate[name]:>8.2f} {se_s:>6} {n_runs:>5} "
                         f"{n_courses:>8}  {note}")
        else:
            combo = f.aliases.get(name, {})
            if not n_runs:
                note = "no run has it"
            elif name in {k.name for k in GOALS} and BASE in combo:
                note = "a goal ends every route: its time is in the base"
            else:
                note = f"not separable: always = {_combo(combo)}; its time is inside theirs"
            lines.append(f"  {name:<22} {'-':>8} {'-':>6} {n_runs:>5} {n_courses:>8}  {note}")
    return "\n".join(lines)


def coarse(o: Observation) -> Observation:
    """The same run described by how many pieces and rail cells it has, not which kinds."""
    goals = {k.name for k in GOALS}
    pieces = sum(v for k, v in o.terms.items()
                 if k not in goals and k not in {BASE, RAIL, RAIL_CELL, RAIL_DROP, RAIL_CLIMB})
    return Observation(o.label, o.code, o.duration,
                       {BASE: 1.0, PIECE: pieces, RAIL_CELL: o.terms.get(RAIL_CELL, 0.0)})


def _loo_line(loo: Sequence[LeaveOneOut]) -> str:
    ok = [e for e in loo if e.predicted is not None]
    err = [e.actual - e.predicted for e in ok if e.predicted is not None]
    mean = [e.actual - e.mean_of_others for e in ok]
    med = statistics.median(abs(e) for e in err) if err else math.nan
    return (f"{len(ok)} of {len(loo)} runs predictable; rms error {rms(err):.2f} s, "
            f"median |error| {med:.2f} s; guessing the others' mean instead: rms {rms(mean):.2f} s")


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--screens", type=Path, default=SCREENS)
    ap.add_argument("--runs", action="store_true", help="also print each run, actual and predicted")
    args = ap.parse_args(argv)

    data = collect(args.screens)
    obs = data.observations
    print(f"runs fitted: {len(obs)} ({len({o.code for o in obs})} courses); left out:")
    for reason, n in data.left_out.most_common():
        print(f"  {n:>4}  {reason}")
    if not obs:
        print("nothing to fit")
        return 1
    cols = columns_for(obs)
    f = fit(obs, cols)
    print("\nRun duration from the play tap, s: base + time per piece + time per rail "
          "(least squares; +- one standard error)")
    print(table(obs, f))
    print(f"\nterms fitted: {len(f.estimate)} from {f.runs} runs ({f.dof} spare); "
          f"residual rms {f.rms:.2f} s; each duration is known to about +-0.25 s")
    loo = leave_one_out(obs, cols)
    print("leave-one-out (each run predicted from a fit to the others):")
    print(f"  by piece kind: {_loo_line(loo)}")
    stuck = [e.label for e in loo if e.predicted is None]
    if stuck:
        print(f"    not predictable (a piece no other run separates): {', '.join(stuck)}")
    simple = [coarse(o) for o in obs]
    cf = fit(simple, [BASE, PIECE, RAIL_CELL])
    print("coarse fit: " + ", ".join(
        f"{k} {cf.estimate[k]:.2f} +- {cf.stderr.get(k, math.nan):.2f} s"
        for k in (BASE, PIECE, RAIL_CELL) if k in cf.estimate)
        + f"; residual rms {cf.rms:.2f} s")
    print(f"  by piece count and rail cells only: "
          f"{_loo_line(leave_one_out(simple, [BASE, PIECE, RAIL_CELL]))}")
    if data.several_marbles:
        print(f"several-marble runs left out: {', '.join(data.several_marbles)}")
    if args.runs:
        print("\nPer run: actual, fitted from all, leave-one-out prediction")
        for o, e in zip(obs, loo, strict=True):
            pred = f.predict(o.terms)
            fit_s = "-" if pred is None else f"{pred:.2f}"
            loo_s = "-" if e.predicted is None else f"{e.predicted:.2f}"
            kinds = " ".join(f"{k}x{int(v)}" if v != 1 else k
                             for k, v in sorted(o.terms.items()) if k != BASE)
            print(f"  {o.label:<40} {o.duration:>5.2f} {fit_s:>5} {loo_s:>5}  {kinds}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
