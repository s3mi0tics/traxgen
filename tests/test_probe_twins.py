"""A course turned on the board is the same course; the pinned pairs and their night plan (s59-t55).

Path: traxgen/tests/test_probe_twins.py
"""

from __future__ import annotations

import hashlib
import io
import json
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st
from PIL import Image, ImageDraw

import scripts.probe_twins as pt
from scripts.night import ProbeRound, load_plan
from traxgen.android import PLACEMENT_KEY
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course, TileTowerConstructionData
from traxgen.graph import goal_rotation_for, placed_tiles
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.plates import BASEPLATE_LAYER_KINDS
from traxgen.ring_board import is_buildable, under_toolbar
from traxgen.route_search import Route, course_of, sample_routes, usable_cell
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import TrailUnreadableError, layout_and_hidden, read_run, screen_point
from traxgen.types import TileKind

PLAN = Path(pt.__file__).resolve().parent / "night_plans" / "s59-twins.json"
PAIRS = {pair.name: (b, pair) for b in pt.BOARDS for pair in b.pairs}
ALL = pytest.mark.parametrize("name", sorted(PAIRS))
PLATES = tuple(HexVector(y=y, x=x) for y, x in STANDARD_SQUARE)
cells = st.builds(HexVector, st.integers(-20, 20), st.integers(-20, 20))


def png(size: tuple[int, int] = (8, 8)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, (40, 140, 190)).save(buf, format="PNG")
    return buf.getvalue()


def flat(pad: HexVector) -> Course:
    """A launch pad on `pad` and a goal rail one step east of it."""
    return course_of(
        Route(((TileKind.STARTER, pad, 0),
               (TileKind.GOAL_RAIL, pad.neighbor(0), goal_rotation_for(0)))),
        plate_offsets=STANDARD_SQUARE,
    )


def with_tiles(
    course: Course, change: Callable[[TileTowerConstructionData], TileTowerConstructionData]
) -> Course:
    """`course` with every tile's construction data passed through `change`."""
    layers = []
    for layer in course.layer_construction_data:
        cells_ = [
            replace(c, tree_node_data=replace(
                c.tree_node_data, construction_data=change(c.tree_node_data.construction_data)))
            for c in layer.cell_construction_datas
        ]
        layers.append(replace(layer, cell_construction_datas=tuple(cells_)))
    return replace(course, layer_construction_data=tuple(layers))


def sorted_cells(course: Course) -> Course:
    """`course` with each layer's cells in one order: a turn keeps the cells, not their order."""
    return replace(course, layer_construction_data=tuple(
        replace(layer, cell_construction_datas=tuple(sorted(
            layer.cell_construction_datas,
            key=lambda c: (c.local_hex_position.y, c.local_hex_position.x))))
        for layer in course.layer_construction_data))


# --- the moves a course has ---------------------------------------------------------------


def test_every_move_lands_the_course_on_cells_the_search_builds_on() -> None:
    course = PAIRS["level_drop_cross@120"][1].original()
    usable = {c for c in pt.board_cells() if usable_cell(PLATES, c)}
    found = list(pt.moves(course))
    assert {t.steps for t in found} == set(range(6))
    assert pt.Turn(0, HexVector(0, 0)) not in found
    for turn in found:
        assert {turn.cell(c) for c in pt.course_cells(course)} <= usable
    assert len(found) == len(set(found))


def test_a_course_touches_its_tiles_pillars_level_and_the_cells_under_its_rails() -> None:
    level = PAIRS["level_drop_cross@120"][1].original()
    assert len(pt.course_cells(level)) == 19 + 2  # the plate's cells, and two ground tiles
    rails = PAIRS["rails_two_curves"][1].original()
    tiles = {t.world_pos for t in placed_tiles(rails)}
    assert tiles < pt.course_cells(rails) and len(pt.course_cells(rails) - tiles) == 3


