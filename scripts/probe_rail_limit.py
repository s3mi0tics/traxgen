"""What the app's STRAIGHT rail limit measures (#39, s58-t21, s58-t47).

    uv run python -m scripts.probe_rail_limit             # known rails, each candidate, the fit
    uv run python -m scripts.probe_rail_limit --corpus    # also every corpus rail
    uv run python -m scripts.probe_rail_limit --board     # write the edge board, no upload
    uv run python -m scripts.probe_rail_limit --board --upload
    uv run python -m scripts.probe_rail_limit --judge     # read each board's newest run

Two live facts disagree under the validator's rule (a height difference of at
most 5, 7 or 8 small stackers for a rail 2, 3 or 4 cells long). Rails one or
two past it are not drawn (s55-t11, t19), and `EC5F4HNDRB`'s rails 5 and 14,
each dropping 22 over 2 cells against a limit of 5, are (s58-t15).

The candidate that fits both is a length, not a height. A STRAIGHT rail has
three lengths. The app draws one wherever the straight-line distance between
its two ports matches one of them. Ports sit on facing cell edges, so a rail
whose ends are `n` cells apart spans `n - 1` cells flat. With a cell CELL small
stackers across, a short, medium and long rail are about 1, 2 and 3 cells long,
from COMPRESS shorter to STRETCH longer.

s58-t21's boards (s58-t29, t43) measured 15 more rails. The app draws drops 21,
22 and 35 over 2 cells and 28 over 3, and not 34 over 2 or 27 over 3. So no rule
that only caps the drop, or the slope, at a given cell distance can fit: each
has a drawn rail above an undrawn one (`drawn_above_undrawn`). s58-t21's point,
CELL 12, misses 27 and 34, which sit just above a long rail there. The live
rails alone pin the length rule to CELL 12.075 to 12.647, with COMPRESS rising
from 0 to about 0.9 along it (`region`). Over every whole drop at 2 to 4 cells,
the region disagrees with itself at only (2, 36) and (3, 29): not drawn below
CELL 12.33, drawn above 12.39. `--board` writes the edge board that plays them,
beside repeats of the rails that bound the region.

Each board holds launch pads, each with one STRAIGHT rail to a goal basin. With
no rail drawn the pad has no connection and loads no marble, so a pad that
loses its marble had its rail drawn. Each test's prediction under every
candidate is in the manifest before any run. The boards hold more stackers,
pads and basins than Colby's set: they are for the app, never the table (each
test alone fits his set's 20 stackers and 9 small ones). Output:
screenshots/rail_limit/.

Path: traxgen/scripts/probe_rail_limit.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from types import MappingProxyType

from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.domain import Course, RailConstructionExitIdentifier
from traxgen.heights import SMALL_HEIGHT, TOWER_SMALL, TOWERS, node_heights
from traxgen.plates import BASEPLATE_LAYER_KINDS
from traxgen.types import RailKind, TileKind

CORPUS = Path.home() / "Claude/Projects/traxgen-corpus/raw"
OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "rail_limit"
PORT_GROUND_Y = 0.27  # a ground port, above its piece's base
LIMITS: dict[int, int] = {2: 5, 3: 7, 4: 8}  # the validator's RAIL_DROP_LIMIT, by cells apart
SPANS = (1, 2, 3)  # short, medium, long: cells spanned flat, port to port
EPS = 1e-6  # float noise: a vertical cannon's port puts a rail at 20.9999998
CELL = 12.0  # s58-t21's cell width in small stackers; `Rail.length`'s default


@dataclass(frozen=True)
class End:
    """One rail end: the tile it meets, what that tile stands on, and the port's height."""

    kind: TileKind
    support: str  # "baseplate", "level" or "tower"
    height: float  # small stackers above the baseplate, port included


@dataclass(frozen=True)
class Rail:
    """One STRAIGHT rail with both ends resolved the validator's way."""

    cells: int  # hex distance between the two end cells
    a: End
    b: End
    app_saved: bool  # saved by the app (a corpus course), not written by traxgen

    @property
    def drop(self) -> float:
        return abs(self.a.height - self.b.height)

    @property
    def limit(self) -> int | None:
        return LIMITS.get(self.cells)

    def length(self, cell: float = CELL) -> float:
        """Port to port, in small stackers: the flat span is `cells - 1` cells."""
        return math.hypot((self.cells - 1) * cell, self.drop)


