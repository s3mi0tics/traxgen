"""The palette survey: counts are pinned for two palettes, and the draw is reproducible.

A test pins a known answer so a change in the search or the survey shows up as a failing
number. The cap keeps these quick: the count stops at the cap, so "cap routes" means
"at least that many".
"""

from __future__ import annotations

from scripts.palette_survey import (
    LACKS_GOAL,
    LACKS_STARTER,
    count_routes,
    draw_palettes,
    draw_uniform,
    lacks_of,
)


def test_launch_pad_and_goal_alone_serve_a_course() -> None:
    row = count_routes("STARTER=1,GOAL_RAIL=1", cap=20)
    assert (row.routes, row.capped, row.lacks) == (20, True, None)


def test_a_curve_adds_routes_that_use_a_middle_piece() -> None:
    assert count_routes("STARTER=1,GOAL_RAIL=1", cap=20).middle_routes == 0
    assert count_routes("STARTER=1,GOAL_RAIL=1,CURVE=1", cap=20).middle_routes == 20


def test_no_goal_is_empty_and_says_so() -> None:
    row = count_routes("STARTER=1,CURVE=4,CROSS=2", cap=20)
    assert (row.routes, row.capped, row.lacks) == (0, False, LACKS_GOAL)


def test_no_launch_pad_is_empty_and_says_so() -> None:
    assert lacks_of("GOAL_RAIL=1,CURVE=4") == LACKS_STARTER


def test_same_seed_draws_the_same_palettes() -> None:
    assert list(draw_palettes(7, 5)) == list(draw_palettes(7, 5))
    assert list(draw_uniform(7, 5)) == list(draw_uniform(7, 5))


def test_the_night_draw_always_has_a_pad_and_a_goal() -> None:
    assert all(lacks_of(p) not in (LACKS_STARTER, LACKS_GOAL) for p in draw_palettes(3, 30))