def test_a_slide_alone_never_brings_a_hidden_goal_into_view_and_a_turn_does() -> None:
    twins = pt.visible_twins(PAIRS["bucket_E6YBPSFZ9B"][1].original())
    assert sorted(twins) == [2, 3, 4, 5]
    assert all(t.visible for t in twins.values())
    assert sorted(pt.visible_twins(PAIRS["flat_cross_switch"][1].original())) == list(range(6))


@given(st.integers(0, 5), cells, cells, cells, st.integers(0, 5))
def test_a_turn_is_rigid_and_sides_turn_with_cells(
    steps: int, shift: HexVector, a: HexVector, b: HexVector, side: int
) -> None:
    turn = pt.Turn(steps, shift)
    assert turn.cell(a).distance_to(turn.cell(b)) == a.distance_to(b)
    assert turn.cell(a.neighbor(side)) == turn.cell(a).neighbor(turn.side(side))
    assert turn.local(a.neighbor(side)) == turn.local(a).neighbor(turn.side(side))


def test_a_drop_piece_s_way_down_is_not_a_side_to_turn() -> None:
    assert pt.Turn(3, HexVector(0, 0)).side(pt.DOWN) == pt.DOWN


def test_the_set_holds_no_mirror_image_of_a_curve_or_a_catch() -> None:
    assert pt.chiral_kinds() == {
        TileKind.CURVE: None,
        TileKind.CATCH: None,
        TileKind.SWITCH_LEFT: TileKind.SWITCH_RIGHT,
        TileKind.SWITCH_RIGHT: TileKind.SWITCH_LEFT,
    }


# --- the pinned pairs --------------------------------------------------------------------


@ALL
def test_each_twin_builds_to_its_pinned_sha256_legal_and_in_view(name: str) -> None:
    _, pair = PAIRS[name]
    twin = pair.twin()
    assert twin.illegal == () and twin.unseen == () and twin.course is not None
    data = serialize_course(twin.course)
    assert hashlib.sha256(data).hexdigest() == pair.twin_sha256
    assert pt.parse_course(data) == twin.course
    assert twin.course.meta_data.title == (
        f"{pair.original().meta_data.title}-turn{60 * pair.steps}")


@ALL
def test_each_twin_is_its_original_to_the_checker_and_turns_back_into_it(name: str) -> None:
    _, pair = PAIRS[name]
    original, twin = pair.original(), pair.twin().course
    assert twin is not None
    assert pt.same_course(original, twin, pair.turn) == []
    assert check_course(twin).status is check_course(original).status
    undo = pt.Turn(-pair.steps % 6, HexVector(0, 0) - pair.turn.shift.rotate(-pair.steps))
    back = pt.turn_course(twin, undo, title=original.meta_data.title)
    assert sorted_cells(back) == sorted_cells(original)
    assert {(t.kind, t.world_pos) for t in placed_tiles(twin)} == {
        (t.kind, pair.turn.cell(t.world_pos)) for t in placed_tiles(original)}


@ALL
def test_the_goal_is_in_view_where_the_board_says_and_as_the_reader_says(name: str) -> None:
    """`hidden_goals` is `read_run`'s own goal-hidden mark, here on blank frames."""
    b, pair = PAIRS[name]
    original, twin = pair.original(), pair.twin().course
    assert twin is not None
    assert (pt.hidden_goals(original) is None) is b.replay
    assert pt.hidden_goals(twin) is None
    for course in (original, twin):
        hidden = pt.hidden_goals(course) is not None
        assert read_run(png(), [png()], course).goal_hidden is hidden


def test_each_known_ending_is_the_rules_ending_and_the_rules_pass_every_bucket_course() -> None:
    for b in pt.BOARDS:
        for pair in b.pairs:
            valid = check_course(pair.original()).status is TrackStatus.VALID
            assert valid is (pair.known is not False)
            assert (pair.known is None) is (b.name == "bucket")
    assert [len(b.pairs) for b in pt.BOARDS] == [5, 7, 12, 13]
    assert [p.steps for p in pt.board("controls-flat").pairs] == [1, 2, 3, 4, 5]
    assert [p.steps for p in pt.board("controls-level").pairs] == [2, 3, 2, 3, 2, 3, 4]
    assert {p.steps for b in pt.BOARDS if not b.replay for p in b.pairs} == {2}
    # Known misses: three height boards, and the one control that is a planted miss.
    assert [p.name for b in pt.BOARDS for p in b.pairs if p.known is False] == [
        "level_planted_miss@240", "drop_side2_rail", "spiral_side5_rail",
        "three_entrance_funnel_side0_rail"]


