"""What the app's STRAIGHT rail limit measures (#39, s58-t21).

    uv run python -m scripts.probe_rail_limit             # known rails, each candidate, the fit
    uv run python -m scripts.probe_rail_limit --corpus    # also every corpus rail
    uv run python -m scripts.probe_rail_limit --board     # write the test board, no upload
    uv run python -m scripts.probe_rail_limit --board --upload
    uv run python -m scripts.probe_rail_limit --judge     # read each test from its newest run

Two live facts disagree under the validator's rule (a height difference of at
most 5, 7 or 8 small stackers for a rail 2, 3 or 4 cells long). Rails one or
two past it are not drawn (s55-t11, t19), and `EC5F4HNDRB`'s rails 5 and 14,
each dropping 22 over 2 cells against a limit of 5, are (s58-t15).

The candidate that fits both is a length, not a height. A STRAIGHT rail has
three lengths. The app draws one wherever the straight-line distance between
its two ports matches one of them. Ports sit on facing cell edges, so a rail
whose ends are `n` cells apart spans `n - 1` cells flat. With a cell CELL small
stackers across, a short, medium and long rail are about 1, 2 and 3 cells long,
plus STRETCH. That one rule gives the limits 5, 7 and 8 at a rail's own span,
and it also lets a medium rail hang between cells 2 apart when the drop is 21
or 22, and a long one when it is 34 or 35, or 27 or 28 over 3 cells. The
corpus' 14 far-past rails drop 21, 22 or 34 over 2 cells and 27 or 28 over 3.

`--board` writes boards of launch pads, each with one STRAIGHT rail to a goal
basin, at drops where the candidates disagree. With no rail drawn the pad has
no connection and loads no marble, so a trail from a pad means its rail was
drawn. Each test's prediction under every candidate is in the manifest before
any run. The boards hold more stackers, pads and basins than Colby's set:
they are for the app, never the table (each test alone fits his set's 20
stackers and 9 small ones). Output: screenshots/rail_limit/.

Path: traxgen/scripts/probe_rail_limit.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass, replace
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

# The length rule's parameters, in small stackers. CELL is a cell's width,
# centre to centre; a rail of kind k (1 short, 2 medium, 3 long) fits a port
# distance from k * CELL - COMPRESS to k * CELL + STRETCH. Every value in the
# fitted region (`region`) predicts the same for every known rail; these are
# its middle at CELL 12.
CELL = 12.0
STRETCH = 1.08
COMPRESS = 0.0
SPANS = (1, 2, 3)  # short, medium, long: cells spanned flat, port to port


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


def by_length(rail: Rail) -> bool:
    """Drawn when the port distance fits a short, medium or long rail (CELL, STRETCH)."""
    _, off = nearest_span(rail)
    return -COMPRESS - 0.01 <= off <= STRETCH + 0.01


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
    "length": by_length,
    "provenance": by_provenance,
    "pieces": by_pieces,
    "gap": by_gap,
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
# s58-t15: EC5F4HNDRB's before-play frame differs from CZOMTA9ZEM's (the same bytes minus
# these two rails) only along these two rails.
EC5_DRAWN = (5, 14)


def known_rails(corpus: Path = CORPUS) -> list[Known]:
    """Every STRAIGHT rail with a live outcome this probe can rebuild. EC5F4HNDRB's two come
    from the corpus file and are left out when it is absent."""
    from scripts.probe_corpus_rails import repro_course
    from scripts.rail_board import build_boards

    out: list[Known] = []
    for name, placed, course in build_boards():
        evidence = "s55-t19" if name.startswith("plus_one") else "s55-t11"
        for (index, rail), (test, _) in zip(rails_of(course, False), placed, strict=True):
            drawn = test.name not in RAIL_BOARD_NOT_DRAWN
            out.append(Known(f"{RAIL_BOARD_CODES[name]} {test.name}", index, rail, drawn, evidence))
    for drop, code in REPRO_CODES.items():
        for index, rail in rails_of(repro_course(drop), False):
            out.append(Known(code, index, rail, True, "s55-t52"))
    path = corpus / "EC5F4HNDRB.course"
    if path.exists():
        from traxgen.parser import parse_course

        rails = dict(rails_of(parse_course(path.read_bytes()), True))
        for index in EC5_DRAWN:
            out.append(Known("EC5F4HNDRB", index, rails[index], True, "s58-t15"))
    return out


# --- fitting the length rule -------------------------------------------------------

@dataclass(frozen=True)
class Bounds:
    """At one CELL, the STRETCH and COMPRESS the observations allow: each at least its low
    value (a drawn rail needs it) and below its high value (an undrawn rail forbids it)."""

    cell: float
    stretch: tuple[float, float]
    compress: tuple[float, float]

    def feasible(self, tight: bool = True) -> bool:
        """Some STRETCH and COMPRESS fit; `tight` also asks COMPRESS to be at most STRETCH.
        No undrawn rail sits just short of a rail length, so only that bounds COMPRESS."""
        loose = self.stretch[0] < self.stretch[1] and self.compress[0] < self.compress[1]
        return loose and (not tight or self.compress[0] < self.stretch[1])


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
    observations: Sequence[tuple[Rail, bool]], low: float = 10.0, high: float = 14.0,
    step: float = 0.001, tight: bool = True,
) -> list[Bounds]:
    """Every CELL on a grid at which some STRETCH and COMPRESS fit every observation."""
    cells = (low + i * step for i in range(round((high - low) / step) + 1))
    return [b for b in (bounds(c, observations) for c in cells) if b.feasible(tight)]


# --- the corpus --------------------------------------------------------------------

def corpus_rails(root: Path = CORPUS) -> list[tuple[str, int, Rail]]:
    """Every STRAIGHT rail the validator reads in the corpus, by course and index."""
    from scripts.probe_corpus_rails import load_corpus

    return [(code, i, r) for code, c in load_corpus(root) for i, r in rails_of(c, True)]


def drawable_drops(cells: int, top: int = 60) -> list[int]:
    """The whole-stacker drops the length rule draws for a rail `cells` apart."""
    def rail(d: int) -> Rail:
        flat = End(TileKind.CURVE, "baseplate", 0.0)
        return Rail(cells, replace(flat, height=float(d)), flat, False)

    return [d for d in range(top + 1) if by_length(rail(d))]


# --- the board ---------------------------------------------------------------------

# (cells, drop): pad above basin, direction E. Why each is here:
TESTS: tuple[tuple[int, int], ...] = (
    (2, 5), (2, 6),  # controls: every candidate draws the first and none the second
    (2, 21), (2, 22), (3, 27), (3, 28),  # length: medium over 2 cells, long over 3; height: no
    (2, 34), (2, 35),  # length: a long rail over 2 cells
    (2, 20), (3, 26),  # length's lower edge (COMPRESS): the fit cannot say
    (2, 23), (2, 28), (3, 31), (4, 24),  # gap draws these; length does not
    (2, 4),  # the second board's control: every candidate draws it
)
BOARD = "rail_limit"


def board_set():
    """The rail board's app-only set, with stackers for drops up to 35."""
    from scripts.rail_board import BOARD_SET

    return replace(BOARD_SET, name="rail limit board (app only)", tiles=MappingProxyType({
        **BOARD_SET.tiles, TileKind.STACKER: 400, TileKind.STACKER_SMALL: 40,
    }))


