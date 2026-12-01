"""Offline tests for scripts/probe_corpus_rails.py (#39, s55-t39).

Path: traxgen/tests/test_probe_corpus_rails.py
"""

from __future__ import annotations

import pytest

from scripts import probe_corpus_rails as pcr
from scripts.probe_corpus_rails import End, Row, delta, k_window, over, shifted
from traxgen.heights import tile_heights
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.types import LayerKind, TileKind
from traxgen.validator import validate

FLAGGED = {
    "2JCPSXVBWQ", "6RLIRZ87RW", "9AEECDMMIK", "EC5F4HNDRB",
    "JLC8D7D7SJ", "KLISZQMOG4", "O9XUC98I8I", "Q39WQRO8WX",
}


def base_end(h: int, exit_y: float = pcr.PORT_GROUND_Y) -> End:
    return End(129, LayerKind.BASE_LAYER_PIECE, -0.2, (0, 0), ((TileKind.CURVE, h),), exit_y)


def level_end(layer_height: float, h: int = 0, kind: LayerKind = LayerKind.LARGE_LAYER) -> End:
    return End(1000, kind, layer_height, (0, 2), ((TileKind.CURVE, h),), pcr.PORT_GROUND_Y)


def row(a: End, b: End, length: int = 2) -> Row:
    return Row("TEST", 4, 0, length, a, b)


def test_tree_height_adds_a_tower_beneath_and_not_the_tile_itself():
    end = End(
        129, LayerKind.BASE_LAYER_PIECE, -0.2, (0, 0),
        ((TileKind.STACKER_TOWER_CLOSED, 2), (TileKind.STACKER_TOWER_OPENED, 1),
         (TileKind.CURVE, 3)),
        pcr.PORT_GROUND_Y,
    )
    assert end.tree_height() == 2 + 14 + 1 + 14 + 3


def test_a_raised_port_adds_its_height():
    """KLISZQMOG4's LIFT_SMALL exit at y = 5.31 is 14 small stackers up its face."""
    assert pcr.end_height(base_end(14, exit_y=5.31)) == pytest.approx(28)


def test_level_plus_one_reading_matches_traxgen_heights():
    """Since s55-t61 traxgen.heights is the probe's `level+1` reading (s55-t52 measured it):
    every tile of a course with a level and a raised pad gets the same height both ways."""
    course = pcr.repro_course()
    ours = sorted(
        (cell, shifted(1)(layer.layer_kind, layer.layer_height) + End(
            layer.layer_id, layer.layer_kind, layer.layer_height, cell, chain, pcr.PORT_GROUND_Y,
        ).tree_height())
        for cell, found in pcr.chains(course).items() for layer, chain in found
    )
    theirs = sorted((cell, float(h)) for _, cell, h in tile_heights(course))
    assert ours == theirs


def test_one_past_onto_a_level_is_at_the_limit_with_level_plus_one():
    """6RLIRZ87RW's shape: a curve 10 up on a baseplate, a rail onto a curve on a level at
    layer_height 1.44 (4 small stackers)."""
    r = row(base_end(10), level_end(1.44))
    assert delta(r) == pytest.approx(6)
    assert over(r)
    assert delta(r, shifted(1)) == pytest.approx(5)
    assert not over(r, shifted(1))


def test_a_rail_between_two_baseplates_is_the_same_under_every_reading():
    r = row(base_end(30), base_end(8))
    assert {round(delta(r, f), 6) for f in pcr.FORMULAS.values()} == {22.0}


def test_k_window_is_bounded_from_both_sides():
    """A rail falling 6 onto a level needs k >= 1; one falling 4 from a level onto a baseplate
    allows k <= 1; a level-to-level rail and a flat one bound nothing."""
    rows = [
        row(base_end(10), level_end(1.44)),           # falls 6 onto the level
        row(level_end(1.44, h=4), base_end(4)),       # falls 4 from the level
        row(level_end(2.16), level_end(1.44, h=2)),   # level to level
        row(base_end(4), level_end(1.44)),            # flat
    ]
    w = k_window(rows)
    assert (w.low, w.high, w.at_low, w.at_high) == (pytest.approx(1), pytest.approx(1), 1, 1)


def test_score_counts_cleared_and_new():
    rows = [row(base_end(10), level_end(1.44)), row(level_end(1.44, h=5), base_end(4))]
    s = pcr.score(rows, "level+1", shifted(1))
    assert (s.flagged, s.cleared, s.new) == (1, 1, 1)


def test_repro_is_one_past_under_the_old_reading_and_at_the_limit_one_up():
    """The app drew and carried this rail (s55-t52), so since s55-t61 the validator is silent."""
    course = pcr.repro_course()
    assert validate(course, PRO_VERTICAL_STARTER_SET) == []
    (r,) = list(pcr.rows_of("repro", course))
    assert (r.length, r.levels) == (2, 1)
    assert delta(r) == pytest.approx(pcr.REPRO_DROP)
    assert delta(r, shifted(1)) == pytest.approx(pcr.REPRO_DROP - 1)


def test_repro_control_passes_the_validator():
    assert validate(pcr.repro_course(5), PRO_VERTICAL_STARTER_SET) == []


def test_write_repro_writes_course_and_note(tmp_path):
    path = pcr.write_repro(out_dir=tmp_path)
    assert path.name == "repro.course" and path.stat().st_size > 0
    assert "level+1" in (tmp_path / "repro.json").read_text()


@pytest.mark.integration
@pytest.mark.skipif(not pcr.CORPUS.is_dir(), reason="corpus not on this machine")
def test_corpus_level_plus_one_clears_the_six_one_past_rails_and_flags_nothing_new():
    rows = [r for code, c in pcr.load_corpus() for r in pcr.rows_of(code, c)]
    assert {r.code for r in rows if over(r)} == FLAGGED
    s = pcr.score(rows, "level+1", shifted(1))
    assert (s.flagged, s.cleared, s.new) == (4, 6, 0)
    w = k_window(rows)
    assert (w.low, w.high) == (pytest.approx(1), pytest.approx(1))