# --- the turn against the project's own builder --------------------------------------------


def turned_route(route: Route, turn: pt.Turn) -> Route:
    """`route` moved by `turn`, for `course_of` to build from scratch."""
    return Route(
        tuple((kind, turn.cell(cell), turn.side(r)) for kind, cell, r in route.tiles),
        tuple((i, turn.side(d), drop) for i, d, drop in route.rails),
        None if route.level is None else turn.cell(route.level),
        route.level_tiles,
    )


def same_build(a: Course, b: Course) -> bool:
    """Equal but for the order of cells in a layer and of pillars, which a turn does not keep."""
    def pillars(course: Course) -> list[tuple[int, int, int, int, int, int]]:
        return sorted((p.lower_layer_id, p.lower_cell_local_position.y,
                       p.lower_cell_local_position.x, p.upper_layer_id,
                       p.upper_cell_local_position.y, p.upper_cell_local_position.x)
                      for p in course.pillar_construction_data)

    return pillars(a) == pillars(b) and replace(
        sorted_cells(a), pillar_construction_data=()) == replace(
        sorted_cells(b), pillar_construction_data=())


def test_turning_a_built_course_is_building_the_turned_route() -> None:
    """`turn_course` on a finished course gives what `course_of` builds from the route
    with every cell, rotation and rail direction turned: flat routes and routes with
    rails at every angle, level routes at the angles that keep the level's corners
    (`course_of` always builds the NE, W and SE pillars)."""
    routes = sample_routes(
        PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2, n=12,
        rails=True, levels=True, seed=5)
    assert {"level" if r.level is not None else "rails" if r.rails else "flat"
            for r in routes} == {"flat", "rails", "level"}
    assert any(r.level is not None and r.rails for r in routes)  # a rail onto the level
    compared = 0
    for route in routes:
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        first: dict[int, pt.Turn] = {}
        for turn in pt.moves(course):
            first.setdefault(turn.steps, turn)
        for steps, turn in first.items():
            if route.level is not None and steps % 2:
                continue
            built_turned = course_of(turned_route(route, turn), plate_offsets=STANDARD_SQUARE)
            assert same_build(pt.turn_course(course, turn), built_turned)
            compared += 1
    assert compared >= 40


# --- a twin that is not the same course is caught ----------------------------------------


def built(name: str) -> tuple[Course, Course, pt.Turn]:
    pair = PAIRS[name][1]
    twin = pair.twin().course
    assert twin is not None
    return pair.original(), twin, pair.turn


def test_a_twin_with_one_rotation_left_unturned_is_not_the_same_course() -> None:
    original, twin, turn = built("flat_cross_switch")
    spoiled = with_tiles(twin, lambda d: replace(d, hex_rotation=(d.hex_rotation - 1) % 6)
                         if d.kind is TileKind.SWITCH_LEFT else d)
    assert pt.same_course(original, spoiled, turn) != []


def test_a_twin_whose_rail_sides_were_not_turned_is_not_the_same_course() -> None:
    original, twin, turn = built("rails_two_curves")
    assert twin.rail_construction_data
    spoiled = replace(twin, rail_construction_data=tuple(
        replace(r, exit_1_identifier=replace(
            r.exit_1_identifier, side_hex_rot=(r.exit_1_identifier.side_hex_rot + turn.steps) % 6))
        for r in twin.rail_construction_data))
    assert pt.same_course(original, spoiled, turn) != []