def nearest_span(rail: Rail, cell: float = CELL) -> tuple[int, float]:
    """The rail kind (1, 2, 3) whose flat length is nearest the rail's, and the rail's
    length minus it (positive: longer)."""
    length = rail.length(cell)
    span = min(SPANS, key=lambda k: abs(length - k * cell))
    return span, length - span * cell


# --- the candidates --------------------------------------------------------------

def by_height(rail: Rail) -> bool:
    """The validator's rule: the ends differ by at most 5, 7 or 8 for 2, 3 or 4 cells."""
    return rail.limit is not None and rail.drop <= rail.limit + 0.01


@dataclass(frozen=True)
class LengthRule:
    """Drawn when the port distance fits a short, medium or long rail: from k * cell -
    compress to k * cell + stretch, for k = 1, 2, 3."""

    cell: float
    stretch: float
    compress: float = 0.0

    def __call__(self, rail: Rail) -> bool:
        _, off = nearest_span(rail, self.cell)
        return -self.compress - EPS <= off <= self.stretch + EPS


# s58-t21's point, fitted before tonight's boards. Wrong on (3, 27) and (2, 34).
LENGTH_T21 = LengthRule(cell=CELL, stretch=1.08)
# s58-t47: one point from each end of the region the live rails allow. The ends agree on
# every whole drop at 2 to 4 cells except (2, 36) and (3, 29). LOW is s58-t21's point with
# CELL moved; HIGH needs a third number, a rail a little short fitting too.
LENGTH_LOW = LengthRule(cell=12.1, stretch=1.08)
LENGTH_HIGH = LengthRule(cell=12.5, stretch=1.01, compress=0.63)


def by_provenance(rail: Rail) -> bool:
    """The height rule binds only files traxgen writes; the app draws its own saves as saved."""
    return rail.app_saved or by_height(rail)


ENDPOINTS = frozenset({TileKind.STARTER, TileKind.GOAL_BASIN, TileKind.GOAL_RAIL})


def by_pieces(rail: Rail) -> bool:
    """The height rule binds only rails touching a launch pad or a goal; the corpus' far-past
    rails all join curves, crosses, cannons and junctions."""
    return by_height(rail) or not {rail.a.kind, rail.b.kind} & ENDPOINTS


FAR_GAP = 16  # the smallest excess among the corpus' far-past rails (s55-t71, s57-t9)


def by_gap(rail: Rail) -> bool:
    """Fitted to the corpus alone: drawn within the limit, or 16 or more past it."""
    return by_height(rail) or (
        rail.limit is not None and rail.drop - rail.limit >= FAR_GAP - 0.01
    )


CANDIDATES: MappingProxyType[str, Callable[[Rail], bool]] = MappingProxyType({
    "height": by_height,
    "length": LENGTH_T21,
    "length_low": LENGTH_LOW,
    "length_high": LENGTH_HIGH,
    "provenance": by_provenance,
    "pieces": by_pieces,
    "gap": by_gap,
})
# How many numbers each candidate fits to the rails. height's 5, 7 and 8 are the
# manual's; provenance and pieces fit a class of rails, not a number.
FITTED = MappingProxyType({
    "height": 0, "length": 2, "length_low": 2, "length_high": 3,
    "provenance": 0, "pieces": 0, "gap": 1,
})


# --- reading rails out of a course -------------------------------------------------

def end_index(course: Course) -> dict[tuple[int, int, int], tuple[TileKind, str, int]]:
    """(retainer, local y, local x) -> (tile kind, support, tile height), for the ends the
    validator reads (`validator._rail_end_heights`): one-tile layer cells and tower tops."""
    found: dict[tuple[int, int, int], tuple[TileKind, str, int]] = {}
    on_layer: dict[tuple[int, int, int], list] = {}
    for n in node_heights(course):
        local = n.cell.local_hex_position
        on_layer.setdefault((n.layer.layer_id, local.y, local.x), []).append(n)
        data = n.node.construction_data
        if data.kind in TOWERS and data.retainer_id is not None and len(n.node.children) == 1:
            child = n.node.children[0].construction_data
            found[(data.retainer_id, 0, 0)] = (
                child.kind, "tower", n.height + TOWER_SMALL + child.height_in_small_stacker
            )
    for key, nodes in on_layer.items():
        if len(nodes) == 1:
            (n,) = nodes
            support = "baseplate" if n.layer.layer_kind in BASEPLATE_LAYER_KINDS else "level"
            found[key] = (n.kind, support, n.height)
    return found


