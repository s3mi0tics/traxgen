"""Tests for the validator — types, entry points, and registered rules.

Path: traxgen/tests/test_validator.py
"""

from __future__ import annotations

from pathlib import Path

import pytest

from traxgen.domain import (
    CellConstructionData,
    Course,
    CourseMetaData,
    LayerConstructionData,
    PillarConstructionData,
    RailConstructionData,
    RailConstructionExitIdentifier,
    SaveDataHeader,
    TileTowerConstructionData,
    TileTowerTreeNodeData,
    WallBalconyConstructionData,
    WallConstructionData,
    WallCoordinate,
)
from traxgen.hex import HexVector
from traxgen.inventory import (
    CORE_STARTER_SET,
    PRO_VERTICAL_STARTER_SET,
    Inventory,
    PillarKind,
    WallKind,
)
from traxgen.types import (
    CourseElementGeneration,
    CourseKind,
    CourseSaveDataVersion,
    LayerKind,
    ObjectiveKind,
    RailKind,
    TileKind,
    WallSide,
)
from traxgen.validator import (
    Location,
    Rule,
    Severity,
    ValidationError,
    Violation,
    validate,
    validate_strict,
)

# --- Builders -------------------------------------------------------------

_ORIGIN = HexVector(y=0, x=0)
_EAST = HexVector(y=0, x=1)


def _empty_course() -> Course:
    """Minimal valid Course with no layers/rails/pillars/walls."""
    return Course(
        header=SaveDataHeader(guid=0, version=CourseSaveDataVersion.POWER_2022),
        meta_data=CourseMetaData(
            creation_timestamp=0,
            title="",
            order_number=-1,
            course_kind=CourseKind.CUSTOM,
            objective_kind=ObjectiveKind.NONE,
            difficulty=0,
            completed=False,
        ),
        layer_construction_data=(),
        rail_construction_data=(),
        pillar_construction_data=(),
        generation=CourseElementGeneration.POWER,
        wall_construction_data=(),
    )


def _tile(kind: TileKind, *, h: int = 0, rot: int = 0) -> TileTowerConstructionData:
    """Build a minimal TileTowerConstructionData for the given TileKind."""
    return TileTowerConstructionData(
        kind=kind,
        height_in_small_stacker=h,
        hex_rotation=rot,
    )


def _node(
    kind: TileKind, *, index: int = 0, h: int = 0,
    children: tuple[TileTowerTreeNodeData, ...] = (),
) -> TileTowerTreeNodeData:
    """Build a tree node wrapping a tile of the given kind."""
    return TileTowerTreeNodeData(
        index=index,
        construction_data=_tile(kind, h=h),
        children=children,
    )


def _cell(kind: TileKind, *, y: int = 0, x: int = 0) -> CellConstructionData:
    """Build a cell at (y, x) containing a single-tile tree."""
    return CellConstructionData(
        local_hex_position=HexVector(y=y, x=x),
        tree_node_data=_node(kind),
    )


def _cell_with_h(
    kind: TileKind, *, h: int, y: int = 0, x: int = 0,
) -> CellConstructionData:
    """Build a cell at (y, x) containing a single tile with the given h value."""
    return CellConstructionData(
        local_hex_position=HexVector(y=y, x=x),
        tree_node_data=_node(kind, h=h),
    )


def _layer(
    *cells: CellConstructionData, layer_id: int = 0,
    kind: LayerKind = LayerKind.BASE_LAYER,
    world_hex_position: HexVector = _ORIGIN,
) -> LayerConstructionData:
    """Build a layer from the given cells."""
    return LayerConstructionData(
        layer_id=layer_id,
        layer_kind=kind,
        layer_height=0.0,
        world_hex_position=world_hex_position,
        cell_construction_datas=cells,
    )


def _course_with(
    *layers: LayerConstructionData,
    walls: tuple[WallConstructionData, ...] = (),
    rails: tuple[RailConstructionData, ...] = (),
    pillars: tuple[PillarConstructionData, ...] = (),
) -> Course:
    """Build a course with the given layers and optional walls/rails/pillars."""
    return Course(
        header=SaveDataHeader(guid=0, version=CourseSaveDataVersion.POWER_2022),
        meta_data=CourseMetaData(
            creation_timestamp=0, title="", order_number=-1,
            course_kind=CourseKind.CUSTOM, objective_kind=ObjectiveKind.NONE,
            difficulty=0, completed=False,
        ),
        layer_construction_data=layers,
        rail_construction_data=rails,
        pillar_construction_data=pillars,
        generation=CourseElementGeneration.POWER,
        wall_construction_data=walls,
    )


# --- Type construction ----------------------------------------------------

def test_violation_construction_without_location() -> None:
    v = Violation(Severity.ERROR, Rule.INVENTORY_BUDGET_TILES, "test")
    assert v.severity is Severity.ERROR
    assert v.rule is Rule.INVENTORY_BUDGET_TILES
    assert v.message == "test"
    assert v.location is None


def test_violation_construction_with_location() -> None:
    loc = Location(layer_id=0)
    v = Violation(Severity.WARNING, Rule.CELL_COLLISION, "x", location=loc)
    assert v.location is loc


def test_severity_ordering() -> None:
    """ERROR > WARNING so severity filtering works as expected."""
    assert Severity.ERROR > Severity.WARNING


def test_location_all_fields_optional() -> None:
    loc = Location()
    assert loc.layer_id is None
    assert loc.hex_position is None
    assert loc.retainer_id is None
    assert loc.rail_index is None
    assert loc.pillar_index is None


def test_rule_values_are_unique() -> None:
    values = [r.value for r in Rule]
    assert len(values) == len(set(values))


# --- ValidationError ------------------------------------------------------

def test_validation_error_carries_violations() -> None:
    v = Violation(Severity.ERROR, Rule.CELL_COLLISION, "bang")
    exc = ValidationError([v])
    assert exc.violations == [v]
    assert "bang" in str(exc)


def test_validation_error_is_raisable() -> None:
    v = Violation(Severity.ERROR, Rule.INVENTORY_BUDGET_TILES, "x")
    with pytest.raises(ValidationError) as info:
        raise ValidationError([v])
    assert info.value.violations == [v]


# --- Entry points, empty course ------------------------------------------

def test_validate_flags_missing_starter_and_goal_on_empty_course() -> None:
    """An empty course is missing both a starter and a goal — fundamental requirements.

    An empty course has no placed pieces, so no budget rule fires. The only
    violations come from MISSING_STARTER_OR_GOAL — two of them, one for the
    missing starter, one for the missing goal.
    """
    violations = validate(_empty_course(), CORE_STARTER_SET)
    assert len(violations) == 2
    assert all(v.rule is Rule.MISSING_STARTER_OR_GOAL for v in violations)


def test_validate_strict_raises_for_empty_course() -> None:
    """An empty course fails MISSING_STARTER_OR_GOAL; strict mode raises."""
    with pytest.raises(ValidationError):
        validate_strict(_empty_course(), CORE_STARTER_SET)


# --- INVENTORY_BUDGET_TILES -----------------------------------------------

def _budget_tiles_violations(violations: list[Violation]) -> list[Violation]:
    """Filter to just INVENTORY_BUDGET_TILES violations."""
    return [v for v in violations if v.rule is Rule.INVENTORY_BUDGET_TILES]


def test_budget_tiles_under_limit_passes() -> None:
    """Exactly-at-budget placement (1 starter, 28 curves) produces no tiles violations."""
    cells = [_cell(TileKind.STARTER, y=0, x=0)]
    cells += [_cell(TileKind.CURVE, y=i, x=0) for i in range(1, 29)]
    course = _course_with(_layer(*cells))
    assert _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_tiles_single_overrun_fires_once() -> None:
    """29 curves against a 28-curve budget fires one tiles violation, no more."""
    cells = [_cell(TileKind.CURVE, y=i, x=0) for i in range(29)]
    course = _course_with(_layer(*cells))
    violations = _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.INVENTORY_BUDGET_TILES
    assert v.severity is Severity.ERROR
    assert "CURVE" in v.message
    assert "29" in v.message
    assert "28" in v.message


def test_budget_tiles_piece_not_in_inventory_is_overrun() -> None:
    """Placing a piece absent from inventory (VOLCANO in PRO) trips the rule (budget = 0)."""
    course = _course_with(_layer(_cell(TileKind.VOLCANO)))
    violations = _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert violations[0].rule is Rule.INVENTORY_BUDGET_TILES
    assert "VOLCANO" in violations[0].message


def test_budget_tiles_counts_tiles_in_stacked_tree() -> None:
    """Tiles stacked as children also count against the budget."""
    # Single cell with 29 CURVEs stacked in one tree (parent + 28 children).
    stack = _node(TileKind.CURVE, index=0, children=tuple(
        _node(TileKind.CURVE, index=i) for i in range(1, 29)
    ))
    cell = CellConstructionData(
        local_hex_position=HexVector(y=0, x=0),
        tree_node_data=stack,
    )
    course = _course_with(_layer(cell))
    violations = _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "CURVE" in violations[0].message


def test_budget_tiles_counts_tiles_in_balcony_cells() -> None:
    """Tiles placed in wall-balcony cells also count against the budget."""
    # 28 curves on the baseplate (at budget) + 1 in a balcony → over budget.
    base_cells = [_cell(TileKind.CURVE, y=i, x=0) for i in range(28)]
    balcony_cell = CellConstructionData(
        local_hex_position=HexVector(y=99, x=99),
        tree_node_data=_node(TileKind.CURVE),
    )
    wall = WallConstructionData(
        lower_stacker_tower_1_retainer_id=0,
        lower_stacker_tower_1_local_hex_pos=HexVector(y=0, x=0),
        lower_stacker_tower_2_retainer_id=1,
        lower_stacker_tower_2_local_hex_pos=HexVector(y=1, x=0),
        balcony_construction_datas=(
            WallBalconyConstructionData(
                retainer_id=42,
                wall_side=WallSide.WEST,
                wall_coordinate=WallCoordinate(column=0, row=0),
                cell_construction_data=balcony_cell,
            ),
        ),
    )
    course = _course_with(_layer(*base_cells), walls=(wall,))
    violations = _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "CURVE" in violations[0].message
    assert "29" in violations[0].message


# --- Baseplate sub-check --------------------------------------------------
#
# Both LayerKind.BASE_LAYER and LayerKind.BASE_LAYER_PIECE count as
# baseplates. See docs/refs/layer-kinds-and-world-coords.md for the
# "all base plates" rationale from the Rust doc-comment and the
# "when to revisit" conditions.

def test_budget_tiles_baseplate_overrun() -> None:
    """5 BASE_LAYER layers vs budget of 4 fires one violation."""
    layers = tuple(_layer(layer_id=i, kind=LayerKind.BASE_LAYER) for i in range(5))
    course = _course_with(*layers)
    violations = _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.INVENTORY_BUDGET_TILES
    assert "Baseplate" in v.message
    assert "5" in v.message
    assert "4" in v.message


def test_budget_tiles_baseplate_piece_counts_same_as_base_layer() -> None:
    """BASE_LAYER_PIECE layers count as baseplates (flipped from v1 behavior).

    Original v1 baseplate sub-check only counted LayerKind.BASE_LAYER. The
    GDZJZA3J3T fixture exposed that as wrong: its 15 baseplates are all
    BASE_LAYER_PIECE and the check was returning zero. Both kinds now
    count per the "all base plates" plural in the Rust layer_height
    doc-comment. See docs/refs/layer-kinds-and-world-coords.md.
    """
    layers = tuple(
        _layer(layer_id=100 + i, kind=LayerKind.BASE_LAYER_PIECE) for i in range(5)
    )
    course = _course_with(*layers)
    violations = _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.INVENTORY_BUDGET_TILES
    assert "Baseplate" in v.message
    assert "5" in v.message
    assert "4" in v.message


def test_budget_tiles_baseplate_counts_mixed_kinds() -> None:
    """A mix of BASE_LAYER and BASE_LAYER_PIECE all count together.

    Sanity check that both kinds contribute to the same single budget.
    Not expected in practice (PRO-era fixtures are pure BASE_LAYER_PIECE,
    Core-era likely pure BASE_LAYER), but the rule shouldn't partition.
    """
    layers = (
        _layer(layer_id=1, kind=LayerKind.BASE_LAYER),
        _layer(layer_id=2, kind=LayerKind.BASE_LAYER),
        _layer(layer_id=3, kind=LayerKind.BASE_LAYER),
        _layer(layer_id=101, kind=LayerKind.BASE_LAYER_PIECE),
        _layer(layer_id=102, kind=LayerKind.BASE_LAYER_PIECE),
    )
    course = _course_with(*layers)
    violations = _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    # 3 + 2 = 5 total baseplates, budget 4 → one violation.
    assert len(violations) == 1
    v = violations[0]
    assert "Baseplate" in v.message
    assert "5" in v.message
    assert "4" in v.message


def test_budget_tiles_baseplate_piece_at_limit_passes() -> None:
    """Exactly 4 BASE_LAYER_PIECE layers — at PRO budget, no violation."""
    layers = tuple(
        _layer(layer_id=100 + i, kind=LayerKind.BASE_LAYER_PIECE) for i in range(4)
    )
    course = _course_with(*layers)
    assert _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_tiles_baseplate_non_baseplate_layers_do_not_count() -> None:
    """Non-baseplate LayerKinds (LARGE, SMALL, LARGE_GHOST) don't consume baseplate budget.

    GDZJZA3J3T has 4 LARGE_LAYER + 1 SMALL_LAYER + 15 BASE_LAYER_PIECE.
    Only the 15 baseplate-kinds should count; adding lots of clear layers
    must not falsely trip the baseplate budget.
    """
    # 4 real baseplates (at budget) + a pile of non-baseplate layers.
    baseplates = [
        _layer(layer_id=100 + i, kind=LayerKind.BASE_LAYER_PIECE) for i in range(4)
    ]
    clears = [
        _layer(layer_id=200, kind=LayerKind.LARGE_LAYER),
        _layer(layer_id=201, kind=LayerKind.LARGE_LAYER),
        _layer(layer_id=202, kind=LayerKind.LARGE_LAYER),
        _layer(layer_id=300, kind=LayerKind.SMALL_LAYER),
        _layer(layer_id=400, kind=LayerKind.LARGE_GHOST_LAYER),
    ]
    course = _course_with(*baseplates, *clears)
    # The levels are over the set's one transparent level (s55-t43); only the
    # baseplate count is this test's subject.
    assert [
        v for v in _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
        if v.message.startswith("Baseplate")
    ] == []