def test_a_twin_that_lost_a_height_is_not_the_same_course() -> None:
    original, twin, turn = built("rails_two_curves")
    assert any(d.construction_data.height_in_small_stacker
               for la in twin.layer_construction_data
               for d in (c.tree_node_data for c in la.cell_construction_datas))
    spoiled = with_tiles(twin, lambda d: replace(d, height_in_small_stacker=0))
    assert pt.same_course(original, spoiled, turn) != []


def test_a_level_turned_an_odd_number_of_steps_stands_on_its_other_three_corners() -> None:
    """Left where they were, a pillar would stand under the drop piece, which the checker
    refuses. Turned 120 degrees the level keeps its corners."""
    def tops(course: Course) -> set[tuple[int, int]]:
        return {(p.upper_cell_local_position.y, p.upper_cell_local_position.x)
                for p in course.pillar_construction_data}

    original, even, _ = built("level_drop_cross@120")
    _, odd, turn = built("level_drop_cross@180")
    assert tops(original) == tops(even) == {(-2, 2), (0, -2), (2, 0)}
    assert tops(odd) == {(2, -2), (0, 2), (-2, 0)}
    spoiled = replace(odd, pillar_construction_data=tuple(
        replace(p, upper_cell_local_position=p.upper_cell_local_position.rotate(3))
        for p in odd.pillar_construction_data))
    assert pt.same_course(original, spoiled, turn) != []


def test_a_level_moves_as_one_piece_and_baseplates_stay() -> None:
    original, twin, turn = built("level_drop_cross@180")
    for was, now in zip(original.layer_construction_data, twin.layer_construction_data,
                        strict=True):
        assert (was.layer_id, was.layer_kind, was.layer_height) == \
            (now.layer_id, now.layer_kind, now.layer_height)
        if was.layer_kind in BASEPLATE_LAYER_KINDS:
            assert now.world_hex_position == was.world_hex_position
        else:
            assert now.world_hex_position == turn.cell(was.world_hex_position)
            assert {c.local_hex_position for c in now.cell_construction_datas} == {
                c.local_hex_position.rotate(3) for c in was.cell_construction_datas}


# --- twins that are not legal, or not in view --------------------------------------------


HALF = pt.Turn(3, HexVector(y=2, x=-1))  # the half turn about the board's middle


def test_a_twin_on_an_uncompleted_half_hole_is_illegal() -> None:
    course = flat(HexVector(y=-6, x=4))
    assert check_course(course).status is TrackStatus.VALID
    twin = pt.twin_of(course, HALF)
    assert not twin.visible
    assert twin.illegal[0] == (
        "not buildable: (8, -5) is off the board or a half-hole no plate completes")
    assert HALF not in set(pt.moves(course))


def test_a_twin_drawn_under_the_toolbar_is_out_of_view() -> None:
    pad = next(c for c in sorted(pt.board_cells(), key=lambda c: (c.y, c.x))
               if all(is_buildable(PLATES, x) and not under_toolbar(x)
                      and is_buildable(PLATES, HALF.cell(x))
                      for x in (c, c.neighbor(0)))
               and under_toolbar(HALF.cell(c)))
    twin = pt.twin_of(flat(pad), HALF)
    assert twin.illegal == () and not twin.visible
    assert twin.unseen[0].startswith("toolbar: ")
    assert HALF not in set(pt.moves(flat(pad)))


def test_turning_a_visible_twin_back_hides_its_goal_again() -> None:
    pair = PAIRS["bucket_E6YBPSFZ9B"][1]
    undo = pt.Turn(-pair.steps % 6, HexVector(0, 0) - pair.turn.shift.rotate(-pair.steps))
    back = pt.twin_of(pair.twin().course, undo)
    assert back.illegal == () and not back.visible
    assert back.unseen == ("goal hidden: (0, 1) under a level's plate",)