def rails_of(course: Course, app_saved: bool) -> Iterator[tuple[int, Rail]]:
    """Every STRAIGHT rail the validator's RAIL_DROP_LIMIT reads, by its index."""
    from traxgen.validator import _resolve_retainer_world_positions

    retainers = _resolve_retainer_world_positions(course)
    ends = end_index(course)

    def end(e: RailConstructionExitIdentifier) -> End | None:
        local = e.cell_local_hex_pos
        hit = ends.get((e.retainer_id, local.y, local.x))
        if hit is None:
            return None
        kind, support, height = hit
        return End(kind, support, height + (e.exit_local_pos_y - PORT_GROUND_Y) / SMALL_HEIGHT)

    for index, rail in enumerate(course.rail_construction_data):
        if rail.rail_kind is not RailKind.STRAIGHT:
            continue
        a, b = rail.exit_1_identifier, rail.exit_2_identifier
        if a.retainer_id not in retainers or b.retainer_id not in retainers:
            continue
        wa = retainers[a.retainer_id] + a.cell_local_hex_pos
        wb = retainers[b.retainer_id] + b.cell_local_hex_pos
        ea, eb = end(a), end(b)
        if wa.distance_to(wb) not in LIMITS or ea is None or eb is None:
            continue
        yield index, Rail(wa.distance_to(wb), ea, eb, app_saved)


# --- the boards --------------------------------------------------------------------

@dataclass(frozen=True)
class Plan:
    """A set of tests, (cells, drop) with the pad above its basin, direction E, packed onto
    standard squares by `scripts.rail_board.pack` under one board name."""

    board: str
    tests: tuple[tuple[int, int], ...]
    manifest: str  # under OUT_DIR


# s58-t21: where length and height disagree, played by s58-t29 (5WJPCP7SHX, QUQF9P52HG).
T21_PLAN = Plan("rail_limit", (
    (2, 5), (2, 6),  # controls: every candidate draws the first and none the second
    (2, 21), (2, 22), (3, 27), (3, 28),  # length: medium over 2 cells, long over 3; height: no
    (2, 34), (2, 35),  # length: a long rail over 2 cells
    (2, 20), (3, 26),  # length's lower edge (COMPRESS): the fit could not say
    (2, 23), (2, 28), (3, 31), (4, 24),  # gap draws these; length does not
    (2, 4),  # the second board's control: every candidate draws it
), "boards.json")

# s58-t47: the two drops the fitted region splits on, beside repeats of the rails that
# bound it, each measured once so far.
EDGE_PLAN = Plan("rail_edge", (
    (2, 5),  # control: every candidate draws it
    (2, 36), (3, 29),  # the edges: drawn if CELL is above about 12.39, not below 12.33
    (3, 27),  # CELL's floor and COMPRESS's ceiling
    (2, 21),  # COMPRESS's floor
    (2, 34),  # s58-t29's other length miss
    (3, 28), (2, 35),  # the drawn neighbours: what a tall pad's drawn rail looks like here
), "edge_board.json")


def board_set():
    """The rail board's app-only set, with stackers for drops up to 36."""
    from scripts.rail_board import BOARD_SET

    return replace(BOARD_SET, name="rail limit board (app only)", tiles=MappingProxyType({
        **BOARD_SET.tiles, TileKind.STACKER: 400, TileKind.STACKER_SMALL: 40,
    }))


def build_boards(plan: Plan = EDGE_PLAN) -> list[tuple[str, list, Course]]:
    """The plan's tests packed onto standard squares, rail_board's way."""
    from scripts.rail_board import build_board, pack

    boards = pack([(cells, drop, 0) for cells, drop in plan.tests], plan.board)
    return [(placed[0][0].board, placed, build_board(placed[0][0].board, placed))
            for placed in boards]


# --- the rails with a live outcome -------------------------------------------------

@dataclass(frozen=True)
class Known:
    """A rail whose live outcome was seen: drawn, or not drawn."""

    source: str  # the share code played
    index: int  # the rail's index in that course
    rail: Rail
    drawn: bool
    evidence: str


