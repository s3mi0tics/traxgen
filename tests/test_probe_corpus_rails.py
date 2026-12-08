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
    "JLC8D7D7SJ", "KLISZQMOG4", "O9XUC98I8I", "PIY8D8HQN4", "Q39WQRO8WX",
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
def test_corpus_level_plus_one_clears_the_seven_one_past_rails_and_flags_nothing_new():
    """s55-t39's six, plus PIY8D8HQN4 rail 129 (a 3-cell rail from a LIFT_SMALL onto a
    SMALL_LAYER, 8 down), read since s57-t4. Left flagged: s55-t39's four baseplate rails and
    PIY8D8HQN4's nine (s57-t9); this reading skips tower ends, so not ANR3TFLSJG's."""
    rows = [r for code, c in pcr.load_corpus() for r in pcr.rows_of(code, c)]
    assert {r.code for r in rows if over(r)} == FLAGGED
    s = pcr.score(rows, "level+1", shifted(1))
    assert (s.flagged, s.cleared, s.new) == (13, 7, 0)
    w = k_window(rows)
    assert (w.low, w.high) == (pytest.approx(1), pytest.approx(1))


# --- the last five (s55-t71) ---------------------------------------------------------


def read(index: int, length: int, ha: float, hb: float, cells=((0, 0), (0, 2))) -> pcr.Read:
    return pcr.Read(index, length, cells, (ha, hb))


def test_validator_reads_matches_the_validator_on_the_repro():
    """The repro's one rail: a pad 12 up on a baseplate, a basin on a level at 6 + the raise."""
    course = pcr.repro_course()
    (r,) = list(pcr.validator_reads(course))
    assert r.length == 2 and r.limit == 5
    assert sorted(r.heights) == [pytest.approx(7), pytest.approx(12)]
    assert r.excess == pytest.approx(0)


def test_nodes_at_and_alternatives_read_every_node_in_the_cell():
    course = pcr.repro_course()
    _, _, pad, _ = pcr.repro_layout()
    (node,) = pcr.nodes_at(course, (pad.y, pad.x))
    assert (node.kind, node.height) == (TileKind.STARTER, 12)
    assert pcr.end_alternatives(course, (pad.y, pad.x), 0.0) == {"STARTER@12": 12.0}
    assert pcr.nodes_at(course, (99, 99)) == []


def test_any_fit_lists_the_pairs_within_the_limit():
    a = {"CROSS@0": 0.0}
    b = {"CURVE@28": 28.0, "STACKER_TOWER_CLOSED@14": 14.0, "STACKER_TOWER_OPENED@0": 0.0}
    assert pcr.any_fit(a, b, 7) == [("CROSS@0", "STACKER_TOWER_OPENED@0")]
    assert pcr.any_fit(a, {"x": 7.5}, 7) == []


def test_neighbours_and_excess_counts():
    reads = [
        read(0, 2, 8, 30),
        read(1, 3, 8, 10, ((0, 0), (0, 3))),
        read(2, 2, 3, 3, ((5, 5), (5, 7))),
    ]
    assert [(r.index, h) for r, h in pcr.neighbours(reads, (0, 0), skip=0)] == [(1, 8)]
    assert pcr.excess_counts(reads) == {17: 1}


@pytest.mark.integration
@pytest.mark.skipif(not pcr.CORPUS.is_dir(), reason="corpus not on this machine")
def test_corpus_the_far_past_rails_are_the_only_rails_past():
    """Nothing in the corpus sits 1 to 15 past its limit: the far-past rails are a separate
    population. s55-t71's five, and PIY8D8HQN4's nine since s57-t4's parser reads it (s57-t9).
    No other node in their end cells puts the baseplate rails within the limit."""
    courses = list(pcr.load_corpus())
    by_code = dict(courses)
    reads = [(code, r) for code, c in courses for r in pcr.validator_reads(c)]
    past = sorted((code, r.index) for code, r in reads if r.excess > pcr.TOLERANCE)
    assert past == sorted(pcr.FAR_PAST)
    assert pcr.excess_counts(r for _, r in reads) == {16: 3, 17: 6, 20: 1, 21: 3, 29: 1}
    for code, index in pcr.LAST[:4] + pcr.PIY_FAR:
        assert "within the limit: none" in pcr.describe_last(code, by_code[code], index)


@pytest.mark.integration
@pytest.mark.skipif(not pcr.CORPUS.is_dir(), reason="corpus not on this machine")
def test_pairs_differ_only_in_the_named_rails_and_the_manifest_records_codes(tmp_path):
    """Each 'with' file is the corpus course; each 'without' is it minus exactly the named
    rails, and every code the uploader returned is in the manifest (s58-t11)."""
    import json

    from traxgen.parser import parse_course

    sent: list[bytes] = []

    def fake_upload(data: bytes) -> str:
        sent.append(data)
        return f"CODE{len(sent):06d}"

    path = pcr.write_pairs(out_dir=tmp_path, upload=fake_upload)
    manifest = json.loads(path.read_text())
    assert len(sent) == 4 and "before_play" in manifest["compare"]
    for entry in manifest["pairs"]:
        code, drop = entry["source"], pcr.PAIRS[entry["source"]]
        original = parse_course((pcr.CORPUS / f"{code}.course").read_bytes())
        assert entry["reserialised_equals_corpus"] is True
        assert [r["index"] for r in entry["rails"]] == list(drop)
        with_c = parse_course((tmp_path / entry["with"]["file"]).read_bytes())
        without_c = parse_course((tmp_path / entry["without"]["file"]).read_bytes())
        assert with_c == original
        assert without_c.rail_construction_data == tuple(
            r for i, r in enumerate(original.rail_construction_data) if i not in drop)
        assert without_c == pcr.without_rails(original, drop)
        assert entry["with"]["code"] and entry["without"]["code"]
        assert entry["without"]["rail_count"] == entry["with"]["rail_count"] - len(drop)


def test_without_rails_refuses_an_index_that_is_not_there():
    course = pcr.repro_course()
    with pytest.raises(IndexError):
        pcr.without_rails(course, [len(course.rail_construction_data)])
    assert pcr.without_rails(course, []) == course
