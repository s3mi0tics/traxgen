"""The rail limit's candidates against every rail with a live outcome, and the boards
(s58-t21, s58-t47).

Path: traxgen/tests/test_probe_rail_limit.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import scripts.probe_rail_limit as prl
from scripts.probe_corpus_rails import validator_reads
from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.serializer import serialize_course
from traxgen.types import TileKind
from traxgen.validator import Rule, Severity, validate

# The boards as uploaded for a live run; a change to any test moves these.
PINNED = {
    "rail_limit1": "17c293adcf5e590000619bd2ef67106a782a9ed57e3778a1961935f4852cdc3b",
    "rail_limit2": "1ffef1b0c98dca79949822109513cd16eef23a559798630dea58467e7a72d807",
    "rail_edge1": "c01dce8b300ad609fd785c0a2f73c65a8e2ebccacf88538d29adc6d8cfc65c96",
}
PLANS = (prl.T21_PLAN, prl.EDGE_PLAN)
FRAMES = Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"

needs_corpus = pytest.mark.skipif(
    not (prl.CORPUS / "EC5F4HNDRB.course").exists(), reason="the corpus is not on this machine"
)
needs_frames = pytest.mark.skipif(
    not all((FRAMES / code / "frames.json").exists() for code in prl.T21_CODES.values())
    or not (prl.OUT_DIR / "rail_limit1.course").exists(),
    reason="s58-t29's frames are not on this machine",
)


@pytest.fixture(scope="module")
def boards():
    return {plan.board: prl.build_boards(plan) for plan in PLANS}


@pytest.fixture(scope="module")
def generated():
    """The live rails traxgen built, and the length rule's region over them: no corpus."""
    return prl.live_fit(Path("/nonexistent"))


def test_boards_rebuild_to_their_sha256(boards) -> None:
    got = {name: hashlib.sha256(serialize_course(c)).hexdigest()
           for built in boards.values() for name, _, c in built}
    assert got == PINNED


@pytest.mark.parametrize("plan", PLANS, ids=lambda p: p.board)
def test_every_planned_test_is_on_the_plans_boards(boards, plan) -> None:
    placed = [(t.length, t.drop) for _, tests, _ in boards[plan.board] for t, _ in tests]
    assert sorted(placed) == sorted(plan.tests)


def test_the_table_holds_every_live_rail(generated) -> None:
    """22 from s55's boards and repro, 15 from s58-t21's boards (s58-t29); 14 not drawn."""
    known, _ = generated
    assert len(known) == 37
    assert sum(not k.drawn for k in known) == 14
    tonight = {(k.rail.cells, round(k.rail.drop)): k.drawn for k in known
               if k.evidence == "s58-t29"}
    assert {pair for pair, drawn in tonight.items() if drawn} == prl.T21_DRAWN


def test_each_candidates_verdicts_on_the_live_rails(generated) -> None:
    """Pinned per candidate: which (cells, drop) it gets wrong."""
    known, _ = generated
    wrong = {name: sorted({(k.rail.cells, round(k.rail.drop)) for k in known
                           if rule(k.rail) is not k.drawn})
             for name, rule in prl.CANDIDATES.items()}
    assert wrong == {
        "height": [(2, 21), (2, 22), (2, 35), (3, 28)],
        "length": [(2, 34), (3, 27)],
        "length_low": [],
        "length_high": [],
        "provenance": [(2, 21), (2, 22), (2, 35), (3, 28)],
        "pieces": [(2, 21), (2, 22), (2, 35), (3, 28)],
        "gap": [(2, 23), (2, 28), (2, 34), (3, 26), (3, 27), (3, 31), (4, 24)],
    }


def test_no_rule_capping_the_drop_at_a_cell_distance_can_fit(generated) -> None:
    """At 2 cells 35 is drawn and 34 not; at 3 cells 28 is drawn and 27 not."""
    known, _ = generated
    pairs = prl.drawn_above_undrawn(known)
    assert (2, 34, 35) in pairs and (3, 27, 28) in pairs
    assert not [p for p in pairs if p[0] == 4]


def test_the_live_rails_pin_the_length_rules_region(generated) -> None:
    _, fit = generated
    assert (round(fit[0].cell, 3), round(fit[-1].cell, 3)) == (12.075, 12.647)
    for rule in (prl.LENGTH_LOW, prl.LENGTH_HIGH):
        b = prl.bounds(rule.cell, [(k.rail, k.drawn) for k in generated[0]])
        assert b.stretch[0] <= rule.stretch < b.stretch[1]
        assert b.compress[0] <= rule.compress < b.compress[1]
    assert not any(abs(b.cell - prl.LENGTH_T21.cell) < 0.0005 for b in fit)


def test_the_region_splits_on_two_drops_only(generated) -> None:
    _, fit = generated
    assert prl.split_drops(fit) == [(2, 36), (3, 29)]


def test_the_two_points_draw_the_spec_limits_and_differ_only_on_the_edges() -> None:
    low = {n: prl.drawable_drops(n, prl.LENGTH_LOW) for n in prl.LIMITS}
    assert low == {2: [0, 1, 2, 3, 4, 5, 21, 22, 35], 3: [0, 1, 2, 3, 4, 5, 6, 7, 28],
                   4: list(range(9))}
    high = {n: prl.drawable_drops(n, prl.LENGTH_HIGH) for n in prl.LIMITS}
    assert high == {2: low[2] + [36], 3: low[3] + [29], 4: low[4]}