# --- Switch pool ----------------------------------------------------------

def test_budget_tiles_switch_pool_at_limit_passes() -> None:
    """2 SWITCH_LEFT + 0 SWITCH_RIGHT = exactly at pool size, no tiles violations."""
    course = _course_with(_layer(
        _cell(TileKind.SWITCH_LEFT, y=0, x=0),
        _cell(TileKind.SWITCH_LEFT, y=1, x=0),
    ))
    assert _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_tiles_switch_pool_exceeded() -> None:
    """2 SWITCH_LEFT + 1 SWITCH_RIGHT against pool of 2 fires one pool violation."""
    course = _course_with(_layer(
        _cell(TileKind.SWITCH_LEFT, y=0, x=0),
        _cell(TileKind.SWITCH_LEFT, y=1, x=0),
        _cell(TileKind.SWITCH_RIGHT, y=2, x=0),
    ))
    violations = _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    # Exactly one tiles violation — pool check, not per-kind (per-kind is skipped for switches).
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.INVENTORY_BUDGET_TILES
    assert "pool" in v.message.lower()
    assert "SWITCH_LEFT" in v.message
    assert "SWITCH_RIGHT" in v.message


def test_budget_tiles_switch_per_kind_not_reported() -> None:
    """Switches never produce per-kind violations, only pool violations."""
    # 3 SWITCH_LEFT against a kind-limit of 2 — would be per-kind violation
    # if we weren't skipping switches, plus a pool violation. We only want the pool one.
    course = _course_with(_layer(
        _cell(TileKind.SWITCH_LEFT, y=0, x=0),
        _cell(TileKind.SWITCH_LEFT, y=1, x=0),
        _cell(TileKind.SWITCH_LEFT, y=2, x=0),
    ))
    violations = _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "pool" in violations[0].message.lower()


# --- Multiple independent overruns ----------------------------------------

def test_budget_tiles_multiple_overruns_all_reported() -> None:
    """Per-kind violations are sorted by TileKind.value for deterministic output."""
    # STARTER budget is 1 → place 2. CURVE budget is 28 → place 29.
    # STARTER.value=1, CURVE.value=2, so STARTER violation comes first.
    cells = [
        _cell(TileKind.STARTER, y=0, x=0),
        _cell(TileKind.STARTER, y=0, x=1),
    ]
    cells += [_cell(TileKind.CURVE, y=1, x=i) for i in range(29)]
    course = _course_with(_layer(*cells))
    violations = _budget_tiles_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 2
    assert "STARTER" in violations[0].message
    assert "CURVE" in violations[1].message


def test_budget_tiles_strict_raises() -> None:
    """validate_strict raises ValidationError when budget violations exist."""
    course = _course_with(_layer(*[_cell(TileKind.CURVE, y=i) for i in range(29)]))
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    tiles_violations = [
        v for v in info.value.violations
        if v.rule is Rule.INVENTORY_BUDGET_TILES
    ]
    assert len(tiles_violations) == 1
    assert tiles_violations[0].rule is Rule.INVENTORY_BUDGET_TILES


# --- INVENTORY_BUDGET_STACKERS --------------------------------------------
#
# PRO Vertical budget: 20 large + 9 small = 49 small-stacker units capacity,
# 9 smalls available for odd-height stacks.

def _stacker_violations(violations: list[Violation]) -> list[Violation]:
    """Filter to just INVENTORY_BUDGET_STACKERS violations."""
    return [v for v in violations if v.rule is Rule.INVENTORY_BUDGET_STACKERS]


def test_budget_stackers_all_zero_heights_passes() -> None:
    """Many tiles with h=0 across the board → stacker rule doesn't fire."""
    # 28 curves at h=0 fits tile budget comfortably, stacker usage is 0.
    cells = [_cell(TileKind.CURVE, y=i, x=0) for i in range(28)]
    course = _course_with(_layer(*cells))
    assert _stacker_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_stackers_at_total_capacity_passes() -> None:
    """49 units total, all even (no odd stacks) — exactly at capacity, no violations."""
    # Need stacks summing to 49 with zero odd-h stacks. 49 is odd, but the
    # rule only counts *per-stack* oddness, not total — actually wait, 49
    # can't be reached with all-even stacks (sum of evens is even). Use 48
    # units all-even: 24 stacks of h=2. That's under capacity; still no
    # violation. To test the at-capacity edge exactly, use e.g. 23 stacks
    # of h=2 (46) + 3 stacks of h=1 (3 units, 3 odd): total 49 = capacity,
    # 3 odd <= 9 smalls. Passes both checks at the edge.
    cells = [
        _cell_with_h(TileKind.CURVE, h=2, y=0, x=i) for i in range(23)
    ]
    cells += [
        _cell_with_h(TileKind.CURVE, h=1, y=1, x=i) for i in range(3)
    ]
    course = _course_with(_layer(*cells))
    assert _stacker_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_stackers_total_overrun_only() -> None:
    """50 units total, all even (0 odd stacks) — total fails, parity passes."""
    # 25 stacks of h=2 = 50 units, 0 odd. Over capacity (49).
    cells = [_cell_with_h(TileKind.CURVE, h=2, y=0, x=i) for i in range(25)]
    course = _course_with(_layer(*cells))
    violations = _stacker_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.INVENTORY_BUDGET_STACKERS
    assert v.severity is Severity.ERROR
    assert "50" in v.message
    assert "49" in v.message
    assert "Stacker budget exceeded" in v.message


def test_budget_stackers_parity_overrun_only() -> None:
    """10 stacks of h=1 = 10 units (under capacity), 10 odd (over 9 smalls)."""
    cells = [_cell_with_h(TileKind.CURVE, h=1, y=0, x=i) for i in range(10)]
    course = _course_with(_layer(*cells))
    violations = _stacker_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.INVENTORY_BUDGET_STACKERS
    assert "10" in v.message
    assert "9" in v.message
    assert "Small stacker shortfall" in v.message


def test_budget_stackers_both_overruns_reported() -> None:
    """Total > 49 AND odd_count > 9 → both violations emitted."""
    # 10 stacks of h=11 (odd): total 110, odd_count 10. Breaks both checks.
    cells = [_cell_with_h(TileKind.CURVE, h=11, y=0, x=i) for i in range(10)]
    course = _course_with(_layer(*cells))
    violations = _stacker_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 2
    messages = [v.message for v in violations]
    assert any("Stacker budget exceeded" in m for m in messages)
    assert any("Small stacker shortfall" in m for m in messages)


def test_budget_stackers_counts_heights_on_stacked_children() -> None:
    """h values on child nodes count toward the sum, not just roots."""
    # Single cell: pillar(h=2) → curve(h=48). Total 50 > 49 capacity.
    tree = _node(TileKind.STACKER_TOWER_CLOSED, index=0, h=2, children=(
        _node(TileKind.CURVE, index=1, h=48),
    ))
    cell = CellConstructionData(
        local_hex_position=HexVector(y=0, x=0),
        tree_node_data=tree,
    )
    course = _course_with(_layer(cell))
    violations = _stacker_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "Stacker budget exceeded" in violations[0].message
    assert "50" in violations[0].message


def test_budget_stackers_counts_heights_in_balcony_cells() -> None:
    """h values on tiles in balcony-mounted cells count too."""
    # 24 curves at h=2 on baseplate = 48 units, 0 odd. Balcony-mounted curve
    # at h=2 pushes total to 50, triggering total overrun.
    base_cells = [_cell_with_h(TileKind.CURVE, h=2, y=i, x=0) for i in range(24)]
    balcony_cell = CellConstructionData(
        local_hex_position=HexVector(y=99, x=99),
        tree_node_data=_node(TileKind.CURVE, h=2),
    )
    wall = WallConstructionData(
        lower_stacker_tower_1_retainer_id=0,
        lower_stacker_tower_1_local_hex_pos=HexVector(y=0, x=0),
        lower_stacker_tower_2_retainer_id=1,
        lower_stacker_tower_2_local_hex_pos=HexVector(y=1, x=0),
        balcony_construction_datas=(
            WallBalconyConstructionData(
                retainer_id=42,
                wall_side=WallSide.WEST,
                wall_coordinate=WallCoordinate(column=0, row=0),
                cell_construction_data=balcony_cell,
            ),
        ),
    )
    course = _course_with(_layer(*base_cells), walls=(wall,))
    violations = _stacker_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "50" in violations[0].message


def test_budget_stackers_pillar_h_counts_as_stack() -> None:
    """A pillar with h>0 counts as a stack like any other tree node (no kind exceptions)."""
    # 10 pillars, each with h=1 (cells are independent so no tree nesting needed).
    # Total 10 units (under capacity), but 10 odd stacks (over 9 smalls).
    cells = [_cell_with_h(TileKind.STACKER_TOWER_CLOSED, h=1, y=0, x=i) for i in range(10)]
    course = _course_with(_layer(*cells))
    violations = _stacker_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "Small stacker shortfall" in violations[0].message
    assert "10" in violations[0].message


def test_budget_stackers_zero_h_does_not_count_as_stack() -> None:
    """h=0 tiles must not be counted as 'even stacks' (they're not stacks at all)."""
    # 50 tiles at h=0. If h=0 counted as an even stack, total would still be 0
    # (fine) and odd_count would be 0 (fine). So this test is really about
    # ensuring the behavior is correct for the boundary: no false positives
    # from zero-height placements.
    cells = [_cell(TileKind.CURVE, y=0, x=i) for i in range(28)]
    course = _course_with(_layer(*cells))
    assert _stacker_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_stackers_strict_raises() -> None:
    """validate_strict raises when stacker violations exist."""
    cells = [_cell_with_h(TileKind.CURVE, h=2, y=0, x=i) for i in range(25)]
    course = _course_with(_layer(*cells))
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    stacker_violations = [
        v for v in info.value.violations
        if v.rule is Rule.INVENTORY_BUDGET_STACKERS
    ]
    assert len(stacker_violations) == 1


# --- INVENTORY_BUDGET_STRUCTURAL -------------------------------------------
#
# PRO Vertical structural budget:
#   Pillars: 8 CLOSED + 4 OPENED
#   Walls:   1 SHORT + 2 MEDIUM + 2 LONG
#   Balconies: 16 single + 4 double

def _structural_violations(violations: list[Violation]) -> list[Violation]:
    """Filter to just INVENTORY_BUDGET_STRUCTURAL violations."""
    return [v for v in violations if v.rule is Rule.INVENTORY_BUDGET_STRUCTURAL]


def _wall(
    *, tower1: HexVector, tower2: HexVector,
    balconies: tuple[WallBalconyConstructionData, ...] = (),
    retainer_1: int = 0, retainer_2: int = 0,
) -> WallConstructionData:
    """Build a wall between two tower positions with optional balconies; one retainer by default."""
    return WallConstructionData(
        lower_stacker_tower_1_retainer_id=retainer_1,
        lower_stacker_tower_1_local_hex_pos=tower1,
        lower_stacker_tower_2_retainer_id=retainer_2,
        lower_stacker_tower_2_local_hex_pos=tower2,
        balcony_construction_datas=balconies,
    )


def test_budget_structural_empty_passes() -> None:
    """A course with no structural pieces has no structural violations."""
    course = _course_with(_layer(_cell(TileKind.CURVE, y=0, x=0)))
    assert _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_structural_pillar_closed_overrun() -> None:
    """9 CLOSED pillars against PRO Vertical budget of 8 fires one violation."""
    cells = [_cell(TileKind.STACKER_TOWER_CLOSED, y=0, x=i) for i in range(9)]
    course = _course_with(_layer(*cells))
    violations = _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.INVENTORY_BUDGET_STRUCTURAL
    assert v.severity is Severity.ERROR
    assert "CLOSED" in v.message
    assert "9" in v.message
    assert "8" in v.message


def test_budget_structural_pillar_opened_overrun() -> None:
    """5 OPENED pillars against PRO Vertical budget of 4 fires one violation."""
    cells = [_cell(TileKind.STACKER_TOWER_OPENED, y=0, x=i) for i in range(5)]
    course = _course_with(_layer(*cells))
    violations = _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "OPENED" in violations[0].message


def test_budget_structural_pillars_at_limit_pass() -> None:
    """Exactly 8 CLOSED and 4 OPENED pillars — at budget, no violations."""
    closed = [_cell(TileKind.STACKER_TOWER_CLOSED, y=0, x=i) for i in range(8)]
    opened = [_cell(TileKind.STACKER_TOWER_OPENED, y=1, x=i) for i in range(4)]
    course = _course_with(_layer(*closed, *opened))
    assert _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_structural_pillars_counted_in_stacked_trees() -> None:
    """Pillars nested as children of other tree nodes still count."""
    # 8 root CLOSED pillars + 1 child CLOSED pillar = 9 CLOSED → over budget.
    root_with_child = _node(TileKind.STACKER_TOWER_CLOSED, index=0, children=(
        _node(TileKind.STACKER_TOWER_CLOSED, index=1),
    ))
    cell_nested = CellConstructionData(
        local_hex_position=HexVector(y=99, x=99),
        tree_node_data=root_with_child,
    )
    other_cells = [_cell(TileKind.STACKER_TOWER_CLOSED, y=0, x=i) for i in range(7)]
    course = _course_with(_layer(*other_cells, cell_nested))
    violations = _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "CLOSED" in violations[0].message


def test_budget_structural_wall_short_inferred_from_distance_two() -> None:
    """A wall with endpoints 2 hexes apart is SHORT; PRO budget is 1."""
    # 2 SHORT walls → over budget (1).
    wall_1 = _wall(tower1=HexVector(y=0, x=0), tower2=HexVector(y=0, x=2))
    wall_2 = _wall(tower1=HexVector(y=2, x=0), tower2=HexVector(y=2, x=2))
    course = _course_with(_layer(), walls=(wall_1, wall_2))
    violations = _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "SHORT" in violations[0].message
    assert "2" in violations[0].message
    assert "1" in violations[0].message


def test_budget_structural_wall_medium_inferred_from_distance_three() -> None:
    """A wall with endpoints 3 hexes apart is MEDIUM; PRO budget is 2."""
    # 3 MEDIUM walls → over budget (2).
    walls = tuple(
        _wall(
            tower1=HexVector(y=i, x=0),
            tower2=HexVector(y=i, x=3),
        )
        for i in range(3)
    )
    course = _course_with(_layer(), walls=walls)
    violations = _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "MEDIUM" in violations[0].message