def test_a_course_with_a_tile_off_its_plate_or_off_the_board_is_not_turned() -> None:
    course = flat(HexVector(y=-3, x=2))
    layer = course.layer_construction_data[0]
    off = replace(layer, cell_construction_datas=(
        replace(layer.cell_construction_datas[0], local_hex_position=HexVector(y=0, x=5)),))
    with pytest.raises(pt.TurnError, match="off plate"):
        pt.turn_course(replace(course, layer_construction_data=(
            off, *course.layer_construction_data[1:])), HALF)
    far = pt.twin_of(course, pt.Turn(0, HexVector(y=40, x=0)))
    assert far.course is None and far.illegal[0].startswith("cannot turn: ")


# --- counting, and the lower layer alone -------------------------------------------------


def test_the_tally_counts_hidden_goals_and_the_angles_that_bring_them_into_view() -> None:
    bucket = [(p.name, p.original()) for p in pt.board("bucket").pairs[:3]]
    seen = [(p.name, p.original()) for p in pt.board("controls-flat").pairs[:2]]
    t = pt.tally([*bucket, *seen])
    assert (t.read, t.unread) == (5, 0)
    assert t.hidden == {"under a level's plate": 3}
    assert t.with_twin == 3 and t.hidden_valid == 3 and not t.blocked and len(t.lines) == 3
    assert {d for d, _ in t.by_angle} >= {120, 180, 240} and 0 not in {d for d, _ in t.by_angle}
    report = pt.tally_report("x", t)
    assert report[1] == "  a visible twin at some angle: 3 of 3"
    assert report[2] == "  at 0 degrees: 0 of 3 (0 of 3 under a level's plate)"
    assert report[4] == "  at 120 degrees: 3 of 3 (3 of 3 under a level's plate)"
    assert report[8] == f"  the lower layer alone is a VALID course in view: {t.lower} of 3"
    assert t.lower == sum(pt.lower_in_view(course) for _, course in bucket)


def test_the_lower_layer_alone_is_the_ground_route_from_a_pad_where_the_catch_stood() -> None:
    original = PAIRS["bucket_E6YBPSFZ9B"][1].original()
    lower = pt.lower_course(original)
    assert lower is not None and not lower.pillar_construction_data
    catch = next(t for t in placed_tiles(original) if t.kind is TileKind.CATCH)
    pads = [t for t in placed_tiles(lower) if t.kind is TileKind.STARTER]
    assert [(t.world_pos, t.hex_rotation) for t in pads] == [
        (catch.world_pos, (2 + catch.hex_rotation) % 6)]
    ground = {(t.kind, t.world_pos) for t in placed_tiles(original)
              if t.layer_kind in BASEPLATE_LAYER_KINDS and t.kind is not TileKind.CATCH}
    assert {(t.kind, t.world_pos) for t in placed_tiles(lower)} - {
        (TileKind.STARTER, catch.world_pos)} == ground
    assert pt.lower_in_view(original)
    assert pt.lower_course(PAIRS["flat_cross_switch"][1].original()) is None


# --- the judge ---------------------------------------------------------------------------


def play(folder: Path, course: Course, reach: float) -> None:
    """A run on disk whose one trail runs from beside the pad `reach` of the way to the goal."""
    layout, _ = layout_and_hidden(course)
    sx, sy = screen_point(layout.pads[0][1])
    gx, gy = layout.goal_point(layout.goals[0])
    before = Image.new("RGB", (2400, 1080), (40, 140, 190))
    last = before.copy()
    ImageDraw.Draw(last).line(
        [(sx + 0.2 * (gx - sx), sy + 0.2 * (gy - sy)),
         (sx + reach * (gx - sx), sy + reach * (gy - sy))], fill=(230, 40, 140), width=5)
    folder.mkdir(parents=True)
    before.save(folder / "before.png")
    last.save(folder / "after_00.png")
    (folder / "frames.json").write_text(json.dumps(
        {"frames": 1, PLACEMENT_KEY: "active", "finish": "finished", "finish_sparkles": 9}))