# Rail boards (scripts.rail_board), by test name: s55-t11 played four boards, s55-t19 the
# fifth. Every test within its limit finished by trail; the rising one was drawn (a short
# trail on it); the others had no trail and no rail on screen.
RAIL_BOARD_NOT_DRAWN = frozenset({"L2d7dir0", "L3d9dir0", "L2d6dir0", "L3d8dir0", "L4d9dir0"})
RAIL_BOARD_CODES = MappingProxyType({
    "lengths1": "5H4CGGT7HI", "lengths2": "L4WY6HNPG3", "directions1": "YDKAQDKQ4J",
    "negatives1": "IIXUX5QEWB", "plus_one1": "YHWJHU98OG",
})
# s55-t52: a pad 12 up, a short rail onto a basin on a level at 2.16 (drop 5 with D128's
# raise) finished, and its control a drop lower too.
REPRO_CODES = MappingProxyType({6: "38OYU2XAEC", 5: "PZXTMLLHVZ"})
# s58-t29 played T21_PLAN's boards once each. The drawn rails' marbles left trails into
# their basins. s58-t43 read (3, 27) and (2, 34) by eye and from their pads, and s58-t47
# counted the second board's pads the same way: 0 changed pixels at all six test pads and
# basins in all 12 frames, while its control's pad and basin changed in every frame.
T21_CODES = MappingProxyType({"rail_limit1": "5WJPCP7SHX", "rail_limit2": "QUQF9P52HG"})
T21_DRAWN = frozenset({(2, 5), (2, 21), (2, 22), (3, 28), (2, 35), (2, 4)})
# s58-t15: EC5F4HNDRB's before-play frame differs from CZOMTA9ZEM's (the same bytes minus
# these two rails) only along these two rails.
EC5_DRAWN = (5, 14)


def known_rails(corpus: Path = CORPUS) -> list[Known]:
    """Every STRAIGHT rail with a live outcome this probe can rebuild. EC5F4HNDRB's two come
    from the corpus file and are left out when it is absent."""
    from scripts.probe_corpus_rails import repro_course
    from scripts.rail_board import build_boards as rail_boards

    out: list[Known] = []
    for name, placed, course in rail_boards():
        evidence = "s55-t19" if name.startswith("plus_one") else "s55-t11"
        for (index, rail), (test, _) in zip(rails_of(course, False), placed, strict=True):
            drawn = test.name not in RAIL_BOARD_NOT_DRAWN
            out.append(Known(f"{RAIL_BOARD_CODES[name]} {test.name}", index, rail, drawn, evidence))
    for drop, code in REPRO_CODES.items():
        for index, rail in rails_of(repro_course(drop), False):
            out.append(Known(code, index, rail, True, "s55-t52"))
    for name, placed, course in build_boards(T21_PLAN):
        for (index, rail), (test, _) in zip(rails_of(course, False), placed, strict=True):
            drawn = (test.length, test.drop) in T21_DRAWN
            out.append(Known(f"{T21_CODES[name]} {test.name}", index, rail, drawn, "s58-t29"))
    path = corpus / "EC5F4HNDRB.course"
    if path.exists():
        from traxgen.parser import parse_course

        rails = dict(rails_of(parse_course(path.read_bytes()), True))
        for index in EC5_DRAWN:
            out.append(Known("EC5F4HNDRB", index, rails[index], True, "s58-t15"))
    return out


def drawn_above_undrawn(known: Iterable[Known]) -> list[tuple[int, int, int]]:
    """(cells, undrawn drop, drawn drop) wherever the app drew a rail that drops more than
    one it did not draw, the same cells apart. Any rule that only caps the drop, or the
    slope, at a given cell distance is wrong on one rail of each."""
    seen = {(k.rail.cells, round(k.rail.drop), k.drawn) for k in known}
    return sorted({(n, d, e) for n, d, w in seen for m, e, v in seen
                   if n == m and not w and v and e > d})


# --- fitting the length rule -------------------------------------------------------

@dataclass(frozen=True)
class Bounds:
    """At one CELL, the STRETCH and COMPRESS the observations allow: each at least its low
    value (a drawn rail needs it) and below its high value (an undrawn rail forbids it)."""

    cell: float
    stretch: tuple[float, float]
    compress: tuple[float, float]

    def feasible(self) -> bool:
        return self.stretch[0] < self.stretch[1] and self.compress[0] < self.compress[1]