def test_budget_structural_wall_long_inferred_from_distance_four() -> None:
    """A wall with endpoints 4 hexes apart is LONG; PRO budget is 2."""
    # 3 LONG walls → over budget (2).
    walls = tuple(
        _wall(
            tower1=HexVector(y=i, x=0),
            tower2=HexVector(y=i, x=4),
        )
        for i in range(3)
    )
    course = _course_with(_layer(), walls=walls)
    violations = _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "LONG" in violations[0].message


def test_budget_structural_wall_across_retainers_is_measured_in_world_cells() -> None:
    """Towers on two plates: local positions 0 apart, world positions 4 apart -> LONG.

    919 of 1,161 corpus walls have their towers on different retainers (s52-t11);
    their local distance says nothing on its own.
    """
    plate_a = _layer(layer_id=100, world_hex_position=HexVector(y=0, x=0))
    plate_b = _layer(layer_id=200, world_hex_position=HexVector(y=0, x=4))
    walls = tuple(
        _wall(tower1=HexVector(y=i, x=0), tower2=HexVector(y=i, x=0),
              retainer_1=100, retainer_2=200)
        for i in range(3)
    )
    course = _course_with(plate_a, plate_b, walls=walls)
    violations = _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "LONG" in violations[0].message


def test_budget_structural_wall_unmappable_distance_silently_skipped() -> None:
    """Walls with hex distance outside {2,3,4} don't count toward any wall budget."""
    # A wall spanning 5 hexes — not a valid wall length. Should be ignored,
    # not double-counted as a LONG. Budget is 2 LONG walls; we add 2 LONG +
    # 1 unmappable. Total valid LONG = 2, at budget, no violation.
    long_walls = tuple(
        _wall(tower1=HexVector(y=i, x=0), tower2=HexVector(y=i, x=4))
        for i in range(2)
    )
    bogus_wall = _wall(tower1=HexVector(y=10, x=0), tower2=HexVector(y=10, x=5))
    course = _course_with(_layer(), walls=(*long_walls, bogus_wall))
    assert _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_structural_single_balcony_overrun() -> None:
    """17 mounted single balconies against PRO budget of 16 fires one violation."""
    # One wall with 17 mounted balcony cells. Use distance 2 so wall-length
    # inference picks SHORT (PRO has 1 SHORT budget → 1 wall fits).
    mounted = tuple(
        WallBalconyConstructionData(
            retainer_id=100 + i,
            wall_side=WallSide.WEST,
            wall_coordinate=WallCoordinate(column=i, row=0),
            cell_construction_data=CellConstructionData(
                local_hex_position=HexVector(y=i, x=0),
                tree_node_data=_node(TileKind.CURVE),
            ),
        )
        for i in range(17)
    )
    wall = _wall(
        tower1=HexVector(y=0, x=0),
        tower2=HexVector(y=0, x=2),
        balconies=mounted,
    )
    course = _course_with(_layer(), walls=(wall,))
    violations = _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert "Single balcony" in v.message
    assert "17" in v.message
    assert "16" in v.message


def test_budget_structural_empty_balcony_slots_do_not_count() -> None:
    """Balcony slots with cell_construction_data=None don't consume inventory."""
    # 20 empty balcony slots on a SHORT wall. Should not trip 16-balcony limit.
    empty_slots = tuple(
        WallBalconyConstructionData(
            retainer_id=100 + i,
            wall_side=WallSide.WEST,
            wall_coordinate=WallCoordinate(column=i, row=0),
            cell_construction_data=None,
        )
        for i in range(20)
    )
    wall = _wall(
        tower1=HexVector(y=0, x=0),
        tower2=HexVector(y=0, x=2),
        balconies=empty_slots,
    )
    course = _course_with(_layer(), walls=(wall,))
    assert _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_structural_double_balcony_overrun() -> None:
    """5 DOUBLE_BALCONY tree nodes against PRO budget of 4 fires one violation."""
    cells = [_cell(TileKind.DOUBLE_BALCONY, y=0, x=i) for i in range(5)]
    course = _course_with(_layer(*cells))
    violations = _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert "Double balcony" in v.message
    assert "5" in v.message
    assert "4" in v.message


def test_budget_structural_multiple_overruns_all_reported() -> None:
    """Independent structural overruns each get their own violation."""
    # 9 CLOSED pillars (over 8), 5 DOUBLE_BALCONY (over 4), all in one course.
    closed = [_cell(TileKind.STACKER_TOWER_CLOSED, y=0, x=i) for i in range(9)]
    doubles = [_cell(TileKind.DOUBLE_BALCONY, y=1, x=i) for i in range(5)]
    course = _course_with(_layer(*closed, *doubles))
    violations = _structural_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 2
    messages = [v.message for v in violations]
    assert any("CLOSED" in m for m in messages)
    assert any("Double balcony" in m for m in messages)


def test_budget_structural_pillars_do_not_trip_tiles_rule() -> None:
    """Structural tile kinds are skipped in the tiles per-kind budget check."""
    # Place pillars at limit in a Core-inventory context (zero structural budget).
    # Without the structural-kinds skip in the tiles rule, this would emit
    # false-positive 'piece not in inventory' violations for each pillar.
    cells = [_cell(TileKind.STACKER_TOWER_CLOSED, y=0, x=0)]
    course = _course_with(_layer(*cells))
    violations = validate(course, CORE_STARTER_SET)
    # Tiles rule should not fire for the pillar (structural kind skipped).
    tile_violations = [v for v in violations if v.rule is Rule.INVENTORY_BUDGET_TILES]
    assert tile_violations == []
    # Structural rule should fire because CORE has zero pillar budget.
    structural_violations = _structural_violations(violations)
    assert len(structural_violations) == 1
    assert "CLOSED" in structural_violations[0].message


def test_budget_structural_strict_raises() -> None:
    """validate_strict raises when structural violations exist."""
    cells = [_cell(TileKind.STACKER_TOWER_CLOSED, y=0, x=i) for i in range(9)]
    course = _course_with(_layer(*cells))
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    structural = [
        v for v in info.value.violations
        if v.rule is Rule.INVENTORY_BUDGET_STRUCTURAL
    ]
    assert len(structural) == 1


# --- INVENTORY_BUDGET_RAILS ------------------------------------------------
#
# PRO Vertical rail budget:
#   STRAIGHT pool: 18 total (9 SHORT + 6 MEDIUM + 3 LONG by length)
#   Bernoulli: 3 LEFT + 3 RIGHT + 2 STRAIGHT
#
# Cross-retainer STRAIGHT rails have their span computed via world-coord
# math: each endpoint's retainer gets its world position (layer world +
# cell local for tile retainers; layer world directly for layer retainers),
# then the rail's world distance is computed. Rails touching balcony
# retainers are still skipped — balcony world-coord resolution is deferred.
# See docs/refs/layer-kinds-and-world-coords.md.

def _rail_violations(violations: list[Violation]) -> list[Violation]:
    """Filter to just INVENTORY_BUDGET_RAILS violations."""
    return [v for v in violations if v.rule is Rule.INVENTORY_BUDGET_RAILS]


def _rail(
    kind: RailKind,
    *, p1: HexVector, p2: HexVector,
    retainer_1: int = 0, retainer_2: int = 0,
) -> RailConstructionData:
    """Build a rail between two endpoints at cell-local positions p1 and p2."""
    return RailConstructionData(
        exit_1_identifier=RailConstructionExitIdentifier(
            retainer_id=retainer_1,
            cell_local_hex_pos=p1,
            side_hex_rot=0,
            exit_local_pos_y=0.0,
        ),
        exit_2_identifier=RailConstructionExitIdentifier(
            retainer_id=retainer_2,
            cell_local_hex_pos=p2,
            side_hex_rot=0,
            exit_local_pos_y=0.0,
        ),
        rail_kind=kind,
    )


def _straight(distance: int, *, offset: int = 0) -> RailConstructionData:
    """Build a STRAIGHT rail spanning `distance` hexes. `offset` disambiguates multiple rails."""
    return _rail(
        RailKind.STRAIGHT,
        p1=HexVector(y=offset, x=0),
        p2=HexVector(y=offset, x=distance),
    )


def test_budget_rails_empty_passes() -> None:
    """Course with no rails has no rail violations."""
    course = _course_with(_layer(_cell(TileKind.CURVE, y=0, x=0)))
    assert _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_rails_under_budget_passes() -> None:
    """A modest sprinkling of rails, all within budget, produces no violations."""
    rails = (
        _straight(2, offset=0),  # SHORT
        _straight(3, offset=1),  # MEDIUM
        _straight(4, offset=2),  # LONG
        _rail(RailKind.BERNOULLI_SMALL_LEFT,
              p1=HexVector(y=10, x=0), p2=HexVector(y=10, x=1)),
    )
    course = _course_with(_layer(), rails=rails)
    assert _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_rails_per_kind_bernoulli_overrun() -> None:
    """4 BERNOULLI_SMALL_LEFT against PRO budget of 3 fires one per-kind violation."""
    rails = tuple(
        _rail(RailKind.BERNOULLI_SMALL_LEFT,
              p1=HexVector(y=i, x=0), p2=HexVector(y=i, x=1))
        for i in range(4)
    )
    course = _course_with(_layer(), rails=rails)
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.INVENTORY_BUDGET_RAILS
    assert v.severity is Severity.ERROR
    assert "BERNOULLI_SMALL_LEFT" in v.message
    assert "4" in v.message
    assert "3" in v.message


def test_budget_rails_short_bucket_overrun() -> None:
    """10 distance-2 STRAIGHT rails against PRO budget of 9 SHORT fires bucket violation."""
    rails = tuple(_straight(2, offset=i) for i in range(10))
    course = _course_with(_layer(), rails=rails)
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    # STRAIGHT per-kind is 10/18 (fine). SHORT bucket is 10/9 (over).
    assert len(violations) == 1
    v = violations[0]
    assert "SHORT" in v.message
    assert "10" in v.message
    assert "9" in v.message


def test_budget_rails_medium_bucket_overrun() -> None:
    """7 distance-3 STRAIGHT rails against PRO budget of 6 MEDIUM fires bucket violation."""
    rails = tuple(_straight(3, offset=i) for i in range(7))
    course = _course_with(_layer(), rails=rails)
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "MEDIUM" in violations[0].message


def test_budget_rails_long_bucket_overrun() -> None:
    """4 distance-4 STRAIGHT rails against PRO budget of 3 LONG fires bucket violation."""
    rails = tuple(_straight(4, offset=i) for i in range(4))
    course = _course_with(_layer(), rails=rails)
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "LONG" in violations[0].message


def test_budget_rails_straight_per_kind_overrun_fires_independently() -> None:
    """19 STRAIGHT rails distributed across lengths so no bucket overruns.

    9 SHORT + 6 MEDIUM + 3 LONG = 18 at budget. Add a 10th SHORT and remove
    one MEDIUM — bucket stays fine? No, 10 SHORT overruns SHORT bucket too.
    This scenario is constructed to isolate the per-kind STRAIGHT check:
    go up in LONG-distance placements which our local metric handles fine.
    Actually: the per-kind STRAIGHT check compares placed vs inventory.rails[STRAIGHT]
    = 18. Each bucket has its own limit summing to 18, so hitting exactly 18
    STRAIGHT means every bucket is at its own limit (no over). 19 total means
    at least one bucket is over. The per-kind and bucket checks are not
    cleanly separable in PRO Vertical — they'd always fire together.
    """
    # 10 SHORT + 6 MEDIUM + 3 LONG = 19 STRAIGHT total.
    rails = (
        *(_straight(2, offset=i) for i in range(10)),
        *(_straight(3, offset=100 + i) for i in range(6)),
        *(_straight(4, offset=200 + i) for i in range(3)),
    )
    course = _course_with(_layer(), rails=rails)
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    # Expect both: per-kind STRAIGHT (19 > 18) and SHORT bucket (10 > 9).
    assert len(violations) == 2
    messages = [v.message for v in violations]
    assert any("STRAIGHT" in m and "SHORT" not in m for m in messages)
    assert any("SHORT" in m for m in messages)


def test_budget_rails_invalid_span_distance_zero() -> None:
    """A STRAIGHT rail with both endpoints at the same position has distance 0 — invalid."""
    bad = _rail(RailKind.STRAIGHT,
                p1=HexVector(y=0, x=0), p2=HexVector(y=0, x=0))
    course = _course_with(_layer(), rails=(bad,))
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.severity is Severity.ERROR
    assert "invalid span" in v.message
    assert "distance 0" in v.message
    assert v.location is not None
    assert v.location.rail_index == 0


def test_budget_rails_invalid_span_distance_five() -> None:
    """A STRAIGHT rail with distance 5 exceeds LONG's fixed span — invalid."""
    bad = _rail(RailKind.STRAIGHT,
                p1=HexVector(y=0, x=0), p2=HexVector(y=0, x=5))
    course = _course_with(_layer(), rails=(bad,))
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert "invalid span" in v.message
    assert "distance 5" in v.message


def test_budget_rails_invalid_span_distance_one() -> None:
    """Adjacent cells: no STRAIGHT rail joins them (none in 640 corpus courses, s52-t11)."""
    bad = _rail(RailKind.STRAIGHT,
                p1=HexVector(y=0, x=0), p2=HexVector(y=0, x=1))
    course = _course_with(_layer(), rails=(bad,))
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "distance 1" in violations[0].message


def test_budget_rails_distance_four_is_long() -> None:
    """Distance 4 is LONG: the corpus holds 2,522 of them, which the old {1,2,3} table refused."""
    rails = tuple(_straight(4, offset=i) for i in range(3))
    course = _course_with(_layer(), rails=rails)
    assert _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_budget_rails_multiple_invalid_spans_each_reported() -> None:
    """Each invalid STRAIGHT placement gets its own per-placement violation."""
    rails = (
        _rail(RailKind.STRAIGHT, p1=HexVector(y=0, x=0), p2=HexVector(y=0, x=1)),
        _rail(RailKind.STRAIGHT, p1=HexVector(y=1, x=0), p2=HexVector(y=1, x=5)),
        _rail(RailKind.STRAIGHT, p1=HexVector(y=2, x=0), p2=HexVector(y=2, x=0)),
    )
    course = _course_with(_layer(), rails=rails)
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 3
    assert all("invalid span" in v.message for v in violations)
    # Rail indices in Location should be 0, 1, 2.
    rail_indices = [v.location.rail_index for v in violations if v.location]
    assert rail_indices == [0, 1, 2]