@pytest.mark.parametrize(("twin_reach", "said"), [
    (1.0, "twin TWINCODE00: finished (1 of 1 trails end in a goal; burst finished, 9 sparkles "
          "[TWINCODE00]) -> SAME as the original"),
    (0.5, "twin TWINCODE00: missed (1 of 1 trails end outside a goal; burst finished, 9 "
          "sparkles [TWINCODE00]) -> DIFFERENT from the original"),
])
def test_the_judge_reads_a_replayed_original_beside_its_twin(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, twin_reach: float, said: str
) -> None:
    pair = replace(PAIRS["flat_switches_threeway"][1], twin_code="TWINCODE00")
    monkeypatch.setattr(pt, "BOARDS", (pt.TwinBoard("one", True, (pair,), "declared"),))
    play(tmp_path / pair.code, pair.original(), 1.0)
    play(tmp_path / "TWINCODE00", pair.twin().course, twin_reach)
    head, line = pt.judge("one", tmp_path)
    assert head == "one: declared"
    assert line.startswith(
        "flat_switches_threeway: original F5BOBXXB8A known finished (verified by trail, "
        "deliver 20261218-153247), replayed: finished (1 of 1 trails end in a goal;")
    assert line.endswith(said)


def test_the_judge_reads_a_bucket_twin_alone_and_says_what_was_never_seen() -> None:
    lines = pt.judge("bucket", Path("/nonexistent"))
    assert len(lines) == 13
    assert all("-> NO READING of the twin" in line for line in lines[1:])
    assert all("replayed" not in line for line in lines[1:])


@pytest.mark.parametrize(("known", "original", "twin", "said"), [
    (True, "finished", "finished", "SAME as the original"),
    (True, "finished", "missed", "DIFFERENT from the original"),
    (True, "finished", "refused", "NO READING of the twin"),
    (True, "finished", "cannot tell", "NO READING of the twin"),
    (True, "cannot tell", "finished", "VOID: the original did not read as it is known to"),
    (True, "no run", "missed", "VOID: the original did not read as it is known to"),
    (True, None, "missed", "DIFFERENT from the original"),
    (False, None, "missed", "SAME as the original"),
    (False, None, "finished", "DIFFERENT from the original"),
    (False, None, "cannot tell", "NO READING of the twin"),
    (None, None, "finished", "the twin FINISHED: the first sight of this course's ending"),
    (None, None, "missed", "the twin MISSED: the rules pass a course whose twin misses"),
    (None, None, "no run", "NO READING of the twin"),
])
def test_what_a_pair_s_readings_say(
    known: bool | None, original: str | None, twin: str, said: str
) -> None:
    assert pt.pair_verdict(known, original, twin) == said


def test_a_run_reads_refused_on_a_pale_button_and_no_run_without_frames(tmp_path: Path) -> None:
    course = PAIRS["flat_cross_switch"][1].original()
    assert pt.reading_of(course, None) == ("no run", "no frames on disk")
    for meta, said in (({"frames": 0, PLACEMENT_KEY: "inactive"}, "refused"),
                       ({"error": "never loaded"}, "no run"),
                       ({"frames": 1, PLACEMENT_KEY: "active"}, "cannot tell")):
        (tmp_path / "frames.json").write_text(json.dumps(meta))
        (tmp_path / "before.png").write_bytes(png())
        (tmp_path / "after_00.png").write_bytes(png())
        assert pt.reading_of(course, tmp_path)[0] == said


def test_a_course_the_reader_reads_no_layout_for_has_no_goal_to_hide() -> None:
    course = with_tiles(flat(HexVector(y=-3, x=2)), lambda d: replace(
        d, kind=TileKind.FINISH_ARENA) if d.kind is TileKind.GOAL_RAIL else d)
    with pytest.raises(TrailUnreadableError):
        pt.hidden_goals(course)
    assert pt.tally([("x", course)]).unread == 1


# --- the night plan ----------------------------------------------------------------------


def test_every_twin_has_a_code_and_no_code_is_played_twice() -> None:
    codes = [c for b in pt.BOARDS for c in b.codes()]
    assert all(pair.twin_code for _, pair in PAIRS.values())
    assert len(codes) == len(set(codes)) == 5 * 2 + 3 * 3 + 2 + 12 + 13
    assert all(len(c) == 10 and c.isalnum() and c.isupper() for c in codes)