def bounds(cell: float, observations: Iterable[tuple[Rail, bool]]) -> Bounds:
    s_lo = e_lo = 0.0
    s_hi = e_hi = math.inf
    for rail, drawn in observations:
        _, off = nearest_span(rail, cell)
        match (drawn, off >= 0):
            case (True, True):
                s_lo = max(s_lo, off)
            case (True, False):
                e_lo = max(e_lo, -off)
            case (False, True):
                s_hi = min(s_hi, off)
            case (False, False):
                e_hi = min(e_hi, -off)
    return Bounds(cell, (s_lo, s_hi), (e_lo, e_hi))


def region(
    observations: Sequence[tuple[Rail, bool]], low: float = 11.0, high: float = 14.0,
    step: float = 0.001,
) -> list[Bounds]:
    """Every CELL on a grid at which some STRETCH and COMPRESS fit every observation."""
    cells = (low + i * step for i in range(round((high - low) / step) + 1))
    return [b for b in (bounds(c, observations) for c in cells) if b.feasible()]


def region_verdict(rail: Rail, fit: Sequence[Bounds]) -> dict[str, list[float]]:
    """The CELL range over which every fitting STRETCH and COMPRESS draws `rail`, and the
    range over which none does. A CELL where they disagree is in neither."""
    out: dict[str, list[float]] = {}
    for b in fit:
        _, off = nearest_span(rail, b.cell)
        top_e = min(b.compress[1], b.cell / 2) - EPS
        verdicts = {-e <= off <= s for s in (b.stretch[0], b.stretch[1] - EPS)
                    for e in (b.compress[0], top_e)}
        if len(verdicts) == 1:
            key = "drawn" if verdicts.pop() else "not_drawn"
            lo, hi = out.get(key, (b.cell, b.cell))
            out[key] = [min(lo, b.cell), max(hi, b.cell)]
    return {k: [round(v, 3) for v in r] for k, r in out.items()}


def flat_rail(cells: int, drop: float) -> Rail:
    """A rail from a curve `drop` above another, `cells` apart: what a table row needs."""
    low = End(TileKind.CURVE, "baseplate", 0.0)
    return Rail(cells, replace(low, height=float(drop)), low, False)


def drawable_drops(cells: int, rule: Callable[[Rail], bool] = LENGTH_T21,
                   top: int = 60) -> list[int]:
    """The whole-stacker drops `rule` draws for a rail `cells` apart."""
    return [d for d in range(top + 1) if rule(flat_rail(cells, d))]


def split_drops(fit: Sequence[Bounds], top: int = 60) -> list[tuple[int, int]]:
    """Every whole (cells, drop) the fitted region does not agree on: the edges to test."""
    return [(n, d) for n in LIMITS for d in range(top + 1)
            if len(region_verdict(flat_rail(n, d), fit)) != 1]


def live_fit(corpus: Path = CORPUS) -> tuple[list[Known], list[Bounds]]:
    known = known_rails(corpus)
    return known, region([(k.rail, k.drawn) for k in known])


# --- the corpus --------------------------------------------------------------------

def corpus_rails(root: Path = CORPUS) -> list[tuple[str, int, Rail]]:
    """Every STRAIGHT rail the validator reads in the corpus, by course and index."""
    from scripts.probe_corpus_rails import load_corpus

    return [(code, i, r) for code, c in load_corpus(root) for i, r in rails_of(c, True)]


# --- the manifest and the judge ----------------------------------------------------

def predictions(rail: Rail) -> dict[str, bool]:
    return {name: rule(rail) for name, rule in CANDIDATES.items()}


def manifest_rows(
    plan: Plan, fit: Sequence[Bounds], known_codes: dict[str, str] | None = None,
    upload: Callable[[bytes], str] | None = None,
) -> list[dict[str, object]]:
    from scripts.rail_board import line
    from traxgen.serializer import serialize_course

    rows = []
    for name, placed, course in build_boards(plan):
        data = serialize_course(course)
        sha = hashlib.sha256(data).hexdigest()
        tests = []
        for (index, rail), (test, pad) in zip(rails_of(course, False), placed, strict=True):
            goal = line(pad, test.direction, test.length)[-1]
            span, off = nearest_span(rail)
            tests.append({
                "name": test.name, "rail_index": index, "cells": test.length,
                "drop": test.drop, "pad": [pad.y, pad.x], "goal": [goal.y, goal.x],
                "port_length": round(rail.length(), 3), "nearest_rail": span,
                "off_by": round(off, 3), "length_region": region_verdict(rail, fit),
                "predicts_drawn": predictions(rail),
            })
        row: dict[str, object] = {"name": name, "file": f"{name}.course", "sha256": sha,
                                  "tests": tests}
        if known_codes and sha in known_codes:
            row["code"] = known_codes[sha]
        elif upload is not None:
            row["code"] = upload(data)
        rows.append(row)
    return rows