def test_budget_rails_invalid_span_does_not_count_toward_buckets() -> None:
    """An invalid-span rail must not be bucketed and pass the bucket check."""
    # 9 valid SHORT (at budget) + 1 invalid-span rail.
    # Bucket check: SHORT = 9/9, fine. Invalid span: 1 violation. Total: 1.
    valid = tuple(_straight(2, offset=i) for i in range(9))
    bad = _rail(RailKind.STRAIGHT, p1=HexVector(y=0, x=0), p2=HexVector(y=0, x=5))
    course = _course_with(_layer(), rails=(*valid, bad))
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "invalid span" in violations[0].message


def test_budget_rails_strict_raises() -> None:
    """validate_strict raises when rail violations exist."""
    rails = tuple(
        _rail(RailKind.BERNOULLI_SMALL_LEFT,
              p1=HexVector(y=i, x=0), p2=HexVector(y=i, x=1))
        for i in range(4)
    )
    course = _course_with(_layer(), rails=rails)
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    rail_vs = [
        v for v in info.value.violations
        if v.rule is Rule.INVENTORY_BUDGET_RAILS
    ]
    assert len(rail_vs) == 1


# --- Cross-retainer STRAIGHT rails ----------------------------------------

def test_budget_rails_cross_retainer_balcony_retainer_is_skipped() -> None:
    """Cross-retainer STRAIGHT touching a balcony retainer is skipped from the sub-budget.

    Balcony retainers aren't resolved by _resolve_retainer_world_positions
    (balcony cells live in a wall's coordinate space, not a layer's).
    When either endpoint points to an unresolvable retainer — i.e. any
    retainer_id not declared by a layer or a tile — the rail skips the
    invalid-span and bucket checks. The rail still counts toward the
    per-kind STRAIGHT budget.

    This test uses retainer IDs 100/200 that aren't declared anywhere in
    the course, which exercises the same fallback path as a balcony
    retainer would: the helper has no mapping for those IDs, so we skip.

    Balcony world-coord resolution is deferred to a probe-first follow-up
    session — see docs/refs/layer-kinds-and-world-coords.md.
    """
    # A rail with cross-retainer endpoints pointing to unresolvable IDs
    # and a would-be invalid local span (5). Local distance wouldn't be
    # used anyway — the resolver lookup fails first.
    cross = _rail(
        RailKind.STRAIGHT,
        p1=HexVector(y=0, x=0), p2=HexVector(y=0, x=5),
        retainer_1=100, retainer_2=200,
    )
    course = _course_with(_layer(), rails=(cross,))
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert violations == [], f"Expected no rail violations, got: {violations}"


def test_budget_rails_cross_retainer_straight_valid_world_distance_passes() -> None:
    """Cross-retainer STRAIGHT with a valid world distance validates through the bucket path.

    Two layers with different world_hex_positions, each declaring a retainer.
    A rail connecting them computes world distance = 2 → MEDIUM, well
    within the 6-MEDIUM bucket budget. No violation.
    """
    # Layer A at world (0, 0), cell at local (0, 0) → world (0, 0).
    # Layer B at world (0, 2), cell at local (0, 0) → world (0, 2).
    # World distance between endpoints: 2 → MEDIUM.
    layer_a = _layer(
        _cell(TileKind.CURVE, y=0, x=0),
        layer_id=100,
        world_hex_position=HexVector(y=0, x=0),
    )
    layer_b = _layer(
        _cell(TileKind.CURVE, y=0, x=0),
        layer_id=200,
        world_hex_position=HexVector(y=0, x=2),
    )
    # Endpoint local positions are both (0, 0). Local distance = 0.
    # World distance = 2 (via resolver). Should validate as MEDIUM.
    cross = _rail(
        RailKind.STRAIGHT,
        p1=HexVector(y=0, x=0), p2=HexVector(y=0, x=0),
        retainer_1=100, retainer_2=200,
    )
    course = _course_with(layer_a, layer_b, rails=(cross,))
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert violations == [], f"Expected no rail violations, got: {violations}"


def test_budget_rails_cross_retainer_straight_invalid_world_distance_fires() -> None:
    """Cross-retainer STRAIGHT whose world distance is outside {1,2,3} fires invalid-span.

    Two layers far apart in world space. Previously (pre-unblock) this
    would have been silently skipped because the retainer IDs differed.
    Now the world distance gets computed and the bad span gets flagged.
    """
    # Layer A at world (0, 0), Layer B at world (0, 5). World distance = 5.
    layer_a = _layer(
        _cell(TileKind.CURVE, y=0, x=0),
        layer_id=100,
        world_hex_position=HexVector(y=0, x=0),
    )
    layer_b = _layer(
        _cell(TileKind.CURVE, y=0, x=0),
        layer_id=200,
        world_hex_position=HexVector(y=0, x=5),
    )
    cross = _rail(
        RailKind.STRAIGHT,
        p1=HexVector(y=0, x=0), p2=HexVector(y=0, x=0),
        retainer_1=100, retainer_2=200,
    )
    course = _course_with(layer_a, layer_b, rails=(cross,))
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert "invalid span" in v.message
    assert "distance 5" in v.message
    assert v.location is not None
    assert v.location.rail_index == 0


def _balcony_rail_course(side: WallSide, far: HexVector) -> Course:
    """A wall along East from (0,0) to (0,3), one balcony at column 0, a STRAIGHT rail to `far`."""
    balcony = WallBalconyConstructionData(
        retainer_id=500,
        wall_side=side,
        wall_coordinate=WallCoordinate(column=0, row=0),
        cell_construction_data=None,
    )
    wall = _wall(tower1=HexVector(y=0, x=0), tower2=HexVector(y=0, x=3),
                 balconies=(balcony,))
    rail = _rail(RailKind.STRAIGHT, p1=HexVector(y=0, x=0), p2=far,
                 retainer_1=500, retainer_2=0)
    return _course_with(_layer(), walls=(wall,), rails=(rail,))