def test_the_night_plan_is_the_boards_controls_first_and_the_night_accepts_it() -> None:
    assert json.loads(PLAN.read_text()) == pt.night_plan()
    rounds = load_plan(PLAN, repeat=False, seed=0).rounds
    assert all(isinstance(r, ProbeRound) for r in rounds)
    assert [r.name for r in rounds] == [
        "twins-controls-flat", "twins-controls-level", "twins-bucket", "twins-height"]
    for r, b in zip(rounds, pt.BOARDS, strict=True):
        assert r.probe == tuple(b.codes()) and r.runs == 1 and r.declared == b.declared
        assert r.judge == f"scripts.probe_twins --judge {b.name}"
    assert rounds[0].probe[:2] == ("JLD9WUDPN6", PAIRS["flat_cross_switch"][1].twin_code)
    assert rounds[1].probe[:3] == (
        "PVCBBSSJ47", PAIRS["level_drop_cross@120"][1].twin_code,
        PAIRS["level_drop_cross@180"][1].twin_code)


# --- the plan as played, 2026-12-19: the three twins that read missed (s59-t62, t63) ------

# Twin code: its pair, where the stretch on top of the level ends, and the end the reader
# reads in the goal with its distance from the goal in px. From the saved frames of night
# 20261219-223734.
READ_MISSED = {
    "AMZOSGFDGO": ("level_funnel_switch@180", (1657, 517), (1749, 472), 16.3),
    "YT4A9TV4UK": ("bucket_VJ4CM76ARU", (1607, 522), (1718, 603), 21.2),
    "NXES54XAFM": ("bucket_TV7WBR7QUI", (1601, 515), (1725, 607), 13.9),
}


@pytest.mark.parametrize("code", sorted(READ_MISSED))
def test_the_three_played_twins_that_read_missed_read_finished_by_the_catchs_trail(
    code: str,
) -> None:
    """A characterization test: it pins what the reader says about a saved run. Before
    s59-t63 each read "1 of 2 trails end outside a goal": the reader judged the stretch
    on top of the level as a trail of its own. In each run the marble is seen in its goal
    (`s59-hidden-goal-twins.md`, *What the plan showed*). Now the CATCH owns the trail
    that ends there, and the pad's stretch is handed on, not judged. `AMZOSGFDGO` needs
    the first rule (who owns a trail that starts in a CATCH's cell); the other two need
    the second (the pad's one trail is handed on when it ran into the drop piece and ends
    beside it: here 36.2 and 41.6 px from the column, against a limit of 50 px)."""
    name, on_top, in_goal, from_goal = READ_MISSED[code]
    pair = PAIRS[name][1]
    assert pair.twin_code == code
    run = pt.FRAMES_ROOT / code
    if not (run / "frames.json").exists():
        pytest.skip(f"no saved run of {code} on this machine")
    frames = int(json.loads((run / "frames.json").read_text())["frames"])
    after = [(run / f"after_{i:02d}.png").read_bytes() for i in range(frames)]
    reading = read_run((run / "before.png").read_bytes(), after, pair.twin().course)
    assert (reading.finished, reading.reason) == (True, "1 of 1 trails end in a goal")
    [pad, catch] = reading.ends
    assert pad.pad.startswith("pad ") and catch.pad.startswith("catch ")
    assert pad.end == pytest.approx(on_top, abs=3) and not pad.in_goal
    assert catch.end == pytest.approx(in_goal, abs=3) and catch.in_goal
    assert catch.distance_px == pytest.approx(from_goal, abs=3)


def test_the_two_bucket_twins_that_read_missed_are_one_build_under_two_titles() -> None:
    a, b = PAIRS["bucket_VJ4CM76ARU"][1], PAIRS["bucket_TV7WBR7QUI"][1]
    assert replace(a.original(), meta_data=b.original().meta_data) == b.original()
    assert a.turn == b.turn == pt.Turn(2, HexVector(y=-3, x=5))