def test_s58_t21s_point_still_draws_what_it_drew() -> None:
    assert prl.drawable_drops(2) == [0, 1, 2, 3, 4, 5, 21, 22, 34, 35]
    assert prl.drawable_drops(3) == [0, 1, 2, 3, 4, 5, 6, 7, 27, 28]
    assert prl.drawable_drops(4) == list(range(9))


def test_the_edge_board_holds_both_edges_and_the_survivors_disagree_there(boards) -> None:
    rails = {(r.cells, round(r.drop)): r for _, _, c in boards["rail_edge"]
             for _, r in prl.rails_of(c, False)}
    differ = sorted(p for p, r in rails.items() if prl.LENGTH_LOW(r) != prl.LENGTH_HIGH(r))
    assert differ == [(2, 36), (3, 29)]


@pytest.mark.parametrize("plan", PLANS, ids=lambda p: p.board)
def test_the_heights_are_the_validators(boards, plan) -> None:
    for _, _, course in boards[plan.board]:
        mine = {i: sorted((r.a.height, r.b.height)) for i, r in prl.rails_of(course, False)}
        theirs = {r.index: sorted(r.heights) for r in validator_reads(course)}
        assert mine == theirs


@pytest.mark.parametrize("plan", PLANS, ids=lambda p: p.board)
def test_each_board_errs_only_where_the_height_rule_says(boards, plan) -> None:
    for _, tests, course in boards[plan.board]:
        errors = [v for v in validate(course, prl.board_set()) if v.severity is Severity.ERROR]
        over = [t for t, _ in tests if t.drop > prl.LIMITS[t.length]]
        assert [v.rule for v in errors] == [Rule.RAIL_DROP_LIMIT] * len(over)


@pytest.mark.parametrize("plan", PLANS, ids=lambda p: p.board)
def test_each_board_has_a_control_every_candidate_draws(boards, plan) -> None:
    for _, _, course in boards[plan.board]:
        assert any(all(prl.predictions(r).values()) for _, r in prl.rails_of(course, False))


def test_each_test_alone_fits_colbys_stackers() -> None:
    """The boards are app-only; one test at a time needs at most his 20 + 9 stackers."""
    tiles = PRO_VERTICAL_STARTER_SET.tiles
    most = 2 * tiles[TileKind.STACKER] + tiles[TileKind.STACKER_SMALL]
    assert max(drop for plan in PLANS for _, drop in plan.tests) <= most


def test_the_manifest_holds_every_prediction_and_no_code_without_upload(tmp_path) -> None:
    path = prl.write_board(prl.EDGE_PLAN, tmp_path, corpus=tmp_path / "no-corpus")
    manifest = json.loads(path.read_text())
    tests = {(t["cells"], t["drop"]): t for b in manifest["boards"] for t in b["tests"]}
    assert set(tests) == set(prl.EDGE_PLAN.tests)
    assert all(set(t["predicts_drawn"]) == set(prl.CANDIDATES) for t in tests.values())
    assert set(tests[(2, 36)]["length_region"]) == {"drawn", "not_drawn"}
    assert tests[(3, 27)]["length_region"] == {"not_drawn": [12.075, 12.647]}
    assert manifest["fitted_numbers"] == dict(prl.FITTED)
    assert all("code" not in b for b in manifest["boards"])
    for b in manifest["boards"]:
        data = (tmp_path / b["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == b["sha256"]


def test_gap_reads_a_cannon_port_at_exactly_16_past() -> None:
    """A vertical cannon's port puts a rail at 20.9999998: still 16 past, not 15."""
    rail = prl.Rail(2, prl.End(TileKind.CURVE, "baseplate", 20.9999998),
                    prl.End(TileKind.CURVE, "baseplate", 0.0), True)
    assert prl.by_gap(rail)


@pytest.mark.integration
@needs_frames
def test_the_judge_reads_s58_t29s_boards_as_the_table_says() -> None:
    """Trail and pad head agree on every test, and both match T21_DRAWN."""
    manifest = json.loads((prl.OUT_DIR / prl.T21_PLAN.manifest).read_text())
    lines = [s for s in prl.judge(manifest, FRAMES) if s.startswith("  ")]
    assert len(lines) == len(prl.T21_PLAN.tests)
    assert not [s for s in lines if "disagree" in s]
    drawn = {s.split(":")[0].strip() for s in lines if ": drawn;" in s}
    assert drawn == {f"L{n}d{d}dir0" for n, d in prl.T21_DRAWN}


@pytest.mark.integration
@needs_corpus
def test_on_the_corpus_the_survivors_refuse_two_rails_in_one_course() -> None:
    rails = prl.corpus_rails()
    past = [r for *_, r in rails if not prl.by_height(r)]
    assert len(rails) == 15793 and len(past) == 14
    for rule in (prl.LENGTH_LOW, prl.LENGTH_HIGH):
        refused = sorted((c, i) for c, i, r in rails if not rule(r))
        assert refused == [("PIY8D8HQN4", 86), ("PIY8D8HQN4", 95)]


@pytest.mark.integration
@needs_corpus
def test_ec5s_two_rails_join_the_table_and_move_nothing() -> None:
    known, fit = prl.live_fit()
    assert len(known) == 39
    assert (round(fit[0].cell, 3), round(fit[-1].cell, 3)) == (12.075, 12.647)
    assert all(prl.LENGTH_LOW(k.rail) is k.drawn for k in known)