@pytest.mark.parametrize(
    ("side", "balcony_cell"),
    [(WallSide.EAST, HexVector(y=-1, x=1)), (WallSide.WEST, HexVector(y=1, x=0))],
)
def test_budget_rails_balcony_end_is_measured(side: WallSide, balcony_cell: HexVector) -> None:
    """A balcony sits beside its wall's first cell, on its side (s52-t10): a rail 5 away is invalid.

    Before s52-t12 a rail touching a balcony was skipped, so this reported nothing.
    """
    far = HexVector(y=balcony_cell.y, x=balcony_cell.x + 5)
    violations = _rail_violations(validate(_balcony_rail_course(side, far),
                                           PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "distance 5" in violations[0].message
    near = HexVector(y=balcony_cell.y, x=balcony_cell.x + 2)
    assert _rail_violations(validate(_balcony_rail_course(side, near),
                                     PRO_VERTICAL_STARTER_SET)) == []


def test_budget_rails_cross_retainer_straight_counts_toward_bucket() -> None:
    """Cross-retainer STRAIGHT rails count in their length bucket (not skipped).

    7 cross-retainer MEDIUM rails between two world-distance-3 layers
    against PRO Vertical's 6-MEDIUM budget → one bucket overrun violation.
    Proves the unblock actually exercises the bucket check on cross-
    retainer rails, not just the invalid-span check.
    """
    # Two layers 3 hexes apart in world space → MEDIUM bucket.
    layer_a = _layer(
        _cell(TileKind.CURVE, y=0, x=0),
        layer_id=100,
        world_hex_position=HexVector(y=0, x=0),
    )
    layer_b = _layer(
        _cell(TileKind.CURVE, y=0, x=0),
        layer_id=200,
        world_hex_position=HexVector(y=0, x=3),
    )
    # 7 cross-retainer rails, each resolving to world distance 3 (MEDIUM).
    rails = tuple(
        _rail(
            RailKind.STRAIGHT,
            p1=HexVector(y=0, x=0), p2=HexVector(y=0, x=0),
            retainer_1=100, retainer_2=200,
        )
        for _ in range(7)
    )
    course = _course_with(layer_a, layer_b, rails=rails)
    violations = _rail_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert "MEDIUM" in v.message
    assert "7" in v.message
    assert "6" in v.message


# --- MISSING_STARTER_OR_GOAL ----------------------------------------------
#
# Fundamental requirement: the course must contain at least one starter
# tile and at least one goal tile. Starter/goal kinds are derived from
# PieceSpec.is_starter / is_goal in PIECE_CATALOG; with the current catalog,
# starters = {STARTER} and goals = {GOAL_BASIN, GOAL_RAIL}.

def _starter_goal_violations(violations: list[Violation]) -> list[Violation]:
    """Filter to just MISSING_STARTER_OR_GOAL violations."""
    return [v for v in violations if v.rule is Rule.MISSING_STARTER_OR_GOAL]


def test_starter_goal_both_present_passes() -> None:
    """A course with a STARTER and a GOAL_BASIN produces no starter/goal violations."""
    course = _course_with(_layer(
        _cell(TileKind.STARTER, y=0, x=0),
        _cell(TileKind.GOAL_BASIN, y=0, x=1),
    ))
    assert _starter_goal_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_starter_goal_missing_goal_only() -> None:
    """A course with a STARTER but no goal fires one violation for the missing goal."""
    course = _course_with(_layer(_cell(TileKind.STARTER, y=0, x=0)))
    violations = _starter_goal_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.MISSING_STARTER_OR_GOAL
    assert v.severity is Severity.ERROR
    assert "goal" in v.message.lower()
    # Message mentions both valid goal kinds.
    assert "GOAL_BASIN" in v.message
    assert "GOAL_RAIL" in v.message


def test_starter_goal_missing_starter_only() -> None:
    """A course with a goal but no starter fires one violation for the missing starter."""
    course = _course_with(_layer(_cell(TileKind.GOAL_BASIN, y=0, x=0)))
    violations = _starter_goal_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.MISSING_STARTER_OR_GOAL
    assert "starter" in v.message.lower()
    assert "STARTER" in v.message


def test_starter_goal_empty_course_fires_both() -> None:
    """An empty course fires two independent violations: one for starter, one for goal."""
    violations = _starter_goal_violations(validate(_empty_course(), PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 2
    messages_lower = [v.message.lower() for v in violations]
    assert any("starter" in m and "goal" not in m for m in messages_lower)
    assert any("goal" in m and "starter" not in m for m in messages_lower)


def test_starter_goal_goal_basin_satisfies_goal_requirement() -> None:
    """GOAL_BASIN (the 'landing' insert) is a valid goal piece."""
    course = _course_with(_layer(
        _cell(TileKind.STARTER, y=0, x=0),
        _cell(TileKind.GOAL_BASIN, y=0, x=1),
    ))
    assert _starter_goal_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_starter_goal_goal_rail_satisfies_goal_requirement() -> None:
    """GOAL_RAIL (the 'finish line') is a valid goal piece."""
    course = _course_with(_layer(
        _cell(TileKind.STARTER, y=0, x=0),
        _cell(TileKind.GOAL_RAIL, y=0, x=1),
    ))
    assert _starter_goal_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_starter_goal_starter_in_stacked_child_counts() -> None:
    """A STARTER placed as a stacked child node still satisfies the starter requirement.

    Defensive test — ensures the walk descends into tree children, not just
    roots. Structurally odd placement (starter stacked on a curve) but the
    rule doesn't care about structural sensibility, only presence.
    """
    tree = _node(TileKind.CURVE, index=0, children=(
        _node(TileKind.STARTER, index=1),
    ))
    cell_stacked = CellConstructionData(
        local_hex_position=HexVector(y=0, x=0),
        tree_node_data=tree,
    )
    goal_cell = _cell(TileKind.GOAL_BASIN, y=0, x=1)
    course = _course_with(_layer(cell_stacked, goal_cell))
    assert _starter_goal_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_starter_goal_goal_in_balcony_cell_counts() -> None:
    """A goal placed in a wall-balcony cell still satisfies the goal requirement.

    Defensive test — ensures the walk visits balcony-mounted cells, not
    just layer cells.
    """
    starter_cell = _cell(TileKind.STARTER, y=0, x=0)
    goal_balcony_cell = CellConstructionData(
        local_hex_position=HexVector(y=99, x=99),
        tree_node_data=_node(TileKind.GOAL_RAIL),
    )
    wall = WallConstructionData(
        lower_stacker_tower_1_retainer_id=0,
        lower_stacker_tower_1_local_hex_pos=HexVector(y=0, x=0),
        lower_stacker_tower_2_retainer_id=1,
        lower_stacker_tower_2_local_hex_pos=HexVector(y=1, x=0),
        balcony_construction_datas=(
            WallBalconyConstructionData(
                retainer_id=42,
                wall_side=WallSide.WEST,
                wall_coordinate=WallCoordinate(column=0, row=0),
                cell_construction_data=goal_balcony_cell,
            ),
        ),
    )
    course = _course_with(_layer(starter_cell), walls=(wall,))
    assert _starter_goal_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_starter_goal_cannon_alone_does_not_satisfy_starter() -> None:
    """A course with only a CANNON (no STARTER) still fires the starter violation.

    End-to-end assertion that the cannon-is-not-a-starter fix flows through
    the validator. CANNON is an energy injector, not a starter — it requires
    an incoming ball to do anything. If this test fails, someone likely
    re-flagged is_starter=True on the CANNON PieceSpec.
    """
    course = _course_with(_layer(
        _cell(TileKind.CANNON, y=0, x=0),
        _cell(TileKind.GOAL_BASIN, y=0, x=1),
    ))
    violations = _starter_goal_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "starter" in violations[0].message.lower()


def test_starter_goal_strict_raises() -> None:
    """validate_strict raises when starter/goal violations exist."""
    # Goal only, no starter.
    course = _course_with(_layer(_cell(TileKind.GOAL_BASIN, y=0, x=0)))
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    sg_violations = [
        v for v in info.value.violations
        if v.rule is Rule.MISSING_STARTER_OR_GOAL
    ]
    assert len(sg_violations) == 1
    assert "starter" in sg_violations[0].message.lower()


# --- LAYER_ID_COLLISION ----------------------------------------------------
#
# Layer IDs are labels used to reference layers from elsewhere in the
# binary (pillar endpoints, etc). Two layers sharing an ID would be
# ambiguous. Expected to never fire on real app-produced courses;
# primary value is guarding against our own M5 generator emitting bad IDs.

def _layer_id_violations(violations: list[Violation]) -> list[Violation]:
    """Filter to just LAYER_ID_COLLISION violations."""
    return [v for v in violations if v.rule is Rule.LAYER_ID_COLLISION]


def test_layer_id_empty_course_has_no_collisions() -> None:
    """No layers, nothing to collide."""
    assert _layer_id_violations(validate(_empty_course(), PRO_VERTICAL_STARTER_SET)) == []


def test_layer_id_single_layer_has_no_collisions() -> None:
    """A single layer can't collide with itself."""
    course = _course_with(_layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=42))
    assert _layer_id_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_layer_id_distinct_ids_pass() -> None:
    """Two layers with different IDs — no violation."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=1),
        _layer(_cell(TileKind.GOAL_BASIN, y=0, x=0), layer_id=2),
    )
    assert _layer_id_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_layer_id_duplicate_fires_one_violation() -> None:
    """Two layers with the same ID → exactly one violation."""
    course = _course_with(
        _layer(layer_id=5, kind=LayerKind.BASE_LAYER),
        _layer(layer_id=5, kind=LayerKind.SMALL_LAYER),
    )
    violations = _layer_id_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.LAYER_ID_COLLISION
    assert v.severity is Severity.ERROR
    assert "layer_id=5" in v.message
    assert "2 times" in v.message
    assert "BASE_LAYER" in v.message
    assert "SMALL_LAYER" in v.message


def test_layer_id_triple_duplicate_dedup_to_one_violation() -> None:
    """Three layers with the same ID → one violation, not two or three."""
    course = _course_with(
        _layer(layer_id=7, kind=LayerKind.BASE_LAYER),
        _layer(layer_id=7, kind=LayerKind.LARGE_LAYER),
        _layer(layer_id=7, kind=LayerKind.SMALL_LAYER),
    )
    violations = _layer_id_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert "layer_id=7" in v.message
    assert "3 times" in v.message


def test_layer_id_independent_collisions_each_reported() -> None:
    """Multiple independent collisions → one violation per colliding ID, sorted ascending."""
    course = _course_with(
        _layer(layer_id=10, kind=LayerKind.BASE_LAYER),
        _layer(layer_id=10, kind=LayerKind.BASE_LAYER),  # collides with above
        _layer(layer_id=3, kind=LayerKind.SMALL_LAYER),
        _layer(layer_id=3, kind=LayerKind.SMALL_LAYER),  # collides with above
        _layer(layer_id=99, kind=LayerKind.LARGE_LAYER),  # unique
    )
    violations = _layer_id_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 2
    # Sorted ascending by layer_id: 3 first, then 10.
    assert "layer_id=3" in violations[0].message
    assert "layer_id=10" in violations[1].message


def test_layer_id_mixed_some_collide_some_unique() -> None:
    """A mix of unique and colliding IDs reports only the collisions."""
    course = _course_with(
        _layer(layer_id=1),
        _layer(layer_id=2),
        _layer(layer_id=2),  # collides with above
        _layer(layer_id=3),
    )
    violations = _layer_id_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "layer_id=2" in violations[0].message


def test_layer_id_violation_populates_location() -> None:
    """The Location on a collision violation carries the colliding ID."""
    course = _course_with(
        _layer(layer_id=42),
        _layer(layer_id=42),
    )
    violations = _layer_id_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.location is not None
    assert v.location.layer_id == 42


def test_layer_id_strict_raises() -> None:
    """validate_strict raises when layer-ID collisions exist."""
    course = _course_with(
        _layer(layer_id=1),
        _layer(layer_id=1),
    )
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    collisions = [
        v for v in info.value.violations
        if v.rule is Rule.LAYER_ID_COLLISION
    ]
    assert len(collisions) == 1


# --- ROTATION_OUT_OF_RANGE -------------------------------------------------
#
# Valid rotation values are 0..5 (6 orientations on a hex grid). Checks
# two loci: TileTowerConstructionData.hex_rotation on every placed tile,
# and RailConstructionExitIdentifier.side_hex_rot on both endpoints of
# every rail. Expected to never fire on real courses; primary value is
# guarding the M5 generator.

def _rotation_violations(violations: list[Violation]) -> list[Violation]:
    """Filter to just ROTATION_OUT_OF_RANGE violations."""
    return [v for v in violations if v.rule is Rule.ROTATION_OUT_OF_RANGE]


def _cell_with_rot(kind: TileKind, *, rot: int, y: int = 0, x: int = 0) -> CellConstructionData:
    """Build a cell with a single tile whose hex_rotation is explicitly set."""
    return CellConstructionData(
        local_hex_position=HexVector(y=y, x=x),
        tree_node_data=TileTowerTreeNodeData(
            index=0,
            construction_data=TileTowerConstructionData(
                kind=kind, height_in_small_stacker=0, hex_rotation=rot,
            ),
            children=(),
        ),
    )


def _rail_with_rot(
    *, rot_1: int, rot_2: int,
    p1: HexVector = _ORIGIN,
    p2: HexVector = _EAST,
    retainer_1: int = 0, retainer_2: int = 0,
) -> RailConstructionData:
    """Build a STRAIGHT rail with explicit side_hex_rot values on each endpoint."""
    return RailConstructionData(
        exit_1_identifier=RailConstructionExitIdentifier(
            retainer_id=retainer_1, cell_local_hex_pos=p1,
            side_hex_rot=rot_1, exit_local_pos_y=0.0,
        ),
        exit_2_identifier=RailConstructionExitIdentifier(
            retainer_id=retainer_2, cell_local_hex_pos=p2,
            side_hex_rot=rot_2, exit_local_pos_y=0.0,
        ),
        rail_kind=RailKind.STRAIGHT,
    )


# --- Tile rotation boundary checks ---------------------------------------

def test_rotation_tile_valid_boundaries_pass() -> None:
    """Rotations 0 and 5 are the inclusive boundaries — both valid."""
    course = _course_with(_layer(
        _cell_with_rot(TileKind.CURVE, rot=0, y=0, x=0),
        _cell_with_rot(TileKind.CURVE, rot=5, y=1, x=0),
    ))
    assert _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_rotation_tile_all_valid_values_pass() -> None:
    """Every value in [0, 5] is valid — no violations across all six."""
    cells = [_cell_with_rot(TileKind.CURVE, rot=r, y=r, x=0) for r in range(6)]
    course = _course_with(_layer(*cells))
    assert _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_rotation_tile_six_is_out_of_range() -> None:
    """6 is just past the valid upper bound — one violation."""
    course = _course_with(_layer(_cell_with_rot(TileKind.CURVE, rot=6, y=0, x=0)))
    violations = _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.ROTATION_OUT_OF_RANGE
    assert v.severity is Severity.ERROR
    assert "hex_rotation" in v.message
    assert "value=6" in v.message
    assert "CURVE" in v.message
    assert "[0, 5]" in v.message


def test_rotation_tile_negative_is_out_of_range() -> None:
    """-1 is below the valid lower bound — one violation."""
    course = _course_with(_layer(_cell_with_rot(TileKind.CURVE, rot=-1, y=0, x=0)))
    violations = _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "value=-1" in violations[0].message


def test_rotation_tile_violation_populates_location() -> None:
    """Tile rotation violations carry hex_position in Location."""
    course = _course_with(_layer(_cell_with_rot(TileKind.CURVE, rot=7, y=3, x=-1)))
    violations = _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.location is not None
    assert v.location.hex_position == HexVector(y=3, x=-1)


def test_rotation_tile_stacked_children_checked() -> None:
    """Bad rotations on stacked child tiles also fire."""
    # Root rotation is valid, child rotation is bad.
    stack = TileTowerTreeNodeData(
        index=0,
        construction_data=TileTowerConstructionData(
            kind=TileKind.CURVE, height_in_small_stacker=0, hex_rotation=0,
        ),
        children=(
            TileTowerTreeNodeData(
                index=1,
                construction_data=TileTowerConstructionData(
                    kind=TileKind.CURVE, height_in_small_stacker=0, hex_rotation=99,
                ),
                children=(),
            ),
        ),
    )
    cell = CellConstructionData(
        local_hex_position=HexVector(y=0, x=0),
        tree_node_data=stack,
    )
    course = _course_with(_layer(cell))
    violations = _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "value=99" in violations[0].message


def test_rotation_tile_balcony_cells_checked() -> None:
    """Bad rotations on tiles in wall-balcony cells also fire."""
    balcony_cell = _cell_with_rot(TileKind.CURVE, rot=10, y=5, x=5)
    wall = WallConstructionData(
        lower_stacker_tower_1_retainer_id=0,
        lower_stacker_tower_1_local_hex_pos=HexVector(y=0, x=0),
        lower_stacker_tower_2_retainer_id=1,
        lower_stacker_tower_2_local_hex_pos=HexVector(y=1, x=0),
        balcony_construction_datas=(
            WallBalconyConstructionData(
                retainer_id=42,
                wall_side=WallSide.WEST,
                wall_coordinate=WallCoordinate(column=0, row=0),
                cell_construction_data=balcony_cell,
            ),
        ),
    )
    course = _course_with(_layer(), walls=(wall,))
    violations = _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    assert "value=10" in violations[0].message


# --- Rail rotation boundary checks ---------------------------------------

def test_rotation_rail_both_endpoints_valid_pass() -> None:
    """Both endpoints at valid rotations — no violation."""
    rail = _rail_with_rot(rot_1=0, rot_2=5)
    course = _course_with(_layer(), rails=(rail,))
    assert _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_rotation_rail_exit_1_out_of_range() -> None:
    """Exit 1 bad, exit 2 valid — one violation for exit 1."""
    rail = _rail_with_rot(rot_1=9, rot_2=2)
    course = _course_with(_layer(), rails=(rail,))
    violations = _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert "side_hex_rot" in v.message
    assert "value=9" in v.message
    assert "exit 1" in v.message
    assert "[0, 5]" in v.message


def test_rotation_rail_exit_2_out_of_range() -> None:
    """Exit 1 valid, exit 2 bad — one violation for exit 2."""
    rail = _rail_with_rot(rot_1=1, rot_2=6)
    course = _course_with(_layer(), rails=(rail,))
    violations = _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert "value=6" in v.message
    assert "exit 2" in v.message


def test_rotation_rail_both_endpoints_bad_fires_twice() -> None:
    """Both ends bad on the same rail — two independent violations."""
    rail = _rail_with_rot(rot_1=7, rot_2=8)
    course = _course_with(_layer(), rails=(rail,))
    violations = _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 2
    # Exit 1 violation comes first in the course-order walk.
    assert "exit 1" in violations[0].message
    assert "value=7" in violations[0].message
    assert "exit 2" in violations[1].message
    assert "value=8" in violations[1].message


def test_rotation_rail_violation_populates_location() -> None:
    """Rail rotation violations carry rail_index, retainer_id, and hex_position."""
    rail = _rail_with_rot(
        rot_1=42, rot_2=0,
        p1=HexVector(y=7, x=3),
        retainer_1=123,
    )
    course = _course_with(_layer(), rails=(rail,))
    violations = _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    loc = violations[0].location
    assert loc is not None
    assert loc.rail_index == 0
    assert loc.retainer_id == 123
    assert loc.hex_position == HexVector(y=7, x=3)


# --- Combined + strict-mode checks ---------------------------------------

def test_rotation_tile_and_rail_violations_both_reported() -> None:
    """A course with both bad tile rotation and bad rail rotation reports both."""
    bad_tile = _cell_with_rot(TileKind.CURVE, rot=99, y=0, x=0)
    bad_rail = _rail_with_rot(rot_1=7, rot_2=0)
    course = _course_with(_layer(bad_tile), rails=(bad_rail,))
    violations = _rotation_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 2
    messages = [v.message for v in violations]
    assert any("hex_rotation" in m for m in messages)
    assert any("side_hex_rot" in m for m in messages)


def test_rotation_strict_raises() -> None:
    """validate_strict raises when rotation violations exist."""
    course = _course_with(_layer(_cell_with_rot(TileKind.CURVE, rot=7, y=0, x=0)))
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    rot_violations = [
        v for v in info.value.violations
        if v.rule is Rule.ROTATION_OUT_OF_RANGE
    ]
    assert len(rot_violations) == 1


# --- CELL_COLLISION --------------------------------------------------------
#
# No two cells on the same layer share a local_hex_position. Expected to
# never fire on real courses; primary value is guarding the M5 generator.
# Scope is layer cells only; balcony cells use a different coordinate
# space and can't collide with layer cells.

def _cell_collision_violations(violations: list[Violation]) -> list[Violation]:
    """Filter to just CELL_COLLISION violations."""
    return [v for v in violations if v.rule is Rule.CELL_COLLISION]


def test_cell_collision_empty_course_passes() -> None:
    """No cells, nothing to collide."""
    assert _cell_collision_violations(validate(_empty_course(), PRO_VERTICAL_STARTER_SET)) == []


def test_cell_collision_distinct_positions_pass() -> None:
    """Cells at different positions on the same layer — no violation."""
    course = _course_with(_layer(
        _cell(TileKind.STARTER, y=0, x=0),
        _cell(TileKind.GOAL_BASIN, y=0, x=1),
        _cell(TileKind.CURVE, y=1, x=0),
    ))
    assert _cell_collision_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_cell_collision_same_position_different_layers_pass() -> None:
    """Same hex position on different layers is fine — they're on different
    physical surfaces."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=1),
        _layer(_cell(TileKind.GOAL_BASIN, y=0, x=0), layer_id=2),
    )
    assert _cell_collision_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_cell_collision_duplicate_position_fires_one_violation() -> None:
    """Two cells at the same (layer_id, position) → exactly one violation."""
    course = _course_with(_layer(
        _cell(TileKind.STARTER, y=2, x=3),
        _cell(TileKind.CURVE, y=2, x=3),  # same layer, same position
        layer_id=10,
    ))
    violations = _cell_collision_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.CELL_COLLISION
    assert v.severity is Severity.ERROR
    assert "layer_id=10" in v.message
    assert "(2,3)" in v.message
    assert "2 cells" in v.message
    assert "STARTER" in v.message
    assert "CURVE" in v.message


def test_cell_collision_triple_duplicate_dedup_to_one_violation() -> None:
    """Three cells at the same position → one violation, not two or three."""
    course = _course_with(_layer(
        _cell(TileKind.STARTER, y=0, x=0),
        _cell(TileKind.CURVE, y=0, x=0),
        _cell(TileKind.GOAL_BASIN, y=0, x=0),
        layer_id=5,
    ))
    violations = _cell_collision_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    v = violations[0]
    assert "3 cells" in v.message


def test_cell_collision_independent_collisions_each_reported() -> None:
    """Multiple independent collisions → one violation per colliding position,
    sorted by (layer_id, y, x)."""
    course = _course_with(
        _layer(
            _cell(TileKind.STARTER, y=1, x=0),
            _cell(TileKind.CURVE, y=1, x=0),  # collision at layer 1
            layer_id=1,
        ),
        _layer(
            _cell(TileKind.GOAL_BASIN, y=0, x=0),
            _cell(TileKind.CURVE, y=0, x=0),  # collision at layer 2
            layer_id=2,
        ),
    )
    violations = _cell_collision_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 2
    # Sort is (layer_id, y, x). Layer 1 violation comes first.
    assert "layer_id=1" in violations[0].message
    assert "layer_id=2" in violations[1].message


def test_cell_collision_sort_order_within_layer() -> None:
    """Within a layer, violations sort by (y, x) — smaller first."""
    course = _course_with(_layer(
        _cell(TileKind.CURVE, y=5, x=5),
        _cell(TileKind.STARTER, y=5, x=5),  # collision at (5, 5)
        _cell(TileKind.CURVE, y=1, x=0),
        _cell(TileKind.GOAL_BASIN, y=1, x=0),  # collision at (1, 0)
        _cell(TileKind.CURVE, y=1, x=2),
        _cell(TileKind.CURVE, y=1, x=2),  # collision at (1, 2)
        layer_id=0,
    ))
    violations = _cell_collision_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 3
    # (1,0) comes before (1,2) comes before (5,5).
    assert "(1,0)" in violations[0].message
    assert "(1,2)" in violations[1].message
    assert "(5,5)" in violations[2].message


def test_cell_collision_balcony_cells_not_in_scope() -> None:
    """Balcony-mounted cells use a different coordinate space and don't
    collide with layer cells, even at matching positions."""
    # Layer cell at (0, 0) and a balcony cell at (0, 0) — not a collision.
    balcony_cell = CellConstructionData(
        local_hex_position=HexVector(y=0, x=0),
        tree_node_data=_node(TileKind.CURVE),
    )
    wall = WallConstructionData(
        lower_stacker_tower_1_retainer_id=0,
        lower_stacker_tower_1_local_hex_pos=HexVector(y=0, x=0),
        lower_stacker_tower_2_retainer_id=1,
        lower_stacker_tower_2_local_hex_pos=HexVector(y=1, x=0),
        balcony_construction_datas=(
            WallBalconyConstructionData(
                retainer_id=42,
                wall_side=WallSide.WEST,
                wall_coordinate=WallCoordinate(column=0, row=0),
                cell_construction_data=balcony_cell,
            ),
        ),
    )
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=1),
        walls=(wall,),
    )
    assert _cell_collision_violations(validate(course, PRO_VERTICAL_STARTER_SET)) == []


