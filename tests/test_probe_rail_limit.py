"""The rail limit's candidates against every rail with a live outcome, and the board (s58-t21).

Path: traxgen/tests/test_probe_rail_limit.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import scripts.probe_rail_limit as prl
from scripts.probe_corpus_rails import validator_reads
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.serializer import serialize_course
from traxgen.types import TileKind
from traxgen.validator import Rule, Severity, validate

# The boards as uploaded for the live half; a change to any test moves these.
PINNED = {
    "rail_limit1": "17c293adcf5e590000619bd2ef67106a782a9ed57e3778a1961935f4852cdc3b",
    "rail_limit2": "1ffef1b0c98dca79949822109513cd16eef23a559798630dea58467e7a72d807",
}

needs_corpus = pytest.mark.skipif(
    not (prl.CORPUS / "EC5F4HNDRB.course").exists(), reason="the corpus is not on this machine"
)


@pytest.fixture(scope="module")
def boards():
    return prl.build_boards()


@pytest.fixture(scope="module")
def generated_known():
    """The live rails traxgen built: rail boards and the level repro, no corpus needed."""
    return prl.known_rails(Path("/nonexistent"))


def rail(cells: int, drop: float, kinds=(TileKind.STARTER, TileKind.GOAL_BASIN),
         app_saved: bool = False) -> prl.Rail:
    return prl.Rail(cells, prl.End(kinds[0], "baseplate", float(drop)),
                    prl.End(kinds[1], "baseplate", 0.0), app_saved)


def test_boards_rebuild_to_their_sha256(boards) -> None:
    got = {name: hashlib.sha256(serialize_course(c)).hexdigest() for name, _, c in boards}
    assert got == PINNED


def test_every_planned_test_is_on_one_of_two_boards(boards) -> None:
    placed = [(t.length, t.drop) for _, tests, _ in boards for t, _ in tests]
    assert sorted(placed) == sorted(prl.TESTS)
    assert len(boards) == 2


def test_the_length_rule_gives_the_rail_spec_limits_at_a_rails_own_span() -> None:
    """At 2, 3 and 4 cells the rule draws drops up to 5, 7 and 8, the measured limits."""
    for cells, limit in prl.LIMITS.items():
        near = [d for d in prl.drawable_drops(cells) if d <= limit + 2]
        assert near == list(range(limit + 1))


def test_the_length_rule_draws_ec5s_rails_and_nothing_between() -> None:
    assert prl.drawable_drops(2) == [0, 1, 2, 3, 4, 5, 21, 22, 34, 35]
    assert prl.drawable_drops(3) == [0, 1, 2, 3, 4, 5, 6, 7, 27, 28]
    assert prl.drawable_drops(4) == list(range(9))


def test_every_candidate_is_right_on_the_rails_traxgen_built(generated_known) -> None:
    """22 rails: 17 drawn within the limit, 5 not drawn one or two past it."""
    assert len(generated_known) == 22
    assert sum(not k.drawn for k in generated_known) == 5
    for name, rule in prl.CANDIDATES.items():
        assert all(rule(k.rail) is k.drawn for k in generated_known), name


def test_the_fit_holds_cell_12_on_the_built_rails(generated_known) -> None:
    fit = prl.region([(k.rail, k.drawn) for k in generated_known], step=0.01)
    assert fit and any(abs(b.cell - prl.CELL) < 0.005 for b in fit)
    b = prl.bounds(prl.CELL, [(k.rail, k.drawn) for k in generated_known])
    assert b.stretch[0] <= prl.STRETCH < b.stretch[1]


def test_the_heights_are_the_validators(boards) -> None:
    for _, _, course in boards:
        mine = {i: sorted((r.a.height, r.b.height)) for i, r in prl.rails_of(course, False)}
        theirs = {r.index: sorted(r.heights) for r in validator_reads(course)}
        assert mine == theirs


@pytest.mark.parametrize("index", range(2))
def test_each_board_round_trips_and_errs_only_where_the_height_rule_says(
    boards, index: int
) -> None:
    _, tests, course = boards[index]
    found = validate(course, prl.board_set())
    errors = [v for v in found if v.severity is Severity.ERROR]
    over = [t for t, _ in tests if t.drop > prl.LIMITS[t.length]]
    assert [v.rule for v in errors] == [Rule.RAIL_DROP_LIMIT] * len(over)


def test_each_board_has_a_control_every_candidate_draws(boards) -> None:
    for _, _, course in boards:
        assert any(all(prl.predictions(r).values()) for _, r in prl.rails_of(course, False))


def test_the_board_separates_length_from_height_and_from_gap(boards) -> None:
    rails = [r for _, _, c in boards for _, r in prl.rails_of(c, False)]
    calls = [prl.predictions(r) for r in rails]
    assert any(c["length"] and not c["height"] for c in calls)
    assert any(c["gap"] and not c["length"] for c in calls)


def test_each_test_alone_fits_colbys_stackers() -> None:
    """The boards are app-only; one test at a time needs at most his 20 + 9 stackers."""
    tiles = PRO_VERTICAL_STARTER_SET.tiles
    most = 2 * tiles[TileKind.STACKER] + tiles[TileKind.STACKER_SMALL]
    assert max(drop for _, drop in prl.TESTS) <= most


def test_the_manifest_holds_every_prediction_and_no_code_without_upload(tmp_path) -> None:
    path = prl.write_board(tmp_path, corpus=tmp_path / "no-corpus")
    manifest = json.loads(path.read_text())
    tests = [t for b in manifest["boards"] for t in b["tests"]]
    assert len(tests) == len(prl.TESTS)
    assert all(set(t["predicts_drawn"]) == set(prl.CANDIDATES) for t in tests)
    assert all("code" not in b for b in manifest["boards"])
    for b in manifest["boards"]:
        data = (tmp_path / b["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == b["sha256"]


def test_gap_reads_a_cannon_port_at_exactly_16_past() -> None:
    """A vertical cannon's port puts a rail at 20.9999998: still 16 past, not 15."""
    assert prl.by_gap(rail(2, 20.9999998, (TileKind.CURVE, TileKind.CURVE), True))


@pytest.mark.integration
@needs_corpus
def test_on_the_corpus_only_height_fails_and_far_past_drops_are_the_length_rules() -> None:
    rails = prl.corpus_rails()
    past = [r for *_, r in rails if not prl.by_height(r)]
    assert len(rails) == 15793 and len(past) == 14
    for name, rule in prl.CANDIDATES.items():
        assert sum(not rule(r) for *_, r in rails) == (14 if name == "height" else 0), name
    for r in past:
        assert round(r.drop) in prl.drawable_drops(r.cells)


@pytest.mark.integration
@needs_corpus
def test_ec5s_two_rails_are_the_only_live_rails_height_gets_wrong() -> None:
    known = prl.known_rails()
    wrong = [(k.source, k.index) for k in known if prl.by_height(k.rail) is not k.drawn]
    assert wrong == [("EC5F4HNDRB", 5), ("EC5F4HNDRB", 14)]
    assert all(prl.by_length(k.rail) is k.drawn for k in known)
