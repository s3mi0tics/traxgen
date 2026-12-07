"""Height-piece tests: built as designed, no validator ERROR, readable heights (s55-t26).

Path: traxgen/tests/test_height_pieces.py
"""

from __future__ import annotations

import pytest

import scripts.height_pieces as hp
from traxgen.heights import LEVEL_RAISE, tile_heights
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course
from traxgen.types import TileKind
from traxgen.validator import Severity, validate


@pytest.mark.parametrize("test", hp.TESTS, ids=lambda t: t.name)
def test_each_course_round_trips_with_no_error(test: hp.Test) -> None:
    _, course = hp.build(test)
    data = serialize_course(course)
    back = parse_course(data)
    assert serialize_course(back) == data
    assert [v for v in validate(back, hp.GENEROUS) if v.severity is Severity.ERROR] == []


@pytest.mark.parametrize("test", [t for t in hp.TESTS if t.uses_level], ids=lambda t: t.name)
def test_a_level_piece_stands_six_above_its_catch_in_the_same_cell(test: hp.Test) -> None:
    _, course = hp.build(test)
    found = list(tile_heights(course))
    [(catch_cell, catch_h)] = [(c, h) for k, c, h in found if k is TileKind.CATCH]
    above = [h for k, c, h in found if c == catch_cell and k is not TileKind.CATCH]
    # A level's tiles stand LEVEL_RAISE above its height (s55-t39, t52, t61).
    assert catch_h == 0 and above == [hp.LEVEL_TILE_SMALL] == [hp.LEVEL_LAYER_SMALL + LEVEL_RAISE]
    assert len(course.pillar_construction_data) == 3


def test_only_the_tests_with_a_prediction_declare_one() -> None:
    declared = {t.name for t in hp.TESTS if t.declared == "finished"}
    assert {"drop_side2_rail", "spiral_side5_rail", "three_entrance_funnel_side0_rail",
            "cannon_rail_up0_len2"} <= declared


def test_the_fall_tests_raise_only_the_pad() -> None:
    from traxgen.types import TileKind

    flat = {t.name: t for t in hp.TESTS}
    for fall in (1, 2):
        t = flat[f"drop_side2_rail_fall{fall}"]
        [pad] = [h for k, _, _, h in t.base if k is TileKind.STARTER]
        assert pad == hp.LEVEL_LAYER_SMALL + fall


@pytest.mark.parametrize(("suffix", "real_fall"), [("", -1), ("_fall1", 0), ("_fall2", 1)])
def test_the_rail_names_say_the_pad_raise_not_the_fall(suffix: str, real_fall: int) -> None:
    # The names predate D128 (s55-t61) and are kept because data on disk is keyed on
    # them; this pins what each one now means: `_rail` rises 1, `_fall1` is flat (s57-t10).
    flat = {t.name: t for t in hp.TESTS}
    _, course = hp.build(flat[f"drop_side2_rail{suffix}"])
    found = list(tile_heights(course))
    [pad] = [h for k, _, h in found if k is TileKind.STARTER]
    [drop] = [h for k, _, h in found if k is TileKind.DROP]
    assert drop == hp.LEVEL_TILE_SMALL
    assert pad - drop == real_fall