def build_boards() -> list[tuple[str, list, Course]]:
    """The tests packed onto standard squares, rail_board's way."""
    from scripts.rail_board import build_board, pack

    boards = pack([(cells, drop, 0) for cells, drop in TESTS], BOARD)
    return [(placed[0][0].board, placed, build_board(placed[0][0].board, placed))
            for placed in boards]


def predictions(rail: Rail) -> dict[str, bool]:
    return {name: rule(rail) for name, rule in CANDIDATES.items()}


def length_edge(rail: Rail, fit: Sequence[Bounds]) -> bool:
    """Does the length rule's verdict on `rail` change anywhere in the (tight) fitted region?"""
    verdicts = set()
    for b in fit:
        _, off = nearest_span(rail, b.cell)
        top = b.stretch[1] - 1e-6
        for s in (b.stretch[0], top):
            for e in (b.compress[0], min(b.compress[1] - 1e-6, top)):
                verdicts.add(-e <= off <= s)
    return len(verdicts) > 1


def manifest_rows(
    fit: Sequence[Bounds], known_codes: dict[str, str] | None = None,
    upload: Callable[[bytes], str] | None = None,
) -> list[dict[str, object]]:
    from scripts.rail_board import line
    from traxgen.serializer import serialize_course

    rows = []
    for name, placed, course in build_boards():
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
                "off_by": round(off, 3), "length_at_edge": length_edge(rail, fit),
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
    "A trail from a pad means its rail was drawn: with no rail the pad has no valid "
    "connection and loads no marble (s55-t11). Look at the before-play frame for any pad "
    "with no trail before calling its rail not drawn (s55-t19's miss case). `length_at_edge` "
    "marks tests whose length verdict the fit cannot settle; their outcome narrows COMPRESS."
)