def test_cell_collision_violation_populates_location() -> None:
    """CELL_COLLISION violations carry layer_id and hex_position in Location."""
    course = _course_with(_layer(
        _cell(TileKind.STARTER, y=4, x=-2),
        _cell(TileKind.CURVE, y=4, x=-2),
        layer_id=77,
    ))
    violations = _cell_collision_violations(validate(course, PRO_VERTICAL_STARTER_SET))
    assert len(violations) == 1
    loc = violations[0].location
    assert loc is not None
    assert loc.layer_id == 77
    assert loc.hex_position == HexVector(y=4, x=-2)


def test_cell_collision_strict_raises() -> None:
    """validate_strict raises when cell collisions exist."""
    course = _course_with(_layer(
        _cell(TileKind.STARTER, y=0, x=0),
        _cell(TileKind.CURVE, y=0, x=0),
    ))
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    cell_violations = [
        v for v in info.value.violations
        if v.rule is Rule.CELL_COLLISION
    ]
    assert len(cell_violations) == 1


# --- RETAINER_ID_COLLISION -------------------------------------------------
#
# Retainer IDs live in one global namespace across three declarer sources:
# LayerConstructionData.layer_id, TileTowerConstructionData.retainer_id
# (when non-null), and WallBalconyConstructionData.retainer_id. No two
# declarers may share an ID. Overlaps with LAYER_ID_COLLISION for the
# layer-layer case — both fire, messages are complementary.

def _retainer_collision_violations(violations: list[Violation]) -> list[Violation]:
    """Filter to just RETAINER_ID_COLLISION violations."""
    return [v for v in violations if v.rule is Rule.RETAINER_ID_COLLISION]


def _cell_with_retainer(
    kind: TileKind, *, retainer_id: int, y: int = 0, x: int = 0,
) -> CellConstructionData:
    """Build a cell whose root tile declares an explicit retainer_id."""
    return CellConstructionData(
        local_hex_position=HexVector(y=y, x=x),
        tree_node_data=TileTowerTreeNodeData(
            index=0,
            construction_data=TileTowerConstructionData(
                kind=kind, height_in_small_stacker=0, hex_rotation=0,
                retainer_id=retainer_id,
            ),
            children=(),
        ),
    )


def _wall_with_balconies(
    *, balcony_retainer_ids: tuple[int, ...],
) -> WallConstructionData:
    """Build a wall with balconies at the given retainer IDs (no mounted cells)."""
    return WallConstructionData(
        lower_stacker_tower_1_retainer_id=0,
        lower_stacker_tower_1_local_hex_pos=HexVector(y=0, x=0),
        lower_stacker_tower_2_retainer_id=1,
        lower_stacker_tower_2_local_hex_pos=HexVector(y=1, x=0),
        balcony_construction_datas=tuple(
            WallBalconyConstructionData(
                retainer_id=rid,
                wall_side=WallSide.WEST,
                wall_coordinate=WallCoordinate(column=i, row=0),
                cell_construction_data=None,
            )
            for i, rid in enumerate(balcony_retainer_ids)
        ),
    )


def test_retainer_collision_empty_course_passes() -> None:
    """No declarers at all, no collisions possible."""
    assert _retainer_collision_violations(
        validate(_empty_course(), PRO_VERTICAL_STARTER_SET)
    ) == []


def test_retainer_collision_unique_across_all_sources_passes() -> None:
    """Layer, tile, and balcony IDs all distinct — no violation."""
    course = _course_with(
        _layer(
            _cell_with_retainer(TileKind.STACKER_TOWER_CLOSED, retainer_id=1001, y=0, x=0),
            layer_id=100,
        ),
        walls=(_wall_with_balconies(balcony_retainer_ids=(2001,)),),
    )
    assert _retainer_collision_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    ) == []


def test_retainer_collision_layer_vs_tile() -> None:
    """A layer and a tile sharing an ID → one violation naming both sources."""
    course = _course_with(_layer(
        _cell_with_retainer(TileKind.STACKER_TOWER_CLOSED, retainer_id=42, y=0, x=0),
        layer_id=42,  # same as the tile's retainer_id
    ))
    violations = _retainer_collision_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.RETAINER_ID_COLLISION
    assert v.severity is Severity.ERROR
    assert "id=42" in v.message
    assert "layer" in v.message
    assert "tile" in v.message


def test_retainer_collision_layer_vs_balcony() -> None:
    """A layer and a balcony sharing an ID → one violation."""
    course = _course_with(
        _layer(layer_id=7),
        walls=(_wall_with_balconies(balcony_retainer_ids=(7,)),),
    )
    violations = _retainer_collision_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    v = violations[0]
    assert "id=7" in v.message
    assert "layer" in v.message
    assert "balcony" in v.message


def test_retainer_collision_tile_vs_balcony() -> None:
    """A tile and a balcony sharing an ID → one violation."""
    course = _course_with(
        _layer(
            _cell_with_retainer(TileKind.DOUBLE_BALCONY, retainer_id=555, y=0, x=0),
        ),
        walls=(_wall_with_balconies(balcony_retainer_ids=(555,)),),
    )
    violations = _retainer_collision_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    v = violations[0]
    assert "id=555" in v.message
    assert "tile" in v.message
    assert "balcony" in v.message


def test_retainer_collision_two_layers_also_fires_here() -> None:
    """LAYER_ID_COLLISION and RETAINER_ID_COLLISION both fire for layer-layer case.

    Not a bug — the rules are independent and emit complementary info:
    LAYER_ID lists the LayerKinds, this rule lists the declarer types.
    """
    course = _course_with(
        _layer(layer_id=99, kind=LayerKind.BASE_LAYER),
        _layer(layer_id=99, kind=LayerKind.SMALL_LAYER),
    )
    all_violations = validate(course, PRO_VERTICAL_STARTER_SET)
    layer_violations = [v for v in all_violations if v.rule is Rule.LAYER_ID_COLLISION]
    retainer_violations = _retainer_collision_violations(all_violations)
    assert len(layer_violations) == 1
    assert len(retainer_violations) == 1
    # Messages are complementary.
    assert "BASE_LAYER" in layer_violations[0].message  # kinds
    assert "layer, layer" in retainer_violations[0].message  # sources


def test_retainer_collision_triple_dedup_to_one_violation() -> None:
    """Three declarers sharing an ID → one violation, count=3 in message."""
    course = _course_with(
        _layer(
            _cell_with_retainer(TileKind.STACKER_TOWER_CLOSED, retainer_id=30, y=0, x=0),
            layer_id=30,
        ),
        walls=(_wall_with_balconies(balcony_retainer_ids=(30,)),),
    )
    violations = _retainer_collision_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    assert "3 times" in violations[0].message


def test_retainer_collision_independent_collisions_sorted_ascending() -> None:
    """Multiple independent collisions → one violation each, sorted by ID ascending."""
    course = _course_with(
        _layer(
            _cell_with_retainer(TileKind.STACKER_TOWER_CLOSED, retainer_id=100, y=0, x=0),
            layer_id=100,  # collision at id=100
        ),
        _layer(
            _cell_with_retainer(TileKind.DOUBLE_BALCONY, retainer_id=5, y=0, x=0),
            layer_id=5,  # collision at id=5
        ),
    )
    violations = _retainer_collision_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 2
    # Ascending: 5 first, then 100.
    assert "id=5" in violations[0].message
    assert "id=100" in violations[1].message


def test_retainer_collision_tile_with_null_retainer_not_counted() -> None:
    """Tiles with retainer_id=None don't declare anything and don't collide.

    Most TileKinds leave retainer_id as None (its default). Only structural
    kinds like STACKER_TOWER_* and DOUBLE_BALCONY typically declare IDs.
    """
    # A curve with retainer_id=None; layer_id=42. No collision even though
    # the _cell builder defaults tile.retainer_id to None.
    course = _course_with(_layer(
        _cell(TileKind.CURVE, y=0, x=0),
        layer_id=42,
    ))
    assert _retainer_collision_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    ) == []


def test_retainer_collision_violation_populates_location() -> None:
    """Violations carry the colliding retainer_id in Location."""
    course = _course_with(_layer(
        _cell_with_retainer(TileKind.STACKER_TOWER_CLOSED, retainer_id=333, y=0, x=0),
        layer_id=333,
    ))
    violations = _retainer_collision_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    loc = violations[0].location
    assert loc is not None
    assert loc.retainer_id == 333


def test_retainer_collision_strict_raises() -> None:
    """validate_strict raises when retainer collisions exist."""
    course = _course_with(_layer(
        _cell_with_retainer(TileKind.STACKER_TOWER_CLOSED, retainer_id=8, y=0, x=0),
        layer_id=8,
    ))
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    collisions = [
        v for v in info.value.violations
        if v.rule is Rule.RETAINER_ID_COLLISION
    ]
    assert len(collisions) == 1


# --- RAIL_ENDPOINT_MISSING -------------------------------------------------
#
# Every rail endpoint references a retainer by ID. That retainer must
# exist — be declared by some layer, structural tile, or balcony.
# Expected to never fire on real courses; GDZJZA3J3T confirmed 40/40.

def _rail_endpoint_missing_violations(
    violations: list[Violation],
) -> list[Violation]:
    """Filter to just RAIL_ENDPOINT_MISSING violations."""
    return [v for v in violations if v.rule is Rule.RAIL_ENDPOINT_MISSING]


def _rail_with_retainers(
    *, retainer_1: int, retainer_2: int,
    p1: HexVector = _ORIGIN,
    p2: HexVector = _EAST,
) -> RailConstructionData:
    """Build a STRAIGHT rail whose endpoints explicitly reference the given retainer IDs."""
    return RailConstructionData(
        exit_1_identifier=RailConstructionExitIdentifier(
            retainer_id=retainer_1, cell_local_hex_pos=p1,
            side_hex_rot=0, exit_local_pos_y=0.0,
        ),
        exit_2_identifier=RailConstructionExitIdentifier(
            retainer_id=retainer_2, cell_local_hex_pos=p2,
            side_hex_rot=0, exit_local_pos_y=0.0,
        ),
        rail_kind=RailKind.STRAIGHT,
    )


def test_rail_endpoint_missing_empty_course_passes() -> None:
    """No rails, nothing to check."""
    assert _rail_endpoint_missing_violations(
        validate(_empty_course(), PRO_VERTICAL_STARTER_SET)
    ) == []


def test_rail_endpoint_missing_both_endpoints_declared_pass() -> None:
    """Rail endpoints reference a declared layer — no violation."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        rails=(_rail_with_retainers(retainer_1=100, retainer_2=100),),
    )
    assert _rail_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    ) == []


def test_rail_endpoint_missing_exit_1_undeclared() -> None:
    """Exit 1 references a missing retainer → one violation."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        rails=(_rail_with_retainers(retainer_1=9999, retainer_2=100),),
    )
    violations = _rail_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.RAIL_ENDPOINT_MISSING
    assert v.severity is Severity.ERROR
    assert "exit 1" in v.message
    assert "retainer_id=9999" in v.message
    assert v.location is not None
    assert v.location.rail_index == 0
    assert v.location.retainer_id == 9999


def test_rail_endpoint_missing_exit_2_undeclared() -> None:
    """Exit 2 references a missing retainer → one violation."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        rails=(_rail_with_retainers(retainer_1=100, retainer_2=7777),),
    )
    violations = _rail_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    v = violations[0]
    assert "exit 2" in v.message
    assert "retainer_id=7777" in v.message


def test_rail_endpoint_missing_both_endpoints_undeclared() -> None:
    """Both endpoints point to missing retainers → two violations."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        rails=(_rail_with_retainers(retainer_1=8888, retainer_2=9999),),
    )
    violations = _rail_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 2
    assert "exit 1" in violations[0].message
    assert "retainer_id=8888" in violations[0].message
    assert "exit 2" in violations[1].message
    assert "retainer_id=9999" in violations[1].message


