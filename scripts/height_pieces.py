"""Courses that measure SPIRAL, DROP, CATCH, THREE_ENTRANCE_FUNNEL and CANNON (s55-t26).

    uv run python -m scripts.height_pieces             # build and write, no upload
    uv run python -m scripts.height_pieces --upload    # also upload each test
    uv run python -m scripts.height_pieces --judge     # read each test's newest saved run

Built by the s55 read-only height research from the corpus. Each test is one course
on the standard square. Tests with a vertical drop use one
transparent level (LARGE_LAYER, radius 2) at 6 small stackers (layer_height 2.16, the
corpus' commonest level height, 174 of 1,633 levels), on 3 vertical pillars at the
level-local corner triple (-2,2),(0,-2),(2,0) (1,055 of 1,633 levels; every pillar in
the corpus is vertical and stands on an empty base cell). Structure copied from
corpus course 3N9MHGYLBD (set-only: level 1002 at 4.68 holding STARTER, SPIRAL, DROP,
each with a CATCH on the base directly below). The level id 1000 follows #5 (non-base
retainers count up from 1000).

Port facts used (corpus, this session): DROP in by side 2; SPIRAL in by 2 or 5; FUNNEL
in by 0, 2, 4; each drops into a CATCH in the same world cell 5-8 small below; CATCH
out by side 2, at its own height; CANNON in 2, out 5 (D114), its side-5 rail rising.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass, replace
from pathlib import Path
from types import MappingProxyType

from scripts.probe_rails import PLATES, raised
from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.domain import (
    CellConstructionData,
    Course,
    LayerConstructionData,
    PillarConstructionData,
    RailConstructionData,
    RailConstructionExitIdentifier,
    TileTowerConstructionData,
    TileTowerTreeNodeData,
)
from traxgen.heights import LEVEL_RAISE
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.layout import build_course, owning_plate, world_placements
from traxgen.parser import parse_course
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.route_search import MIDDLE_TRACKS, _steps, basin_rotation
from traxgen.serializer import serialize_course
from traxgen.track_graph import check_course
from traxgen.types import LayerKind, RailKind
from traxgen.types import TileKind as K
from traxgen.validator import validate

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "height_pieces"

LEVEL_ID = 1000
LEVEL_LAYER_SMALL = 6                 # the level LAYER's layer_height, in small stackers
LEVEL_HEIGHT = LEVEL_LAYER_SMALL * 0.36  # 2.16
# Where the level's TILES stand: one higher than the layer (D128, s55-t61).
LEVEL_TILE_SMALL = LEVEL_LAYER_SMALL + LEVEL_RAISE  # 7
PILLARS = ((-2, 2), (0, -2), (2, 0))  # level-local corners NE, W, SE (directions 1, 3, 5)
LEVEL_CELLS = {(y, x) for y in range(-2, 3) for x in range(-2, 3) if abs(y + x) <= 2}
PORT_Y = 0.27
E, NE, NW, W, SW, SE = range(6)

Off = tuple[int, int]


def off(*dirs: int) -> Off:
    c = HexVector(0, 0)
    for d in dirs:
        c = c.neighbor(d)
    return (c.y, c.x)


@dataclass(frozen=True)
class Test:
    name: str
    # (kind, offset from level centre, rotation, small stackers)
    base: tuple[tuple[K, Off, int, int], ...]
    # tiles on the level (offset = level-local)
    level: tuple[tuple[K, Off, int], ...] = ()
    # (a, a_on_level, b, b_on_level, world direction a -> b)
    rails: tuple[tuple[Off, bool, Off, bool, int], ...] = ()
    rule: str = ""
    declared: str = "any"

    @property
    def uses_level(self) -> bool:
        return bool(self.level)


def rot_for(side: int, world_dir: int) -> int:
    """Rotation that puts piece side `side` on world side `world_dir`."""
    return (world_dir - side) % 6


def starter_rot(port_world: int) -> int:
    return next(r for r in range(6) if (port_world - r) % 6 in (0, 2, 4))


# Where a vertical piece sits: level corner D = 2*E (not a pillar corner); the CATCH
# under it exits E, to a GOAL_BASIN one cell further E, off the level's footprint.
D = off(E, E)
CATCH_OUT = rot_for(2, E)                    # CATCH out by side 2, facing E
BASIN = (off(E, E, E), basin_rotation(E))


def drop_into_catch(kind: K, side: int, feed: str, fall: int = 0) -> Test:
    """`kind` on the level at D entered by piece side `side`; CATCH below on the base; basin."""
    catch = (K.CATCH, D, CATCH_OUT, 0)
    goal = (K.GOAL_BASIN, BASIN[0], BASIN[1], 0)
    if feed == "adjacent":
        # Feeder on the level, one cell from D toward the level centre (world W of D).
        feeder_dir = W
        piece = (kind, D, rot_for(side, feeder_dir))
        pad = (K.STARTER, off(E), starter_rot(E), )
        return Test(f"{kind.name.lower()}_side{side}_adjacent", (catch, goal),
                    (pad, piece), (), f"{kind.name} in by {side} from a level STARTER beside it")
    # Rail-fed: a base STARTER raised to the level LAYER's height plus `fall`, two cells
    # NE of D (off the level), joined by a short STRAIGHT rail to D's NE side.
    #
    # The names were written (s55-t26, t28) when a level's tiles were thought to stand at
    # the layer's height. They stand LEVEL_RAISE higher (D128, s55-t61), so the rail
    # really falls `fall - LEVEL_RAISE`: `*_rail` RISES 1, `*_rail_fall1` is flat (falls
    # 0), `*_rail_fall2` falls 1. The names and the rule text stay as they are, because
    # they key data already on disk: `screenshots/height_pieces/cases.json` rows and
    # `.course` files, `tests/test_track_graph.py`'s HEIGHT_LIVE, and the labelled level
    # runs `tests/test_trail.py` reads (s57-t10).
    piece = (kind, D, rot_for(side, NE))
    pad_cell = off(E, E, NE, NE)
    pad = (K.STARTER, pad_cell, starter_rot(SW), LEVEL_LAYER_SMALL + fall)
    suffix = f"_fall{fall}" if fall else ""
    return Test(f"{kind.name.lower()}_side{side}_rail{suffix}", (catch, goal, pad), (piece,),
                ((pad_cell, False, D, True, SW),),
                f"{kind.name} in by {side} from a flat 2-cell rail at the level's height",
                "finished")


def catch_from_beside(catch_side: int) -> Test:
    """Raised STARTER -> raised CURVE whose way out faces a ground CATCH by `catch_side`."""
    # Pad at (0,0) raised 6, curve E of it raised 6, travelling E into the curve.
    rot_c, leave = next(_steps(MIDDLE_TRACKS[K.CURVE], E))
    curve = off(E)
    cc = HexVector(*curve).neighbor(leave)
    catch_cell = (cc.y, cc.x)
    came_from = (leave + 3) % 6                      # world side of the catch facing the curve
    crot = rot_for(catch_side, came_from)
    out = (2 + crot) % 6
    gc = cc.neighbor(out)
    tiles = ((K.STARTER, (0, 0), starter_rot(E), 6), (K.CURVE, curve, rot_c, 6),
             (K.CATCH, catch_cell, crot, 0), (K.GOAL_BASIN, (gc.y, gc.x), basin_rotation(out), 0))
    return Test(f"catch_side{catch_side}_from_raised_curve", tiles,
                rule=f"CATCH fed from an adjacent tile 6 higher by side {catch_side}, out by 2")


def cannon_up(rise: int, length: int) -> Test:
    """STARTER -> CANNON (in 2) -> side-5 STRAIGHT rail rising `rise` over `length` -> basin."""
    cannon = off(E)
    crot = rot_for(2, W)                 # side 2 faces the pad (W of the cannon)
    out = (5 + crot) % 6
    goal = HexVector(*cannon)
    for _ in range(length):
        goal = goal.neighbor(out)
    tiles = ((K.STARTER, (0, 0), starter_rot(E), 0), (K.CANNON, cannon, crot, 0),
             (K.GOAL_BASIN, (goal.y, goal.x), basin_rotation(out), rise))
    return Test(f"cannon_rail_up{rise}_len{length}", tiles,
                rails=((cannon, False, (goal.y, goal.x), False, out),),
                rule=f"CANNON out by 5 up a rail rising {rise} over {length} cells",
                declared="finished" if rise == 0 else "any")


TESTS: tuple[Test, ...] = (
    drop_into_catch(K.DROP, 2, "adjacent"),
    drop_into_catch(K.DROP, 2, "rail"),
    drop_into_catch(K.SPIRAL, 2, "adjacent"),
    drop_into_catch(K.SPIRAL, 5, "rail"),
    drop_into_catch(K.THREE_ENTRANCE_FUNNEL, 2, "adjacent"),
    drop_into_catch(K.THREE_ENTRANCE_FUNNEL, 4, "adjacent"),
    drop_into_catch(K.THREE_ENTRANCE_FUNNEL, 0, "rail"),
    catch_from_beside(5),
    catch_from_beside(3),
    cannon_up(6, 3),
    cannon_up(0, 2),
    # #41 (s55-t28): the flat rail-fed tests bounced back; the same with the pad 1 and 2
    # higher, as the corpus' rails into level pieces fall.
    *(drop_into_catch(kind, side, "rail", fall)
      for fall in (1, 2)
      for kind, side in ((K.DROP, 2), (K.SPIRAL, 5), (K.THREE_ENTRANCE_FUNNEL, 0))),
)


def rail_cells(t: Test, centre: HexVector) -> list[HexVector]:
    """The cells each rail steps through in its direction, its far end included. A rail
    whose far end is not on that line (a BERNOULLI rail turns) raises ValueError."""
    out = []
    for a, _, b, _, d in t.rails:
        c, end = centre + HexVector(*a), centre + HexVector(*b)
        for _ in range(c.distance_to(end)):
            c = c.neighbor(d)
            out.append(c)
        if c != end:
            raise ValueError(f"{t.name}: the rail {a} -> {b} is not a straight line in "
                             f"direction {d}")
    return out


def base_cells(t: Test, centre: HexVector) -> list[HexVector]:
    cells = [centre + HexVector(*o) for _, o, _, _ in t.base] + rail_cells(t, centre)
    if t.uses_level:
        cells += [centre + HexVector(*p) for p in PILLARS]
        cells += [centre + HexVector(*o) for o in LEVEL_CELLS]  # keep the level over buildable base
    return cells


def place(t: Test) -> HexVector:
    pads = sorted({p + HexVector(y, x) for p in PLATES for y in range(-6, 1) for x in range(6)},
                  key=lambda c: (c.y, c.x))
    for centre in pads:
        if all(is_buildable(PLATES, c) and not under_toolbar(c) for c in base_cells(t, centre)):
            return centre
    raise LookupError(f"no room for {t.name}")


def build(t: Test):
    centre = place(t)
    tiles = [(k, centre + HexVector(*o), r) for k, o, r, _ in t.base]
    heights = {centre + HexVector(*o): h for _, o, _, h in t.base if h}
    course = raised(build_course(plate_world_positions=PLATES,
                                 tiles=world_placements(PLATES, tiles), title=f"traxgen-{t.name}"),
                    heights)
    layers = list(course.layer_construction_data)
    pillars = []
    if t.uses_level:
        cells = tuple(
            CellConstructionData(HexVector(*o), TileTowerTreeNodeData(
                0, TileTowerConstructionData(kind=k, height_in_small_stacker=0, hex_rotation=r)))
            for k, o, r in t.level)
        layers.append(LayerConstructionData(LEVEL_ID, LayerKind.LARGE_LAYER, LEVEL_HEIGHT,
                                            centre, cells))
        for p in PILLARS:
            idx, local = owning_plate(PLATES, centre + HexVector(*p))
            pillars.append(PillarConstructionData(layers[idx].layer_id, local, LEVEL_ID,
                                                  HexVector(*p)))

    def end(o: Off, on_level: bool, world_dir: int) -> RailConstructionExitIdentifier:
        if on_level:
            ret, local = LEVEL_ID, HexVector(*o)
        else:
            idx, local = owning_plate(PLATES, centre + HexVector(*o))
            ret = layers[idx].layer_id
        return RailConstructionExitIdentifier(ret, local, (2 - world_dir) % 6, PORT_Y)

    rails = tuple(RailConstructionData(end(a, al, d), end(b, bl, (d + 3) % 6), RailKind.STRAIGHT)
                  for a, al, b, bl, d in t.rails)
    return centre, replace(course, layer_construction_data=tuple(layers),
                           rail_construction_data=rails, pillar_construction_data=tuple(pillars))


# For the app, never the table: the funnel is not in Colby's set.
GENEROUS = replace(
    PRO_VERTICAL_STARTER_SET,
    name="height pieces (app only)",
    tiles=MappingProxyType({
        **PRO_VERTICAL_STARTER_SET.tiles, K.SPIRAL: 4, K.DROP: 4, K.CATCH: 6,
        K.THREE_ENTRANCE_FUNNEL: 4, K.CANNON: 4, K.GOAL_BASIN: 4, K.STARTER: 4,
        K.STACKER: 60, K.STACKER_SMALL: 20,
    }),
)


def judge_run(course: Course, run: Path) -> tuple[bool | None, str]:
    """The verdict on one saved run, and the words `--judge` prints for it.

    A board with a level is read from its course, as a played course is (`trail.read_run`,
    s59-t74): the CATCH is a second origin, a trail ending in the drop piece's column is
    handed on, and a goal the camera cannot see is no verdict. By pads and basins alone
    the three labelled misses read finished (s59-t46): a bounced trail ends at the drop
    piece, which is drawn inside the basin's reach.

    A board with no level keeps the pads-and-basins reading: finished when the launch
    pad's trail ends in the GOAL_BASIN, None when no trail. The reader refuses a CATCH fed
    from beside, so the two `catch_*` boards have no other reading.
    """
    from PIL import Image

    from traxgen.heights import tile_heights
    from traxgen.trail import LEVEL_RADIUS, read, read_run

    meta = json.loads((run / "frames.json").read_text())
    if "error" in meta or not meta.get("frames"):
        return None, f"no trail (no run ({meta.get('error', 'no frames')}))"
    frames = int(meta["frames"])
    placement = f"placement {placement_of(meta)}"
    if any(layer.layer_kind in LEVEL_RADIUS for layer in course.layer_construction_data):
        shots = [(run / f"after_{i:02d}.png").read_bytes() for i in range(frames)]
        reading = read_run((run / "before.png").read_bytes(), shots, course)
        where = "; ".join(f"{e.pad} {e.distance_px}px from {e.goal}"
                          for e in reading.ends if e.end is not None) or "no trail"
        word = {None: "unread", True: "finished", False: "not finished"}[reading.finished]
        return reading.finished, f"{word} ({placement}, {reading.reason}; {where})"
    found = list(tile_heights(course))
    pads = [(f"pad {c[0]},{c[1]}", c) for k, c, _ in found if k is K.STARTER]
    goals = [c for k, c, _ in found if k is K.GOAL_BASIN]
    heights = [(c, h) for k, c, h in found if k in (K.STARTER, K.GOAL_BASIN) and h]
    ends = read(Image.open(run / "before.png"),
                Image.open(run / f"after_{frames - 1:02d}.png"), pads, goals, heights,
                basins=goals)
    seen = [e for e in ends if e.end is not None]
    where = "; ".join(f"{e.distance_px}px from {e.goal}" for e in seen) or "no trail"
    if not seen:
        return None, f"no trail ({placement}, {where})"
    finished = all(e.in_goal for e in seen)
    return finished, f"{'finished' if finished else 'not finished'} ({placement}, {where})"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true")
    parser.add_argument("--judge", action="store_true")
    args = parser.parse_args(argv)
    manifest = OUT_DIR / "cases.json"
    if args.judge:
        from scripts.probe_trail_cases import newest_run
        from traxgen.parser import parse_course as parse

        for row in json.loads(manifest.read_text()):
            data = (OUT_DIR / row["file"]).read_bytes()
            run = newest_run(Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames" / str(row.get("code")))
            if run is None:
                print(f"{row['name']} {row.get('code')}: no saved run")
                continue
            _, said = judge_run(parse(data), run)
            print(f"{row['name']} {row['code']}: {said}; declared {row['declared']}")
        return 0
    known = {r["sha256"]: r["code"] for r in (json.loads(manifest.read_text())
             if manifest.exists() else []) if r.get("code")}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for t in TESTS:
        centre, course = build(t)
        data = serialize_course(course)
        again = parse_course(data)
        assert serialize_course(again) == data, "round trip changed bytes"
        errors = [f"{v.rule.name}: {v.message}" for v in validate(again, GENEROUS)
                  if v.severity.name == "ERROR"]
        sha = hashlib.sha256(data).hexdigest()
        row = {"name": t.name, "file": f"{t.name}.course", "sha256": sha, "rule": t.rule,
               "declared": t.declared, "checker": check_course(again).status.name,
               "centre": [centre.y, centre.x], "errors": errors}
        if sha in known:
            row["code"] = known[sha]
        elif args.upload and not errors:
            from traxgen.uploader import upload_course_with_retry

            row["code"], _attempts = upload_course_with_retry(data)
        (OUT_DIR / row["file"]).write_bytes(data)
        rows.append(row)
        print(f"{t.name}: {len(data)} B sha256 {sha[:12]} checker {row['checker']} "
              f"errors {errors or 'none'} {row.get('code', '')}")
    manifest.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"manifest: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