def write_board(
    out_dir: Path = OUT_DIR, upload: Callable[[bytes], str] | None = None,
    corpus: Path = CORPUS,
) -> Path:
    """Write each board's course and `boards.json`; with `upload`, a code per new sha256.
    The length rule's edges come from the live rails plus, when the corpus is here, its
    far-past rails, which the app's editor placed."""
    from traxgen.serializer import serialize_course

    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "boards.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    known = {r["sha256"]: r["code"] for r in old.get("boards", []) if r.get("code")}
    observed = [(k.rail, k.drawn) for k in known_rails(corpus)]
    if corpus.exists():
        observed += [(r, True) for *_, r in corpus_rails(corpus) if not by_height(r)]
    fit = region(observed, step=0.01)  # tight
    for name, _, course in build_boards():
        (out_dir / f"{name}.course").write_bytes(serialize_course(course))
    path.write_text(json.dumps({
        "reading": READING,
        "length_rule": {"cell": CELL, "stretch": STRETCH, "compress": COMPRESS,
                        "fitted_cell": [round(fit[0].cell, 3), round(fit[-1].cell, 3)],
                        "fitted_on": len(observed)},
        "boards": manifest_rows(fit, known, upload),
    }, indent=2) + "\n")
    return path


def judge(manifest: dict, frames_root: Path, out_dir: Path = OUT_DIR) -> list[str]:
    """One line per test: a trail from its pad or none, against each candidate."""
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
        ends = read(before, last, layout.pads, layout.goals, layout.heights)
        out.append(f"{row['name']} {code} [{run.name}]")
        for test in row["tests"]:
            pad = test["pad"]
            drawn = any(e.end is not None for e in ends if e.pad == f"pad {pad[0]},{pad[1]}")
            right = [n for n, p in test["predicts_drawn"].items() if p is drawn]
            out.append(f"  {test['name']}: {'trail' if drawn else 'no trail'}; "
                       f"right: {', '.join(right) or 'none'}")
    return out


# --- the report --------------------------------------------------------------------

def describe(k: Known) -> str:
    r = k.rail
    hi, lo = (r.a, r.b) if r.a.height >= r.b.height else (r.b, r.a)
    span, off = nearest_span(r)
    calls = " ".join(f"{n}={'Y' if p else 'n'}" for n, p in predictions(r).items())
    return (f"{k.source:22} rail {k.index:2} {k.evidence}: {r.cells} cells, "
            f"{hi.kind.name} on {hi.support} {hi.height:.0f} -> {lo.kind.name} on {lo.support} "
            f"{lo.height:.0f}, drop {r.drop:.0f} (limit {r.limit}); port length "
            f"{r.length():.2f} = rail {span} {off:+.2f}; live {'drawn' if k.drawn else 'NOT'}; "
            f"{calls}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--corpus", action="store_true", help="also read every corpus rail")
    parser.add_argument("--board", action="store_true", help="write the test boards")
    parser.add_argument("--upload", action="store_true", help="with --board: upload new boards")
    parser.add_argument("--judge", action="store_true", help="read each test's newest run")
    args = parser.parse_args(argv)

    if args.judge:
        manifest = json.loads((OUT_DIR / "boards.json").read_text())
        for text in judge(manifest, Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"):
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

    known = known_rails()
    for k in known:
        print(describe(k))
    print("\nright, of", len(known), "known rails:")
    for name, rule in CANDIDATES.items():
        wrong = [f"{k.source} rail {k.index}" for k in known if rule(k.rail) is not k.drawn]
        print(f"  {name:10} {len(known) - len(wrong):3}  wrong: {wrong or 'none'}")
    observed = [(k.rail, k.drawn) for k in known]
    if args.corpus:
        rails = corpus_rails()
        past = [(c, i, r) for c, i, r in rails if not by_height(r)]
        print(f"\ncorpus: {len(rails)} STRAIGHT rails read, {len(past)} past the height limit")
        for name, rule in CANDIDATES.items():
            print(f"  {name:10} calls {sum(not rule(r) for _, _, r in rails)} not drawn")
        print("  past the limit, by (cells, drop):",
              dict(sorted(Counter((r.cells, round(r.drop)) for _, _, r in past).items())))
        observed += [(r, True) for _, _, r in past]  # app-saved: the editor placed them
    print(f"\nthe length rule over {len(observed)} observations:")
    for tight in (True, False):
        fit = region(observed, tight=tight)
        say = "COMPRESS at most STRETCH" if tight else "any COMPRESS"
        print(f"  {say}: fits at CELL {fit[0].cell:.3f} to {fit[-1].cell:.3f} (grid 10 to 14)")
    b = bounds(CELL, observed)
    print(f"  at CELL {CELL}: STRETCH from {b.stretch[0]:.3f} to below {b.stretch[1]:.3f}, "
          f"COMPRESS from {b.compress[0]:.3f} to below {b.compress[1]:.3f}")
    for n in (2, 3, 4):
        print(f"  {n} cells apart, drawn at drops {drawable_drops(n)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
