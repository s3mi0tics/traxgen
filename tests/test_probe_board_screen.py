# Path: traxgen/tests/test_probe_board_screen.py
"""The calibration pair is well formed, and the fitter recovers a known screen map (s55-t49).

The fitter is tested on frames drawn here: a grey board, and the same board with a
dark disc at each basin's screen position under a known map. Recovering that map is
what it must do on a real render. One test reads the real standard-square frames
when they are on disk (gitignored, so it skips in a fresh clone).
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import scripts.probe_board_screen as probe
from scripts.probe_board_screen import (
    MIN_PAIRING_MARGIN,
    MIN_SPACING,
    PRESETS,
    calibration_course,
    fit,
    fit_points,
    map_disagreement,
    pairing_margin,
    parse_plates,
)
from scripts.read_ring_board import Affine, apply
from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.graph import goal_rotation_for, placed_tiles
from traxgen.hex import HexVector
from traxgen.parser import parse_course
from traxgen.ring_board import STANDARD_SQUARE_SCREEN, hex_distance, is_buildable
from traxgen.serializer import serialize_course
from traxgen.types import TileKind

# A made-up map for a lone plate, framed larger than the square: what a closer camera would give.
LONE_SCREEN: Affine = ((-140.0, 30.0, 600.0), (-50.0, -90.0, 500.0))


def _frames(tmp_path: Path, affine: Affine, cells: list[HexVector]) -> tuple[Path, Path]:
    """A bare grey frame, and the same frame with a dark disc at each cell under `affine`."""
    bare = Image.new("RGB", (2400, 1080), (150, 150, 150))
    with_goals = bare.copy()
    draw = ImageDraw.Draw(with_goals)
    for cell in cells:
        x, y = apply(affine, cell)
        draw.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(40, 60, 90))
    a, b = tmp_path / "with.png", tmp_path / "bare.png"
    with_goals.save(a)
    bare.save(b)
    return a, b


@pytest.mark.parametrize("preset", sorted(PRESETS))
def test_calibration_course_is_well_formed(preset: str) -> None:
    cal = calibration_course(PRESETS[preset])
    cells = list(cal.cells)
    assert len(set(cells)) == len(cells) == probe.CALIBRATION_CELLS
    assert all(is_buildable(cal.plates, c) for c in [*cells, cal.anchor])
    assert min(hex_distance(a, b) for a in cells for b in cells if a != b) >= MIN_SPACING
    assert min(hex_distance(cal.anchor, c) for c in cells) >= 2
    assert pairing_margin(cells) >= MIN_PAIRING_MARGIN

    with_tiles = list(placed_tiles(parse_course(serialize_course(cal.with_goals))))
    bare_tiles = list(placed_tiles(parse_course(serialize_course(cal.bare))))
    assert sorted(
        (t.world_pos.y, t.world_pos.x) for t in with_tiles if t.kind == TileKind.GOAL_BASIN
    ) == sorted((c.y, c.x) for c in cells)
    assert [(t.kind, t.world_pos) for t in bare_tiles] == [(TileKind.STARTER, cal.anchor)]
    assert {(t.kind, t.world_pos) for t in with_tiles} >= {(TileKind.STARTER, cal.anchor)}
    assert len(with_tiles) == len(cells) + 1


def test_pairing_margin_catches_a_symmetric_set() -> None:
    # A parallelogram maps onto itself by an affine half-turn, so a wrong pairing fits exactly.
    square = [HexVector(0, 0), HexVector(0, 2), HexVector(2, 0), HexVector(2, 2)]
    assert pairing_margin(square) < 1e-6


def test_parse_plates_takes_presets_and_coordinates() -> None:
    assert parse_plates("lone") == (HexVector(0, 0),)
    assert parse_plates("0,0;5,0") == (HexVector(0, 0), HexVector(5, 0))


def test_fit_recovers_the_standard_square_map(tmp_path: Path) -> None:
    cells = list(calibration_course(PRESETS["square"]).cells)
    with_png, bare_png = _frames(tmp_path, STANDARD_SQUARE_SCREEN, cells)
    result = fit(with_png, bare_png, cells)
    # One basin sits under the toolbar, outside the board crop: it is unmatched, not mismatched.
    assert len(result.unmatched) == 1
    assert result.rms < 2.0
    assert map_disagreement(result.affine, STANDARD_SQUARE_SCREEN, cells) < 3.0


def test_fit_recovers_another_map_with_basins_hidden(tmp_path: Path) -> None:
    cells = list(calibration_course(PRESETS["lone"]).cells)
    drawn = cells[:5]  # two basins not drawn, as if under the toolbar
    with_png, bare_png = _frames(tmp_path, LONE_SCREEN, drawn)
    result = fit(with_png, bare_png, cells)
    assert set(result.unmatched) == set(cells[5:])
    assert map_disagreement(result.affine, LONE_SCREEN, cells) < 3.0


def test_fit_points_drop_removes_an_outlier() -> None:
    cells = list(calibration_course(PRESETS["pair"]).cells)
    found = [apply(STANDARD_SQUARE_SCREEN, c) for c in cells]
    found[2] = (found[2][0] + 40, found[2][1])  # a half-hidden piece's centre, dragged
    loose = fit_points(cells, found)
    tight = fit_points(cells, found, drop=1)
    assert loose.rms > 5
    assert tight.rms < 0.01
    assert cells[2] in tight.unmatched


def test_fit_points_refuses_too_few_groups() -> None:
    cells = list(calibration_course(PRESETS["pair"]).cells)
    with pytest.raises(ValueError, match="needs 4"):
        fit_points(cells, [apply(STANDARD_SQUARE_SCREEN, c) for c in cells[:3]])


def test_build_writes_both_courses_and_a_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(probe, "OUT_DIR", tmp_path)
    assert probe.main(["build", "--plates", "pair", "--build-only"]) == 0
    manifest = json.loads((tmp_path / "pair.json").read_text())
    assert manifest["plates"] == [[0, 0], [5, 0]]
    assert (tmp_path / "pair.course").stat().st_size == manifest["with_goals"]["bytes"]
    assert (tmp_path / "pair-bare.course").stat().st_size == manifest["bare"]["bytes"]
    assert "code" not in manifest["bare"]


def test_fit_cli_prints_the_map(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setattr(probe, "OUT_DIR", tmp_path)
    probe.main(["build", "--plates", "lone", "--build-only"])
    capsys.readouterr()
    cells = [HexVector(*c) for c in json.loads((tmp_path / "lone.json").read_text())["cells"]]
    for name in ("w", "b"):
        (tmp_path / name).mkdir()
    with_png, bare_png = _frames(tmp_path, LONE_SCREEN, cells)
    with_png.rename(tmp_path / "w" / "before.png")
    bare_png.rename(tmp_path / "b" / "before.png")
    assert probe.main(["fit", "lone", str(tmp_path / "w"), str(tmp_path / "b")]) == 0
    out = capsys.readouterr().out
    assert out.startswith("map: ((-139.9")  # LONE_SCREEN's -140, to a fraction of a pixel
    assert f"over {len(cells)} of {len(cells)} cells" in out


# A worktree has no screenshots; TRAXGEN_SCREENSHOT_DIR points this test at the main checkout's.
SHOTS = Path(os.environ.get("TRAXGEN_SCREENSHOT_DIR", DEFAULT_SCREENSHOT_DIR))
FRAMES = SHOTS / "finish_frames"
RING = SHOTS / "ring_board" / "CURVE.json"
REAL = (FRAMES / "TKLKNFJGT3" / "before.png", FRAMES / "5H5NQ7HT7D" / "run_1" / "before.png")


@pytest.mark.skipif(
    not (RING.exists() and all(p.exists() for p in REAL)), reason="frames not on disk"
)
def test_fit_reproduces_standard_square_screen_from_real_frames() -> None:
    # The curve ring board with its goals against the goal-less board's run_1 (the top-level
    # 5H5NQ7HT7D/before.png is the build tutorial, #68). One group per ring; the ring half
    # under the toolbar drags the fit, so it is dropped, as read_ring_board does.
    cells = [HexVector(*r["centre"]) for r in json.loads(RING.read_text())["rings"]]
    result = fit(*REAL, cells, gap=8, drop=1)
    assert result.rms < 2.0
    assert map_disagreement(result.affine, STANDARD_SQUARE_SCREEN, cells) < 1.0
    assert all(math.isfinite(v) for row in result.affine for v in row)


def test_goal_rail_calibration_uses_one_ring_rotation_on_the_same_cells() -> None:
    # s55-t62: the rail square is the basin square's control, so it must differ only in the
    # goal piece: same cells, same anchor, every rail at the ring boards' side-4 rotation.
    basins = calibration_course(PRESETS["square"])
    rails = calibration_course(PRESETS["square"], goal_kind=TileKind.GOAL_RAIL)
    assert rails.cells == basins.cells and rails.anchor == basins.anchor
    assert probe.RAIL_ROTATION == goal_rotation_for(probe.RAIL_SIDE) == 5
    tiles = list(placed_tiles(parse_course(serialize_course(rails.with_goals))))
    goal_tiles = [t for t in tiles if t.kind == TileKind.GOAL_RAIL]
    assert sorted((t.world_pos.y, t.world_pos.x) for t in goal_tiles) == sorted(
        (c.y, c.x) for c in rails.cells
    )
    assert {t.hex_rotation for t in goal_tiles} == {probe.RAIL_ROTATION}
    assert not any(t.kind == TileKind.GOAL_BASIN for t in tiles)
    assert serialize_course(rails.bare) != serialize_course(basins.bare)  # titles differ
    with pytest.raises(ValueError, match="goal kind"):
        calibration_course(PRESETS["lone"], goal_kind=TileKind.CURVE)


def test_build_goal_rail_writes_a_rail_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(probe, "OUT_DIR", tmp_path)
    assert (
        probe.main(["build", "--plates", "square", "--goal-kind", "GOAL_RAIL", "--build-only"]) == 0
    )
    manifest = json.loads((tmp_path / "square-rail.json").read_text())
    assert manifest["goal_kind"] == "GOAL_RAIL"
    assert manifest["goal_rotation"] == probe.RAIL_ROTATION
    assert (tmp_path / "square-rail.course").exists()
    assert (tmp_path / "square-rail-bare.course").exists()
    basin = probe.main(["build", "--plates", "square", "--build-only"])
    assert basin == 0
    assert json.loads((tmp_path / "square.json").read_text())["goal_kind"] == "GOAL_BASIN"