READING = (
    "A pad that loses its marble had its rail drawn: with no rail the pad has no valid "
    "connection and loads no marble (s55-t11). Read it from the pad head's changed pixels "
    "between before-play and the last frame, beside the trail: a tall pad can hide a drawn "
    "rail and its trail (s58-t43). `length_region` gives the CELL range over which the "
    "fitted length rule draws each test, and the range over which it does not; a test with "
    "both narrows CELL."
)


def write_board(
    plan: Plan = EDGE_PLAN, out_dir: Path = OUT_DIR,
    upload: Callable[[bytes], str] | None = None, corpus: Path = CORPUS,
) -> Path:
    """Write each board's course and the plan's manifest; with `upload`, a code per new
    sha256. The fit is the live rails' alone: the corpus' rails are not live evidence."""
    from traxgen.serializer import serialize_course

    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / plan.manifest
    old = json.loads(path.read_text()) if path.exists() else {}
    known_codes = {r["sha256"]: r["code"] for r in old.get("boards", []) if r.get("code")}
    known, fit = live_fit(corpus)
    for name, _, course in build_boards(plan):
        (out_dir / f"{name}.course").write_bytes(serialize_course(course))
    path.write_text(json.dumps({
        "reading": READING,
        "length_region": {"cell": [round(fit[0].cell, 3), round(fit[-1].cell, 3)],
                          "fitted_on": len(known)},
        "points": {name: asdict(rule) for name, rule in CANDIDATES.items()
                   if isinstance(rule, LengthRule)},
        "fitted_numbers": dict(FITTED),
        "boards": manifest_rows(plan, fit, known_codes, upload),
    }, indent=2) + "\n")
    return path


PAD_BOX = 45  # half-width in px of the box around a pad head (s58-t43)
CHANGED = 30  # grey levels past which a pixel counts as changed (s58-t43)
PAD_MOVED = 30  # changed pixels at a pad head past which its marble left


def pad_changed(before, last, pad: Sequence[int], height: int) -> int:
    """Pixels around the pad head that differ between before-play and the last frame. A
    marble that left stays gone, so a neighbour goal's passing sparkles do not count."""
    from PIL import ImageChops

    from traxgen.trail import screen_point

    x, y = screen_point((pad[0], pad[1]), height)
    box = (round(x - PAD_BOX), round(y - PAD_BOX), round(x + PAD_BOX), round(y + PAD_BOX))
    diff = ImageChops.difference(before.convert("RGB").crop(box), last.convert("RGB").crop(box))
    return sum(diff.convert("L").histogram()[CHANGED + 1:])


def judge(manifest: dict, frames_root: Path, out_dir: Path = OUT_DIR) -> list[str]:
    """One line per test: the trail and the pad head, and which candidates were right."""
    from PIL import Image

    from scripts.probe_trail_cases import newest_run
    from traxgen.parser import parse_course
    from traxgen.trail import read, trail_layout

    out = []
    for row in manifest["boards"]:
        code = row.get("code")
        data = (out_dir / row["file"]).read_bytes()
        run = newest_run(frames_root / str(code)) if code else None
        meta = json.loads((run / "frames.json").read_text()) if run else {}
        if run is None or "error" in meta or not meta.get("frames"):
            out.append(f"{row['name']} {code}: no run")
            continue
        layout = trail_layout(parse_course(data))
        before = Image.open(run / "before.png")
        last = Image.open(run / f"after_{int(meta['frames']) - 1:02d}.png")
        ends = read(before, last, layout.pads, layout.goals, layout.heights, basins=layout.basins)
        out.append(f"{row['name']} {code} [{run.name}]")
        for test in row["tests"]:
            pad = test["pad"]
            trail = any(e.end is not None for e in ends if e.pad == f"pad {pad[0]},{pad[1]}")
            moved = pad_changed(before, last, pad, test["drop"])
            drawn = trail or moved > PAD_MOVED
            right = [n for n, p in test["predicts_drawn"].items() if p is drawn]
            doubt = " (trail and pad disagree)" if trail is not (moved > PAD_MOVED) else ""
            out.append(f"  {test['name']}: {'drawn' if drawn else 'not drawn'}; "
                       f"{'trail' if trail else 'no trail'}, pad {moved} px{doubt}; "
                       f"right: {', '.join(right) or 'none'}")
    return out


