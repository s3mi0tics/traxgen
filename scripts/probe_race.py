"""Race-mode candidates: boards of three launch pads whose marbles should finish together (s58-t9).

    uv run python -m scripts.probe_race             # build, check, predict; write screenshots/race/
    uv run python -m scripts.probe_race --upload    # also upload every board that passes

vision.md's race mode is three tracks whose marbles finish at about the same
time. A launch pad releases its marbles together (D106), and on that decision's
board, three pads, all six marbles were level in the first frame after play: so
a board with three pads, each feeding its own route into its own goal, is a race
once play is pressed. These boards are the offline half: built, checked and
predicted here, played by a later task.

**The routes.** Every route is one the route search found VALID on the standard
square, and all but one were already played alone in deliver runs (s55), so each
carries its own measured time beside the prediction. They sit exactly where they
were played: a route is rebuilt alone to the bytes its deliver manifest recorded
(`Solo.sha256`). No two timed rail routes of equal length sit far enough apart
for a third, so `UKSE_moved` is UKSENOVLFP's shape moved to the far side of the
board: the same tiles and rail, checked VALID and readable there, never played
there. Its twin's time stands beside it.

**Keeping marbles apart.** The checker refuses a course with more than one
launch pad (`N starters; measured with one`), so the board as a whole reads
UNMEASURED and that verdict is reported, not hidden. Instead: (1) each route is
checked alone; (2) each route is checked in place, on the full board with the
other two pads removed, and its marble must walk exactly its own tiles; (3) no
two routes come within SPACING cells of each other, counting the cells under
rails, so no doorway of one route faces a cell of another.

**Predicted times.** `scripts/piece_timing.py`'s coarse fit, refitted here from
the runs on disk: base + time per piece + time per rail cell. On today's runs the
piece term is within one standard error of zero and the rail cell is the one term
that predicts (s57-t13). A race board's three routes have the same number of
pieces and rail cells, so the coarse fit calls them equal whatever its
coefficients, while their kinds differ: the per-kind fit, printed beside it, is
what the race tests. The control board is deliberately unequal: 0, 2 and 4 rail
cells, a staircase the coarse fit spreads over about a second.

**Not buildable from one set.** Each board holds three launch pads and three
goals; the PRO Vertical Starter-Set has one of each, so the validator reports
inventory overuse. In the app that does not matter.

Output: screenshots/race/<board>.course and race.json (rows the run-time tools
index by code). A rerun keeps the code of every board whose bytes have not
changed, and `--upload` uploads only boards that have none.

Path: traxgen/scripts/probe_race.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from enum import StrEnum
from itertools import combinations
from pathlib import Path

from scripts.analyze_run_times import SCREENS
from scripts.piece_timing import (
    BASE,
    PIECE,
    RAIL_CELL,
    Fit,
    Observation,
    coarse,
    collect,
    columns_for,
    fit,
    leave_one_course_out,
    rms,
    route_terms,
    walk_routes,
)
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.ring_board import hex_distance
from traxgen.route_search import Route, course_of
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, TrackVerdict, check_course
from traxgen.trail import trail_layout
from traxgen.types import TileKind
from traxgen.validator import Rule, Severity, validate

# Fewest steps between any cell of one route and any cell of another: two empty
# cells between them, the spacing s50's two-marble board used.
SPACING = 3
# A race board's predicted times may differ by at most this (the task's done check).
RACE_SPREAD_S = 0.5
INVENTORY_RULES = frozenset({
    Rule.INVENTORY_BUDGET_TILES, Rule.INVENTORY_BUDGET_STACKERS,
    Rule.INVENTORY_BUDGET_STRUCTURAL, Rule.INVENTORY_BUDGET_RAILS,
})

T = TileKind
V = HexVector


@dataclass(frozen=True)
class Solo:
    """Where a route was played alone: its share code, and the title and sha256 it was
    uploaded with (its deliver manifest's row)."""

    code: str
    title: str
    sha256: str


@dataclass(frozen=True)
class RaceRoute:
    name: str
    route: Route
    solo: Solo | None = None  # played alone, at this place
    twin: str | None = None   # the share code its shape was played alone under, elsewhere


def _route(tiles: Sequence[tuple[TileKind, tuple[int, int], int]],
           rails: tuple[tuple[int, int, int], ...] = ()) -> Route:
    return Route(tuple((k, V(*c), r) for k, c, r in tiles), rails)


# Deliver picks played alone on 2026-12-01 (s55), copied from their deliver.json rows.
ROUTES: Mapping[str, RaceRoute] = {r.name: r for r in (
    RaceRoute("4STFJHJMMX", _route([
        (T.STARTER, (3, 4), 0), (T.THREEWAY, (2, 4), 4), (T.SWITCH_LEFT, (2, 3), 0),
        (T.SWITCH_LEFT, (1, 3), 3), (T.GOAL_RAIL, (0, 4), 2)]),
        Solo("4STFJHJMMX", "traxgen-deliver-7",
             "bcbc77d92d55194130f7c97cc117f7cfa5cebc17f8e0e6102117048b0a49195f")),
    RaceRoute("OA59BR6E6Y", _route([
        (T.STARTER, (-6, 4), 0), (T.CURVE, (-6, 5), 0), (T.CURVE, (-5, 4), 1),
        (T.CURVE, (-5, 3), 2), (T.GOAL_RAIL, (-4, 3), 0)]),
        Solo("OA59BR6E6Y", "traxgen-deliver-1",
             "52dbf7f014e677e1d8cedc76d43918088cb032421b3d352150e9122a8a48fc4b")),
    RaceRoute("QNDW55SXSO", _route([
        (T.STARTER, (5, -3), 0), (T.SWITCH_RIGHT, (4, -3), 1), (T.SWITCH_RIGHT, (4, -4), 2),
        (T.CANNON, (5, -5), 5), (T.GOAL_RAIL, (6, -6), 5)]),
        Solo("QNDW55SXSO", "traxgen-deliver-8",
             "040e70c5cbc4d50a9115f9a966fb9357e839b9ae9123098e31c03f8b82fcaa33")),
    RaceRoute("5RQ7ODFG6K", _route([
        (T.STARTER, (-3, -1), 0), (T.CROSS, (-3, 0), 1), (T.CROSS, (-3, 1), 1),
        (T.CROSS, (-3, 2), 1), (T.GOAL_RAIL, (-3, 3), 1)]),
        Solo("5RQ7ODFG6K", "traxgen-deliver-2",
             "747cc964550745771cc9dab137f91ee9880865d03c4299741a27bd88e302e1e8")),
    RaceRoute("QVN6YQ45JU", _route([
        (T.STARTER, (1, 0), 0), (T.CURVE, (0, 0), 1), (T.CURVE, (1, -1), 1),
        (T.CURVE, (1, -2), 0), (T.GOAL_RAIL, (0, -2), 3)]),
        Solo("QVN6YQ45JU", "traxgen-deliver-5",
             "81753e3c4b88c7a46855a3da7a66540f26e756ee84acddd289471c61c6337334")),
    RaceRoute("BMI7FRTGAW", _route([
        (T.STARTER, (0, -3), 0), (T.CURVE, (-2, -3), 2), (T.CURVE, (-2, -2), 3),
        (T.SWITCH_RIGHT, (-1, -2), 0), (T.GOAL_RAIL, (-1, -1), 1)], ((0, 2, 0),)),
        Solo("BMI7FRTGAW", "traxgen-deliver-4",
             "a42a41ce78747e4b0daf291d9f1b178bc8a4e28537ecd8f34d6c72c2db8bc786")),
    RaceRoute("G9OI4V4LTT", _route([
        (T.STARTER, (-6, 4), 0), (T.CURVE, (-6, 5), 0), (T.CURVE, (-5, 4), 1),
        (T.CURVE, (-5, 2), 2), (T.GOAL_RAIL, (-4, 2), 0)], ((2, 3, 0),)),
        Solo("G9OI4V4LTT", "traxgen-deliver-1",
             "ca5d0b7a125fbea15028d1df829e660005762da4f8823bfa9c33db4c6cdbd129")),
    RaceRoute("YOOHOJH6DS", _route([
        (T.STARTER, (3, 4), 0), (T.SWITCH_RIGHT, (-1, 4), 1), (T.SWITCH_RIGHT, (-1, 3), 2),
        (T.CANNON, (0, 2), 5), (T.GOAL_RAIL, (1, 1), 5)], ((0, 2, 0),)),
        Solo("YOOHOJH6DS", "traxgen-deliver-7",
             "9615c7e339dd992cb1937d4a41f65f539623049ffd8b14b97cc33320fa5e270c")),
    # UKSENOVLFP's shape (played alone in 5.72 s, s55) moved 6 rows down, (6, 0): the
    # farthest place from BMI7FRTGAW and G9OI4V4LTT where every cell is usable.
    RaceRoute("UKSE_moved", _route([
        (T.STARTER, (4, 2), 0), (T.SWITCH_LEFT, (2, 2), 3), (T.SWITCH_LEFT, (1, 3), 2),
        (T.THREEWAY, (1, 4), 0), (T.GOAL_RAIL, (2, 4), 0)], ((0, 2, 0),)),
        twin="UKSENOVLFP"),
)}


class BoardKind(StrEnum):
    RACE = "race"        # predicted to finish within RACE_SPREAD_S
    CONTROL = "control"  # deliberately unequal: does the timing model predict anything?


@dataclass(frozen=True)
class RaceBoard:
    name: str
    kind: BoardKind
    routes: tuple[RaceRoute, ...]

    @property
    def title(self) -> str:
        return f"traxgen-race-{self.name}"


def _board(name: str, kind: BoardKind, *routes: str) -> RaceBoard:
    return RaceBoard(name, kind, tuple(ROUTES[r] for r in routes))


BOARDS: tuple[RaceBoard, ...] = (
    # Three kinds families, no rails; solo times 5.36, 5.53, 5.17.
    _board("race_a", BoardKind.RACE, "4STFJHJMMX", "OA59BR6E6Y", "QNDW55SXSO"),
    # Switches and a threeway, crosses, curves; solo 5.36, 5.50, 5.60.
    _board("race_b", BoardKind.RACE, "4STFJHJMMX", "5RQ7ODFG6K", "QVN6YQ45JU"),
    # One 2-cell rail each; solo 5.75, 5.86, and 5.72 for the moved route's twin.
    _board("race_rails", BoardKind.RACE, "BMI7FRTGAW", "G9OI4V4LTT", "UKSE_moved"),
    # 0, 2 and 4 rail cells; QNDW and YOOH hold the same kinds; solo 5.17, 5.75, 6.77.
    _board("control", BoardKind.CONTROL, "QNDW55SXSO", "BMI7FRTGAW", "YOOHOJH6DS"),
)


# --- geometry --------------------------------------------------------------------

def occupied(route: Route) -> frozenset[HexVector]:
    """The route's tiles and the cells its rails pass over."""
    cells = {c for _, c, _ in route.tiles}
    for index, direction, _ in route.rails:
        here, there = route.tiles[index][1], route.tiles[index + 1][1]
        for _ in range(hex_distance(here, there) - 1):
            here = here.neighbor(direction)
            cells.add(here)
    return frozenset(cells)


def spacing(a: Route, b: Route) -> int:
    """Fewest steps between a cell of `a` and a cell of `b`."""
    return min(hex_distance(x, y) for x in occupied(a) for y in occupied(b))


def merge(courses: Sequence[Course]) -> Course:
    """One course holding every tile and rail of `courses`, all built on the same plates.

    Refuses a world cell held twice and anything but plates, tiles and rails.
    """
    first = courses[0]
    plates = [(layer.layer_id, layer.world_hex_position) for layer in first.layer_construction_data]
    for c in courses:
        if [(lay.layer_id, lay.world_hex_position) for lay in c.layer_construction_data] != plates:
            raise ValueError("courses are not on the same plates")
        if c.pillar_construction_data or c.wall_construction_data:
            raise ValueError("only plates, tiles and rails can be merged")
    layers = []
    seen: set[tuple[int, int]] = set()
    for i, layer in enumerate(first.layer_construction_data):
        cells = tuple(cell for c in courses
                      for cell in c.layer_construction_data[i].cell_construction_datas)
        for cell in cells:
            world = layer.world_hex_position + cell.local_hex_position
            if (world.y, world.x) in seen:
                raise ValueError(f"world cell {(world.y, world.x)} is held twice")
            seen.add((world.y, world.x))
        layers.append(replace(layer, cell_construction_datas=cells))
    rails = tuple(r for c in courses for r in c.rail_construction_data)
    return replace(first, layer_construction_data=tuple(layers), rail_construction_data=rails)


def board_course(board: RaceBoard) -> Course:
    return merge([course_of(r.route, plate_offsets=STANDARD_SQUARE, title=board.title)
                  for r in board.routes])


def with_one_pad(course: Course, pad: HexVector) -> Course:
    """`course` with every launch pad but the one on `pad` taken off."""
    layers = []
    for layer in course.layer_construction_data:
        cells = tuple(
            cell for cell in layer.cell_construction_datas
            if cell.tree_node_data.construction_data.kind is not TileKind.STARTER
            or layer.world_hex_position + cell.local_hex_position == pad
        )
        layers.append(replace(layer, cell_construction_datas=cells))
    return replace(course, layer_construction_data=tuple(layers))


# --- checks ----------------------------------------------------------------------

@dataclass(frozen=True)
class RouteCheck:
    alone: TrackVerdict
    in_place: TrackVerdict
    walks_own_tiles: bool          # in place, its marble enters exactly its own tiles
    terms: Mapping[str, float]     # piece_timing's terms for its route on the board

    @property
    def pieces(self) -> int:
        return int(coarse(Observation("", "", 0.0, self.terms)).terms[PIECE])

    @property
    def rail_cells(self) -> int:
        return int(self.terms.get(RAIL_CELL, 0))


@dataclass(frozen=True)
class BoardCheck:
    board: RaceBoard
    course: Course
    whole: TrackVerdict
    routes: tuple[RouteCheck, ...]
    spacing: int
    inventory_errors: tuple[str, ...]  # rule names, against PRO_VERTICAL_STARTER_SET
    other_errors: tuple[str, ...]
    pads: tuple[str, ...]              # as the trail reader lays the board out
    goals: tuple[tuple[int, int], ...]

    @property
    def ok(self) -> bool:
        return (
            self.spacing >= SPACING
            and not self.other_errors
            and all(r.alone.status is TrackStatus.VALID for r in self.routes)
            and all(r.in_place.status is TrackStatus.VALID and r.walks_own_tiles
                    for r in self.routes)
        )


def check_route(board: Course, route: Route) -> RouteCheck:
    alone = check_course(course_of(route, plate_offsets=STANDARD_SQUARE))
    pad = route.tiles[0][1]
    in_place = with_one_pad(board, pad)
    verdict = check_course(in_place)
    walked = walk_routes(in_place)
    marbles = [] if isinstance(walked, str) else walked
    own = [c for _, c, _ in route.tiles]
    walks_own = len(marbles) == 1 and [t.world_pos for t in marbles[0].tiles] == own
    terms = route_terms(in_place, marbles[0]) if walks_own else {}
    return RouteCheck(alone, verdict, walks_own, terms)


def check_board(board: RaceBoard) -> BoardCheck:
    course = board_course(board)
    errors = [v for v in validate(course, PRO_VERTICAL_STARTER_SET) if v.severity is Severity.ERROR]
    layout = trail_layout(course)
    return BoardCheck(
        board,
        course,
        check_course(course),
        tuple(check_route(course, r.route) for r in board.routes),
        min(spacing(a.route, b.route) for a, b in combinations(board.routes, 2)),
        tuple(sorted({v.rule.name for v in errors if v.rule in INVENTORY_RULES})),
        tuple(sorted({v.rule.name for v in errors if v.rule not in INVENTORY_RULES})),
        tuple(name for name, _ in layout.pads),
        layout.goals,
    )


# --- predicted times -------------------------------------------------------------

@dataclass(frozen=True)
class Timing:
    """The fits a prediction comes from, and each route's own time where it ran alone."""

    coarse: Fit
    by_kind: Fit
    loo_coarse_rms: float
    loo_by_kind_rms: float
    loo_mean_rms: float
    solo: Mapping[str, tuple[float, str]]  # share code -> (seconds from the tap, run folder)


def timing(screens: Path = SCREENS) -> Timing:
    """piece_timing's fits over the runs on disk, refitted now."""
    obs = collect(screens).observations
    simple = [coarse(o) for o in obs]
    cols = [BASE, PIECE, RAIL_CELL]
    kind_cols = columns_for(obs)
    loo_c = leave_one_course_out(simple, cols)
    loo_k = leave_one_course_out(obs, kind_cols)
    return Timing(
        fit(simple, cols),
        fit(obs, kind_cols),
        rms([e.actual - e.predicted for e in loo_c if e.predicted is not None]),
        rms([e.actual - e.predicted for e in loo_k if e.predicted is not None]),
        rms([e.actual - e.mean_of_others for e in loo_c]),
        {o.code: (o.duration, o.label) for o in obs},
    )


def predicted(check: RouteCheck, model: Fit) -> float | None:
    """`model`'s time for this route from its piece count and rail cells on the board."""
    return model.predict(coarse(Observation("", "", 0.0, check.terms)).terms)


def spread(values: Sequence[float | None]) -> float | None:
    known = [v for v in values if v is not None]
    return round(max(known) - min(known), 3) if len(known) == len(values) else None


# --- output ----------------------------------------------------------------------

def _r(x: float | None) -> float | None:
    return None if x is None else round(x, 2)


def row(check: BoardCheck, t: Timing, data: bytes) -> dict[str, object]:
    board = check.board
    routes = []
    for rr, rc in zip(board.routes, check.routes, strict=True):
        solo = t.solo.get(rr.solo.code) if rr.solo else None
        twin = t.solo.get(rr.twin) if rr.twin else None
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
            "predicted_s": _r(predicted(rc, t.coarse)),
            "predicted_by_kind_s": _r(t.by_kind.predict(rc.terms)),
            "solo_code": rr.solo.code if rr.solo else None,
            "solo_s": _r(solo[0]) if solo else None,
            "solo_run": solo[1] if solo else None,
            "twin_code": rr.twin,
            "twin_solo_s": _r(twin[0]) if twin else None,
        })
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
        "predicted_spread_s": spread([r["predicted_s"] for r in routes]),
        "predicted_by_kind_spread_s": spread([r["predicted_by_kind_s"] for r in routes]),
        "solo_spread_s": spread([r["solo_s"] for r in routes]),
        "routes": routes,
    }


