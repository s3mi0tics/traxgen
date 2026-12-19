"""Height-piece tests: built as designed, no validator ERROR, readable heights (s55-t26).

Path: traxgen/tests/test_height_pieces.py
"""

from __future__ import annotations

import signal
from collections.abc import Iterator
from contextlib import contextmanager

import pytest
from hypothesis import given
from hypothesis import strategies as st

import scripts.height_pieces as hp
from tests.test_rail_board import write_run_past_basin
from traxgen.heights import LEVEL_RAISE, tile_heights
from traxgen.hex import HexVector
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course
from traxgen.trail import piece_point, screen_point
from traxgen.types import TileKind
from traxgen.validator import Severity, validate

CENTRE = HexVector(2, -1)


@contextmanager
def returns_within(seconds: float) -> Iterator[None]:
    """Fail, rather than hang, if `rail_cells` loops: the s59-t16 loop grew a list without end."""
    def stop(*_: object) -> None:
        raise TimeoutError("rail_cells did not return")

    old = signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def rail(a: hp.Off, b: hp.Off, d: int) -> hp.Test:
    return hp.Test("rail", (), rails=((a, False, b, False, d),))


@given(st.tuples(st.integers(-4, 4), st.integers(-4, 4)), st.integers(0, 5), st.integers(0, 5))
def test_a_straight_rail_covers_each_cell_it_steps_through(a: hp.Off, d: int, n: int) -> None:
    stepped = [CENTRE + HexVector(*a)]
    for _ in range(n):
        stepped.append(stepped[-1].neighbor(d))
    far = stepped[-1] - CENTRE
    assert hp.rail_cells(rail(a, (far.y, far.x), d), CENTRE) == stepped[1:]


# Far ends off the line from (0, 0): turned left or right after one step, as a BERNOULLI
# rail is (plan_unknowns lays BERNOULLI_SMALL_LEFT as E then SE), or behind the start.
OFF_LINE = [(d, far) for d in range(6)
            for far in (hp.off(d, (d + 1) % 6), hp.off(d, (d - 1) % 6), hp.off((d + 3) % 6))]


@pytest.mark.parametrize(("d", "far"), OFF_LINE)
def test_a_rail_whose_far_end_is_off_its_line_raises(d: int, far: hp.Off) -> None:
    with returns_within(0.5), pytest.raises(ValueError, match="not a straight line"):
        hp.rail_cells(rail((0, 0), far, d), CENTRE)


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


def test_the_judge_reads_a_basin_where_it_is_drawn(tmp_path) -> None:
    """A trail stopped at its basin's far rim finishes there (s59-t46); from the basin
    cell's ring-map point, where the judge read it before, it is out of reach."""
    _, course = hp.build({t.name: t for t in hp.TESTS}["drop_side2_rail"])
    found = list(tile_heights(course))
    [(p, ph)] = [(c, h) for k, c, h in found if k is TileKind.STARTER]
    [(g, gh)] = [(c, h) for k, c, h in found if k is TileKind.GOAL_BASIN]
    write_run_past_basin(tmp_path / "run", screen_point(p, ph), screen_point(g, gh),
                         piece_point(TileKind.GOAL_BASIN, g, gh))
    finished, where = hp.judge_run(course, tmp_path / "run")
    assert finished is True, where