# --- the report --------------------------------------------------------------------

def describe(k: Known) -> str:
    r = k.rail
    hi, lo = (r.a, r.b) if r.a.height >= r.b.height else (r.b, r.a)
    calls = " ".join(f"{n}={'Y' if p else 'n'}" for n, p in predictions(r).items())
    return (f"{k.source:22} rail {k.index:2} {k.evidence}: {r.cells} cells, "
            f"{hi.kind.name} on {hi.support} {hi.height:.0f} -> {lo.kind.name} on {lo.support} "
            f"{lo.height:.0f}, drop {r.drop:.0f}; live {'drawn' if k.drawn else 'NOT'}; {calls}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--corpus", action="store_true", help="also read every corpus rail")
    parser.add_argument("--board", action="store_true", help="write the edge board")
    parser.add_argument("--upload", action="store_true", help="with --board: upload new boards")
    parser.add_argument("--judge", action="store_true", help="read each board's newest run")
    args = parser.parse_args(argv)

    if args.judge:
        for plan in (T21_PLAN, EDGE_PLAN):
            path = OUT_DIR / plan.manifest
            if path.exists():
                for text in judge(json.loads(path.read_text()),
                                  Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"):
                    print(text)
        return 0
    if args.board:
        from traxgen.uploader import upload_course_with_retry

        def upload(data: bytes) -> str:
            return upload_course_with_retry(data)[0]

        path = write_board(upload=upload if args.upload else None)
        for row in json.loads(path.read_text())["boards"]:
            print(f"{row['name']}: {[t['name'] for t in row['tests']]} "
                  f"sha256 {str(row['sha256'])[:12]} {row.get('code', '')}")
        print(f"manifest: {path}")
        return 0

    known, fit = live_fit()
    for k in known:
        print(describe(k))
    print(f"\nright, of {len(known)} known rails (numbers fitted to the rails):")
    for name, rule in CANDIDATES.items():
        wrong = [f"{k.source} rail {k.index}" for k in known if rule(k.rail) is not k.drawn]
        print(f"  {name:11} {len(known) - len(wrong):3} ({FITTED[name]})  wrong: {wrong or 'none'}")
    print("\ndrawn above an undrawn drop, (cells, undrawn, drawn):", drawn_above_undrawn(known))
    print(f"\nthe length rule fits every known rail at CELL {fit[0].cell:.3f} to "
          f"{fit[-1].cell:.3f}")
    for b in [*fit[::100], fit[-1]]:
        print(f"  CELL {b.cell:.3f}: STRETCH {b.stretch[0]:.3f} to below {b.stretch[1]:.3f}, "
              f"COMPRESS {b.compress[0]:.3f} to below {b.compress[1]:.3f}")
    for n, d in split_drops(fit):
        print(f"  ({n}, {d}) splits the region: {region_verdict(flat_rail(n, d), fit)}")
    for name, rule in CANDIDATES.items():
        if isinstance(rule, LengthRule):
            print(f"  {name}: drawn at", {n: drawable_drops(n, rule) for n in LIMITS})
    if args.corpus:
        rails = corpus_rails()
        past = [(c, i, r) for c, i, r in rails if not by_height(r)]
        print(f"\ncorpus: {len(rails)} STRAIGHT rails read, {len(past)} past the height limit")
        print("  past the limit, by (cells, drop):",
              dict(sorted(Counter((r.cells, round(r.drop)) for _, _, r in past).items())))
        for name, rule in CANDIDATES.items():
            nots = [f"{c} {i} ({r.cells}, {r.drop:.0f})" for c, i, r in rails if not rule(r)]
            print(f"  {name:11} calls {len(nots)} not drawn"
                  + (f": {nots}" if 0 < len(nots) <= 4 else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