def test_rail_endpoint_missing_tile_retainer_is_valid_target() -> None:
    """A rail can target a structural-tile retainer_id, not only a layer."""
    course = _course_with(
        _layer(
            _cell_with_retainer(TileKind.STACKER_TOWER_CLOSED, retainer_id=1005, y=0, x=0),
            layer_id=100,
        ),
        rails=(_rail_with_retainers(retainer_1=1005, retainer_2=100),),
    )
    assert _rail_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    ) == []


def test_rail_endpoint_missing_balcony_retainer_is_valid_target() -> None:
    """A rail can target a balcony retainer_id."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        walls=(_wall_with_balconies(balcony_retainer_ids=(1010,)),),
        rails=(_rail_with_retainers(retainer_1=1010, retainer_2=100),),
    )
    assert _rail_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    ) == []


def test_rail_endpoint_missing_strict_raises() -> None:
    """validate_strict raises when a rail endpoint references a missing retainer."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        rails=(_rail_with_retainers(retainer_1=9999, retainer_2=100),),
    )
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    rail_missing = [
        v for v in info.value.violations
        if v.rule is Rule.RAIL_ENDPOINT_MISSING
    ]
    assert len(rail_missing) == 1


# --- PILLAR_ENDPOINT_MISSING -----------------------------------------------
#
# Pillars have lower/upper layer_id fields that actually reference any
# declared retainer — layer, tile, or balcony. Expected to never fire on
# real courses; GDZJZA3J3T confirmed 30/30.

def _pillar_endpoint_missing_violations(
    violations: list[Violation],
) -> list[Violation]:
    """Filter to just PILLAR_ENDPOINT_MISSING violations."""
    return [v for v in violations if v.rule is Rule.PILLAR_ENDPOINT_MISSING]


def _pillar(
    *, lower_id: int, upper_id: int,
    lower_pos: HexVector = _ORIGIN,
    upper_pos: HexVector = _ORIGIN,
) -> PillarConstructionData:
    """Build a pillar with explicit lower/upper layer IDs."""
    return PillarConstructionData(
        lower_layer_id=lower_id,
        lower_cell_local_position=lower_pos,
        upper_layer_id=upper_id,
        upper_cell_local_position=upper_pos,
    )


def test_pillar_endpoint_missing_empty_course_passes() -> None:
    """No pillars, nothing to check."""
    assert _pillar_endpoint_missing_violations(
        validate(_empty_course(), PRO_VERTICAL_STARTER_SET)
    ) == []


def test_pillar_endpoint_missing_both_endpoints_declared_pass() -> None:
    """Pillar connects two declared layers — no violation."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        _layer(_cell(TileKind.GOAL_BASIN, y=0, x=0), layer_id=200),
        pillars=(_pillar(lower_id=100, upper_id=200),),
    )
    assert _pillar_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    ) == []


def test_pillar_endpoint_missing_lower_undeclared() -> None:
    """Pillar's lower endpoint points to a missing ID → one violation."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=200),
        pillars=(_pillar(lower_id=5555, upper_id=200),),
    )
    violations = _pillar_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.PILLAR_ENDPOINT_MISSING
    assert v.severity is Severity.ERROR
    assert "lower" in v.message
    assert "layer_id=5555" in v.message
    assert v.location is not None
    assert v.location.pillar_index == 0
    assert v.location.retainer_id == 5555


def test_pillar_endpoint_missing_upper_undeclared() -> None:
    """Pillar's upper endpoint points to a missing ID → one violation."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        pillars=(_pillar(lower_id=100, upper_id=6666),),
    )
    violations = _pillar_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    v = violations[0]
    assert "upper" in v.message
    assert "layer_id=6666" in v.message


def test_pillar_endpoint_missing_both_undeclared() -> None:
    """Both endpoints undeclared → two violations."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        pillars=(_pillar(lower_id=1111, upper_id=2222),),
    )
    violations = _pillar_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 2
    assert "lower" in violations[0].message
    assert "layer_id=1111" in violations[0].message
    assert "upper" in violations[1].message
    assert "layer_id=2222" in violations[1].message


def test_pillar_endpoint_missing_can_reference_tile_retainer() -> None:
    """Pillar can target a structural-tile retainer_id, not only a layer id."""
    course = _course_with(
        _layer(
            _cell_with_retainer(TileKind.STACKER_TOWER_CLOSED, retainer_id=1020, y=0, x=0),
            layer_id=100,
        ),
        pillars=(_pillar(lower_id=100, upper_id=1020),),
    )
    assert _pillar_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    ) == []


def test_pillar_endpoint_missing_strict_raises() -> None:
    """validate_strict raises when pillar endpoints reference missing IDs."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        pillars=(_pillar(lower_id=9999, upper_id=100),),
    )
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    pillar_missing = [
        v for v in info.value.violations
        if v.rule is Rule.PILLAR_ENDPOINT_MISSING
    ]
    assert len(pillar_missing) == 1


# --- WALL_ENDPOINT_MISSING -------------------------------------------------
#
# Walls reference stacker-tower retainer_ids at both ends; those IDs
# must be declared somewhere. Expected to never fire on real courses;
# GDZJZA3J3T confirmed 8/8 wall tower references resolve.

def _wall_endpoint_missing_violations(
    violations: list[Violation],
) -> list[Violation]:
    """Filter to just WALL_ENDPOINT_MISSING violations."""
    return [v for v in violations if v.rule is Rule.WALL_ENDPOINT_MISSING]


def _wall_with_tower_retainers(
    *, tower_1_id: int, tower_2_id: int,
    balcony_retainer_ids: tuple[int, ...] = (),
) -> WallConstructionData:
    """Build a wall with explicit stacker-tower retainer_ids on each end."""
    return WallConstructionData(
        lower_stacker_tower_1_retainer_id=tower_1_id,
        lower_stacker_tower_1_local_hex_pos=HexVector(y=0, x=0),
        lower_stacker_tower_2_retainer_id=tower_2_id,
        lower_stacker_tower_2_local_hex_pos=HexVector(y=1, x=0),
        balcony_construction_datas=tuple(
            WallBalconyConstructionData(
                retainer_id=rid,
                wall_side=WallSide.WEST,
                wall_coordinate=WallCoordinate(column=i, row=0),
                cell_construction_data=None,
            )
            for i, rid in enumerate(balcony_retainer_ids)
        ),
    )


def test_wall_endpoint_missing_empty_course_passes() -> None:
    """No walls, nothing to check."""
    assert _wall_endpoint_missing_violations(
        validate(_empty_course(), PRO_VERTICAL_STARTER_SET)
    ) == []


def test_wall_endpoint_missing_both_towers_declared_pass() -> None:
    """Wall references two declared retainers (layers count) — no violation."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        _layer(_cell(TileKind.CURVE, y=0, x=0), layer_id=200),
        walls=(_wall_with_tower_retainers(tower_1_id=100, tower_2_id=200),),
    )
    assert _wall_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    ) == []


def test_wall_endpoint_missing_tower_1_undeclared() -> None:
    """Tower 1 references a missing retainer → one violation."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        walls=(_wall_with_tower_retainers(tower_1_id=9999, tower_2_id=100),),
    )
    violations = _wall_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    v = violations[0]
    assert v.rule is Rule.WALL_ENDPOINT_MISSING
    assert v.severity is Severity.ERROR
    assert "tower 1" in v.message
    assert "retainer_id=9999" in v.message
    assert v.location is not None
    assert v.location.retainer_id == 9999


def test_wall_endpoint_missing_tower_2_undeclared() -> None:
    """Tower 2 references a missing retainer → one violation."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        walls=(_wall_with_tower_retainers(tower_1_id=100, tower_2_id=7777),),
    )
    violations = _wall_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 1
    v = violations[0]
    assert "tower 2" in v.message
    assert "retainer_id=7777" in v.message


def test_wall_endpoint_missing_both_towers_undeclared() -> None:
    """Both tower endpoints undeclared → two violations."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        walls=(_wall_with_tower_retainers(tower_1_id=8888, tower_2_id=9999),),
    )
    violations = _wall_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    )
    assert len(violations) == 2
    assert "tower 1" in violations[0].message
    assert "retainer_id=8888" in violations[0].message
    assert "tower 2" in violations[1].message
    assert "retainer_id=9999" in violations[1].message


def test_wall_endpoint_missing_tile_retainer_is_valid_target() -> None:
    """Walls can target structural-tile retainer_ids, not only layers."""
    course = _course_with(
        _layer(
            _cell_with_retainer(TileKind.STACKER_TOWER_CLOSED, retainer_id=1005, y=0, x=0),
            _cell_with_retainer(TileKind.STACKER_TOWER_CLOSED, retainer_id=1006, y=1, x=0),
            layer_id=100,
        ),
        walls=(_wall_with_tower_retainers(tower_1_id=1005, tower_2_id=1006),),
    )
    assert _wall_endpoint_missing_violations(
        validate(course, PRO_VERTICAL_STARTER_SET)
    ) == []


def test_wall_endpoint_missing_strict_raises() -> None:
    """validate_strict raises when a wall tower points to a missing retainer."""
    course = _course_with(
        _layer(_cell(TileKind.STARTER, y=0, x=0), layer_id=100),
        walls=(_wall_with_tower_retainers(tower_1_id=9999, tower_2_id=100),),
    )
    with pytest.raises(ValidationError) as info:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    wall_missing = [
        v for v in info.value.violations
        if v.rule is Rule.WALL_ENDPOINT_MISSING
    ]
    assert len(wall_missing) == 1


# --- Real-fixture integration test ----------------------------------------
#
# Validates the GDZJZA3J3T fixture against an "unlimited" inventory — one
# big enough that no budget rule can possibly fire. Any violation we see
# here indicates a bug in our rules' assumptions about the binary format
# (wrong field path, wrong TileKind handling, bad walk, etc.), not a
# legitimate inventory overrun.
#
# This is our canary for assumption drift as we add more rules. If this
# starts failing after a rule change, we investigate before shipping.

def _unlimited_inventory() -> Inventory:
    """Build an inventory with huge budgets for every TileKind, rail, and structural piece."""
    from types import MappingProxyType

    from traxgen.inventory import (
        Inventory,
        RailLength,
        StructuralInventory,
    )
    from traxgen.types import RailKind

    big = 10_000
    return Inventory(
        name="unlimited (integration test)",
        tiles=MappingProxyType(dict.fromkeys(TileKind, big)),
        rails=MappingProxyType(dict.fromkeys(RailKind, big)),
        straight_rail_limits=MappingProxyType(dict.fromkeys(RailLength, big)),
        baseplates=big,
        transparent_levels=big,
        marbles=big,
        basic_tile_frames=big,
        structural=StructuralInventory(
            pillars=MappingProxyType(dict.fromkeys(PillarKind, big)),
            walls=MappingProxyType(dict.fromkeys(WallKind, big)),
            single_balconies=big,
            double_balconies=big,
        ),
    )


def test_validate_gdzjza3j3t_against_unlimited_inventory_is_clean() -> None:
    """The real kitchen-sink fixture must produce zero violations against an unlimited inventory.

    This catches bugs in our rules' binary-format assumptions (field paths,
    TileKind handling, walk correctness). Any violation here means a rule
    is misreading real data. Details are printed in the assertion message
    so failures are debuggable without re-running.
    """
    from pathlib import Path

    from traxgen.parser import parse_course

    fixture_path = Path(__file__).parent / "fixtures" / "GDZJZA3J3T.course"
    course = parse_course(fixture_path.read_bytes())

    violations = validate(course, _unlimited_inventory())

    assert violations == [], (
        f"Expected zero violations on GDZJZA3J3T with unlimited inventory, "
        f"got {len(violations)}:\n"
        + "\n".join(f"  - [{v.rule.name}] {v.message}" for v in violations)
    )


# --- RAIL_DROP_LIMIT (s55-t18, from s55-t11's rail boards; a length since s58-t58) -----

import scripts.rail_board as _rail_board  # noqa: E402
from traxgen.heights import STRAIGHT_RAIL  # noqa: E402

_CORPUS = Path.home() / "Claude" / "Projects" / "traxgen-corpus" / "raw"


def _drop_violations(length: int, drop: int):
    from traxgen.validator import Rule

    test = _rail_board.Test("t", length, drop, 0)
    [(_, placed, _)] = [b for b in _rail_board.build_boards()
                        if any(t.length == length for t, _ in b[1])][:1]
    pad = placed[0][1]
    course = _rail_board.build_board("t", [(test, pad)])
    return [v for v in validate(course, _rail_board.BOARD_SET) if v.rule is Rule.RAIL_DROP_LIMIT]


@pytest.mark.parametrize(("length", "drop"), [(2, 7), (3, 9), (4, 10), (2, -7)])
def test_a_rail_two_past_its_limit_is_an_error(length: int, drop: int) -> None:
    """s55-t11: a short rail at 7 and a medium at 9 were not drawn by the app."""
    [v] = _drop_violations(length, drop)
    assert v.severity is Severity.ERROR


@pytest.mark.parametrize(("length", "drop"), [(2, 6), (3, 8), (4, 9)])
def test_a_rail_one_past_its_limit_is_an_error(length: int, drop: int) -> None:
    """s55-t19: not drawn by the app either."""
    [v] = _drop_violations(length, drop)
    assert v.severity is Severity.ERROR


@pytest.mark.parametrize(("length", "drop"), [(2, 0), (2, 5), (3, 7), (4, 8), (2, -2)])
def test_a_rail_within_its_limit_is_silent(length: int, drop: int) -> None:
    assert _drop_violations(length, drop) == []


@pytest.mark.parametrize(("length", "drop"), [(2, 21), (2, 22), (2, 35), (3, 28)])
def test_a_steep_rail_that_fits_a_longer_rail_is_silent(length: int, drop: int) -> None:
    """s58-t29: drawn live on `5WJPCP7SHX`, each far past the old drop limit."""
    assert _drop_violations(length, drop) == []


@pytest.mark.parametrize(("length", "drop"), [(2, 34), (3, 27)])
def test_a_steep_rail_just_past_a_rail_length_is_an_error(length: int, drop: int) -> None:
    """s58-t43: not drawn live on `5WJPCP7SHX`, though a long rail is a little shorter."""
    [v] = _drop_violations(length, drop)
    assert "LONG rail" in v.message


def test_the_length_rule_draws_these_drops_and_no_others() -> None:
    """What the validator accepts, by cells apart, at RAIL_CELL 12.1 and RAIL_STRETCH 1.08.
    The edge board `9JFXHJKODZ` tests (2, 36) and (3, 29): drawn means the cell is about
    12.5, and both join these lists (s58-t47)."""
    drawn = {n: [d for d in range(61) if STRAIGHT_RAIL.draws(n, d)] for n in (2, 3, 4)}
    assert drawn == {
        2: [0, 1, 2, 3, 4, 5, 21, 22, 35],
        3: [0, 1, 2, 3, 4, 5, 6, 7, 28],
        4: [0, 1, 2, 3, 4, 5, 6, 7, 8],
    }


def test_the_validator_rule_is_the_probes_low_point() -> None:
    """`scripts.probe_rail_limit` still holds its own copy of the rule (s58-t47); until it
    imports this one, the two must name the same numbers."""
    import scripts.probe_rail_limit as prl

    assert STRAIGHT_RAIL.cell == prl.LENGTH_LOW.cell
    assert STRAIGHT_RAIL.stretch == prl.LENGTH_LOW.stretch
    assert STRAIGHT_RAIL.compress == prl.LENGTH_LOW.compress


def _live_rail_courses() -> dict[str, Course]:
    """The courses behind `probe_rail_limit.known_rails`, by the share code each was played as."""
    import scripts.probe_rail_limit as prl
    from scripts.probe_corpus_rails import repro_course
    from traxgen.parser import parse_course

    courses = {prl.RAIL_BOARD_CODES[name]: c for name, _, c in _rail_board.build_boards()}
    courses |= {code: repro_course(drop) for drop, code in prl.REPRO_CODES.items()}
    courses |= {prl.T21_CODES[name]: c for name, _, c in prl.build_boards(prl.T21_PLAN)}
    ec5 = _CORPUS / "EC5F4HNDRB.course"
    if ec5.exists():
        courses["EC5F4HNDRB"] = parse_course(ec5.read_bytes())
    return courses


@pytest.mark.integration
def test_every_rail_seen_live_gets_the_apps_verdict() -> None:
    """The 39 rails with a live outcome (s55-t11, t19, t52; s58-t15, t29, t43, t47): the
    validator flags exactly the ones the app did not draw. EC5F4HNDRB's two need the corpus."""
    import scripts.probe_rail_limit as prl

    known = prl.known_rails(_CORPUS)
    flagged = {
        code: {v.location.rail_index for v in _drop_rule(validate(c, _unlimited_inventory()))}
        for code, c in _live_rail_courses().items()
    }
    wrong = [(k.source, k.index, k.drawn) for k in known
             if (k.index in flagged[k.source.split()[0]]) is k.drawn]
    assert wrong == []
    assert len(known) == (39 if (_CORPUS / "EC5F4HNDRB.course").exists() else 37)
    assert sum(not k.drawn for k in known) == 14  # 5 on s55's boards, 9 on s58-t21's