def model_doc(t: Timing) -> dict[str, object]:
    c = t.coarse
    return {
        "source": "scripts/piece_timing.py, refitted from the runs on disk when this ran",
        "coarse": {
            "terms": "base + time per piece + time per rail cell",
            "estimate_s": {k: round(v, 3) for k, v in c.estimate.items()},
            "stderr_s": {k: round(v, 3) for k, v in c.stderr.items()},
            "runs": c.runs,
            "residual_rms_s": _r(c.rms),
            "leave_one_out_rms_s": _r(t.loo_coarse_rms),
        },
        "by_kind": {
            "estimate_s": {k: round(v, 3) for k, v in t.by_kind.estimate.items()},
            "runs": t.by_kind.runs,
            "leave_one_out_rms_s": _r(t.loo_by_kind_rms),
        },
        "guessing_the_mean_rms_s": _r(t.loo_mean_rms),
    }


def known_codes(manifest: Path) -> dict[str, str]:
    """sha256 -> share code, from an earlier run's manifest, so a rerun never re-uploads."""
    if not manifest.is_file():
        return {}
    rows = json.loads(manifest.read_text()).get("rows", [])
    return {r["sha256"]: r["code"] for r in rows if "code" in r and "sha256" in r}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--upload", action="store_true", help="upload every board that passes")
    parser.add_argument("--screens", type=Path, default=SCREENS)
    args = parser.parse_args(argv)

    t = timing(args.screens)
    print(f"coarse fit over {t.coarse.runs} runs: " + ", ".join(
        f"{k} {v:.2f} +- {t.coarse.stderr.get(k, float('nan')):.2f} s"
        for k, v in t.coarse.estimate.items())
        + f"; leave-one-out rms {t.loo_coarse_rms:.2f} s (by kind {t.loo_by_kind_rms:.2f}, "
          f"the mean {t.loo_mean_rms:.2f})")
    out_dir = args.screens / "race"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "race.json"
    known = known_codes(out)
    rows = []
    failed = []
    for board in BOARDS:
        check = check_board(board)
        data = serialize_course(check.course)
        r = row(check, t, data)
        bad = [] if check.ok else ["checks"]
        limit = r["predicted_spread_s"]
        if board.kind is BoardKind.RACE and (limit is None or limit > RACE_SPREAD_S):
            bad.append(f"predicted spread {limit} > {RACE_SPREAD_S}")
        print(f"\n{board.name} ({board.kind.value}): {len(data)} B, sha256 {r['sha256'][:12]}, "
              f"spacing {check.spacing}, whole board {check.whole.status.value} "
              f"({check.whole.reason})")
        for route in r["routes"]:  # type: ignore[union-attr]
            print(f"  {route['name']:<11} {' '.join(route['kinds']):<34} rail cells "
                  f"{route['rail_cells']}  alone {route['checker_alone']}, in place "
                  f"{route['checker_in_place']}  predicted {route['predicted_s']} s "
                  f"(by kind {route['predicted_by_kind_s']}), solo {route['solo_s']}, "
                  f"twin {route['twin_solo_s']}")
        print(f"  spread: predicted {r['predicted_spread_s']} s, by kind "
              f"{r['predicted_by_kind_spread_s']}, solo {r['solo_spread_s']}; validator: "
              f"inventory {r['validator_inventory_errors']}, other {r['validator_other_errors']}")
        if bad:
            failed.append(f"{board.name}: {', '.join(bad)}")
            continue
        (out_dir / str(r["file"])).write_bytes(data)
        if r["sha256"] in known:
            r["code"] = known[str(r["sha256"])]
        elif args.upload:
            from traxgen.uploader import upload_course_with_retry

            r["code"], _attempts = upload_course_with_retry(data)
        if "code" in r:
            print(f"  code: {r['code']}")
        rows.append(r)
    out.write_text(json.dumps({"task": "s58-t9", "model": model_doc(t), "rows": rows}, indent=2)
                   + "\n")
    print(f"\nmanifest: {out}")
    for line in failed:
        print(f"FAILED {line}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