# --- s55-t43: rail ends on level pieces and towers, transparent levels, pillar stackers ---
#
# Each test builds a small course by hand: a baseplate (layer 129), and where
# needed a LARGE_LAYER level (layer 1000) whose height is given in small
# stackers. The level sits over the baseplate's origin, so a level cell (0,0)
# and a baseplate cell (0,0) are the same world cell.

_BASE_ID = 129
_LEVEL_ID = 1000
_TOWER_RETAINER = 1001


def _level(*cells: CellConstructionData, small: int = 6, layer_id: int = _LEVEL_ID,
           kind: LayerKind = LayerKind.LARGE_LAYER) -> LayerConstructionData:
    """A level `small` small stackers up, over the baseplate's origin."""
    return LayerConstructionData(
        layer_id=layer_id, layer_kind=kind, layer_height=small * 0.36,
        world_hex_position=_ORIGIN, cell_construction_datas=cells,
    )


def _end(retainer: int, y: int, x: int) -> RailConstructionExitIdentifier:
    """A rail end at a ground port's height (0.27) on the named retainer's cell."""
    return RailConstructionExitIdentifier(
        retainer_id=retainer, cell_local_hex_pos=HexVector(y=y, x=x),
        side_hex_rot=0, exit_local_pos_y=0.27,
    )


def _straight_between(a: RailConstructionExitIdentifier,
                      b: RailConstructionExitIdentifier) -> RailConstructionData:
    return RailConstructionData(a, b, RailKind.STRAIGHT)


def _drop_rule(violations: list[Violation]) -> list[Violation]:
    return [v for v in violations if v.rule is Rule.RAIL_DROP_LIMIT]


def _level_rail_course(pad_h: int, *, level_end_on: int = _LEVEL_ID) -> Course:
    """A pad `pad_h` up on the baseplate, a short rail (2 cells) to a DROP on a level at
    layer_height 2.16, standing 7 up (s55-t61), and a CATCH under the DROP in the same world
    cell: s55-t37's layout."""
    base = _layer(
        _cell(TileKind.CATCH, y=0, x=0),
        _cell_with_h(TileKind.STARTER, h=pad_h, y=0, x=2),
        layer_id=_BASE_ID, kind=LayerKind.BASE_LAYER_PIECE,
    )
    level = _level(_cell(TileKind.DROP, y=0, x=0))
    rail = _straight_between(_end(_BASE_ID, 0, 2), _end(level_end_on, 0, 0))
    return _course_with(base, level, rails=(rail,))


@pytest.mark.parametrize("pad_h", [7, 8, 12])
def test_a_rail_onto_a_level_piece_over_a_catch_within_its_limit_is_silent(pad_h: int) -> None:
    """Falls of 0, 1 and 5 onto the DROP 7 up: the old rule skipped this cell (two tiles).
    A pad 12 up is s55-t52's live repro shape, drawn and carried: 6 before s55-t61."""
    course = _level_rail_course(pad_h)
    assert _drop_rule(validate(course, _unlimited_inventory())) == []


def test_a_rail_onto_a_level_piece_past_its_limit_is_an_error() -> None:
    """A fall of 6 onto the DROP 7 up is past a short rail's 5; read now, skipped before."""
    [v] = _drop_rule(validate(_level_rail_course(13), _unlimited_inventory()))
    assert v.severity is Severity.ERROR
    assert "13.0 and 7.0" in v.message


def test_the_corpus_rails_one_past_onto_a_level_are_within_the_limit() -> None:
    """s55-t39 and t52: the six app-saved rails one past their limit onto a level are inside
    it once a level tile stands 1 above its layer_height (s55-t61). s57-t9: PIY8D8HQN4's
    rail 129, onto a SMALL_LAYER, is a seventh.

    Under the drop limit the validator flagged 14 rails in 5 courses, all joining baseplate
    root tiles 16 to 29 past it. Under the length rule (s58-t58) it flags 2: PIY8D8HQN4's
    rails 86, (3, 27), and 95, (2, 34), the two drops the app refused live on `5WJPCP7SHX`
    (s58-t43). The other 12, EC5F4HNDRB's two drawn live among them, fit a longer rail."""
    if not _CORPUS.is_dir():
        pytest.skip("corpus not present")
    from traxgen.parser import parse_course

    flagged = set()
    for path in sorted(_CORPUS.glob("*.course")):
        try:
            course = parse_course(path.read_bytes())
        except Exception:
            continue
        for v in _drop_rule(validate(course, _unlimited_inventory())):
            flagged.add((path.stem, v.location.rail_index))
    one_past = {("2JCPSXVBWQ", 15), ("6RLIRZ87RW", 6), ("JLC8D7D7SJ", 67), ("KLISZQMOG4", 96),
                ("O9XUC98I8I", 13), ("Q39WQRO8WX", 26), ("PIY8D8HQN4", 129)}
    assert not flagged & one_past
    assert flagged == {("PIY8D8HQN4", 86), ("PIY8D8HQN4", 95)}


def test_a_rail_end_naming_the_baseplate_is_read_at_the_baseplate_piece() -> None:
    """s55-t37's first run: the level end named the baseplate, so it met the CATCH at 0.

    The app drew that board empty. The end resolves on the layer it names, so the
    pad 8 up against the CATCH at 0 is past the limit.
    """
    [v] = _drop_rule(validate(_level_rail_course(8, level_end_on=_BASE_ID), _unlimited_inventory()))
    assert "8.0 and 0.0" in v.message


def _tower_rail_course(child_h: int, pad_h: int) -> Course:
    """A stacker tower on the baseplate with a CURVE `child_h` above its top, and a short
    rail from the tower's retainer to a pad `pad_h` up two cells away."""
    tower = TileTowerTreeNodeData(
        index=0,
        construction_data=TileTowerConstructionData(
            kind=TileKind.STACKER_TOWER_CLOSED, height_in_small_stacker=0, hex_rotation=0,
            retainer_id=_TOWER_RETAINER,
        ),
        children=(_node(TileKind.CURVE, index=1, h=child_h),),
    )
    base = _layer(
        CellConstructionData(local_hex_position=_ORIGIN, tree_node_data=tower),
        _cell_with_h(TileKind.STARTER, h=pad_h, y=0, x=2),
        layer_id=_BASE_ID, kind=LayerKind.BASE_LAYER_PIECE,
    )
    rail = _straight_between(_end(_TOWER_RETAINER, 0, 0), _end(_BASE_ID, 0, 2))
    return _course_with(base, rails=(rail,))


def test_a_rail_end_on_a_tower_is_read_at_the_tower_child() -> None:
    """The tower is 14 tall, so its child stands at 14: a pad at 10 is within 5."""
    assert _drop_rule(validate(_tower_rail_course(0, 10), _unlimited_inventory())) == []


def test_a_rail_end_on_a_tower_past_its_limit_is_an_error() -> None:
    """Tower child at 14 + 2 = 16 against a pad at 10: 6, past a short rail's 5."""
    [v] = _drop_rule(validate(_tower_rail_course(2, 10), _unlimited_inventory()))
    assert "16.0 and 10.0" in v.message


def test_a_rail_end_on_a_cell_with_a_stacked_pair_is_not_read() -> None:
    """A layer cell whose tree holds two tiles names no single tile: the rail is skipped."""
    stacked = CellConstructionData(
        local_hex_position=_ORIGIN,
        tree_node_data=_node(TileKind.CURVE, children=(_node(TileKind.CURVE, index=1, h=20),)),
    )
    base = _layer(
        stacked, _cell(TileKind.STARTER, y=0, x=2),
        layer_id=_BASE_ID, kind=LayerKind.BASE_LAYER_PIECE,
    )
    rail = _straight_between(_end(_BASE_ID, 0, 0), _end(_BASE_ID, 0, 2))
    assert _drop_rule(validate(_course_with(base, rails=(rail,)), _unlimited_inventory())) == []


# Transparent levels against inventory.transparent_levels.

def _level_messages(course: Course, inventory=PRO_VERTICAL_STARTER_SET) -> list[Violation]:
    return [
        v for v in _budget_tiles_violations(validate(course, inventory))
        if v.message.startswith("Transparent level")
    ]


def test_one_level_fits_colbys_set() -> None:
    base = _layer(layer_id=_BASE_ID, kind=LayerKind.BASE_LAYER_PIECE)
    assert _level_messages(_course_with(base, _level())) == []


@pytest.mark.parametrize("second", [LayerKind.LARGE_LAYER, LayerKind.SMALL_LAYER])
def test_two_levels_are_over_colbys_set(second: LayerKind) -> None:
    """The PRO Vertical set has one transparent level; a large or small second is one over."""
    base = _layer(layer_id=_BASE_ID, kind=LayerKind.BASE_LAYER_PIECE)
    course = _course_with(base, _level(), _level(layer_id=1002, kind=second, small=12))
    [v] = _level_messages(course)
    assert v.severity is Severity.ERROR
    assert "placed 2, allowed 1" in v.message


def test_two_levels_fit_the_core_set() -> None:
    base = _layer(layer_id=_BASE_ID, kind=LayerKind.BASE_LAYER_PIECE)
    course = _course_with(base, _level(), _level(layer_id=1002, small=12))
    assert _level_messages(course, CORE_STARTER_SET) == []


# A level's pillars are stacks of stackers.

def _pillared_level(small: int, *, on_tower: bool = False) -> Course:
    """A level `small` up on three pillars from empty baseplate cells, or one from a tower."""
    cells = []
    pillars = [
        _pillar(lower_id=_BASE_ID, upper_id=_LEVEL_ID,
                lower_pos=HexVector(y=y, x=x), upper_pos=HexVector(y=y, x=x))
        for y, x in ((-2, 2), (0, -2), (2, 0))
    ]
    if on_tower:
        tower = TileTowerTreeNodeData(
            index=0,
            construction_data=TileTowerConstructionData(
                kind=TileKind.STACKER_TOWER_CLOSED, height_in_small_stacker=0,
                hex_rotation=0, retainer_id=_TOWER_RETAINER,
            ),
        )
        cells.append(CellConstructionData(local_hex_position=HexVector(y=-2, x=2),
                                          tree_node_data=tower))
        pillars[0] = _pillar(lower_id=_TOWER_RETAINER, upper_id=_LEVEL_ID,
                             upper_pos=HexVector(y=-2, x=2))
    base = _layer(*cells, layer_id=_BASE_ID, kind=LayerKind.BASE_LAYER_PIECE)
    return _course_with(base, _level(small=small), pillars=tuple(pillars))


def test_a_level_6_up_on_three_pillars_fits_colbys_stackers() -> None:
    """s55's level courses: 3 pillars of 6, 18 of the set's 49 units."""
    assert _stacker_violations(validate(_pillared_level(6), PRO_VERTICAL_STARTER_SET)) == []


def test_pillar_stackers_count_against_the_budget() -> None:
    """Three pillars of 18 are 54 units, past the set's 49 (20 large, 9 small)."""
    [v] = _stacker_violations(validate(_pillared_level(18), PRO_VERTICAL_STARTER_SET))
    assert "54 small-stacker units" in v.message


def test_odd_pillars_need_small_stackers() -> None:
    """Three pillars of 5 each need a small stacker; an inventory with none is short."""
    from dataclasses import replace
    from types import MappingProxyType

    no_small = replace(
        PRO_VERTICAL_STARTER_SET,
        tiles=MappingProxyType({**PRO_VERTICAL_STARTER_SET.tiles, TileKind.STACKER_SMALL: 0}),
    )
    [v] = _stacker_violations(validate(_pillared_level(5), no_small))
    assert "3 odd-height stack(s)" in v.message


def test_a_pillar_on_a_tower_counts_only_the_stackers_above_it() -> None:
    """A level 20 up with one pillar on a tower (top at 14): 6 + 20 + 20 = 46 units, which fit;
    counting the towered pillar from the baseplate would be 60."""
    assert _stacker_violations(
        validate(_pillared_level(20, on_tower=True), PRO_VERTICAL_STARTER_SET)
    ) == []
