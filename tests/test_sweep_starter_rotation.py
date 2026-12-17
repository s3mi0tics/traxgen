"""Tests for the starter-rotation sweep's offline logic.

The sweep needs a live upload endpoint and a booted emulator; none of that is
tested here. What IS tested is everything that decides what the sweep
*concluded* -- the enumeration, the variant builder, the resume key, and every
branch of `classify()`. A sweep whose classifier is wrong produces a confident,
well-formatted, false answer, which is the failure shape observation #12 names.

Four tests carry more weight than the rest:

  * `test_control_variant_is_byte_identical_to_generator` -- the precondition.
    If `build_variant` diverges from `generate_minimal()`, the sweep measures a
    course the app never certified while looking perfectly healthy.
  * `test_each_starter_rotation_produces_distinct_bytes` -- if the starter's
    `hex_rotation` never reaches the wire, all six sweep cells are the same
    course, the endpoint dedups them to one share code, and six identical
    `active` verdicts would read as "starter rotation is irrelevant". That is
    the finding this sweep is most likely to fake.
  * `test_probe_is_the_cell_the_rotating_exit_set_predicts` -- encodes *why*
    the probe sits at (NE, rot 2) rather than anywhere else, and pins the
    reading of the 2026-08-07 data that motivates the whole sweep.
  * `test_resume_key_separates_cells_that_differ_only_in_starter_rotation` --
    the goal sweep keyed cells on (y, x, rot); this sweep varies a fourth
    field, and a stale three-field key would silently copy one cell's verdict
    onto five others.

Path: traxgen/tests/test_sweep_starter_rotation.py
"""

from __future__ import annotations

import ast
import dataclasses
import hashlib
import json
from pathlib import Path

import pytest

from scripts.emulator import start_campaign
from scripts.sweep_starter_rotation import (
    BACKFILL_GOAL_ROT,
    CONTROL_GOAL_POS,
    CONTROL_GOAL_ROT,
    DIR_E,
    DIR_NE,
    DIR_NW,
    HELD_GOAL_POS,
    HELD_GOAL_ROT,
    INFORMATIVE_VERDICTS,
    PROBE_GOAL_POS,
    PROBE_GOAL_ROT,
    PROBE_STARTER_ROT,
    STARTER_ROTATIONS,
    StarterCell,
    _assert_control_matches_generator,
    _load_resume,
    _render_order,
    _write_sidecar,
    build_cells,
    build_variant,
    classify,
    direction_position,
)
from tests.test_android_foreground import MAIN_MENU_PNG, PNG_FRAME, FakeAdb, ctx_with
from traxgen.domain import Course, RailConstructionData, RailConstructionExitIdentifier
from traxgen.generator import generate_minimal
from traxgen.graph import (
    GOAL_KINDS,
    STARTER_KINDS,
    STARTER_PLATE_ONLY,
    ConnectionStatus,
    course_plate_positions,
    goal_rotation_for,
    placed_tiles,
    plate_offsets_from,
    start_goal_status,
)
from traxgen.hex import HEX_DIRECTIONS, ORIGIN, HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.serializer import serialize_course
from traxgen.types import RailKind, TileKind
from traxgen.validator import Rule, Severity, ValidationError, validate, validate_strict

# The rule derived on 2026-08-07 from the two observed connections.
DERIVED_RULE = lambda d: (d + 1) % 6  # noqa: E731


def _rendered(
    *,
    control: str = "active",
    sweep: dict[int, str] | None = None,
    probe: str = "inactive",
    backfill: str = "inactive",
) -> list[StarterCell]:
    """A fully-rendered cell list with the given verdicts, for classify() tests."""
    if sweep is None:
        sweep = dict.fromkeys(STARTER_ROTATIONS, "active")
    cells = build_cells()
    for cell in cells:
        match cell.kind:
            case "control":
                cell.placement = control
            case "sweep":
                cell.placement = sweep[cell.starter_rot]
            case "probe":
                cell.placement = probe
            case "backfill":
                cell.placement = backfill
    return cells


# --- Enumeration -----------------------------------------------------------


def test_build_cells_is_the_control_six_sweep_cells_a_probe_and_the_backfill() -> None:
    """Nine renders total, one of each supporting role."""
    cells = build_cells()
    kinds = [c.kind for c in cells]
    assert kinds.count("control") == 1
    assert kinds.count("sweep") == 6
    assert kinds.count("probe") == 1
    assert kinds.count("backfill") == 1
    assert len(cells) == 9


def test_every_goal_position_is_adjacent_to_the_starter() -> None:
    """Adjacency is the established connection mechanism; nothing here tests distance."""
    for cell in build_cells():
        assert ORIGIN.distance_to(HexVector(y=cell.y, x=cell.x)) == 1


def test_sweep_holds_one_goal_cell_and_varies_only_the_starter() -> None:
    """The sweep's whole design: one held target, six starter rotations."""
    sweep = [c for c in build_cells() if c.kind == "sweep"]
    assert {c.starter_rot for c in sweep} == set(STARTER_ROTATIONS)
    assert {(c.y, c.x, c.goal_rot) for c in sweep} == {
        (HELD_GOAL_POS.y, HELD_GOAL_POS.x, HELD_GOAL_ROT)
    }


def test_the_held_goal_is_a_known_active_cell_not_a_predicted_one() -> None:
    """E rot 1 was measured active on 2026-08-07; that is why it is the target.

    Holding a mispredicted cell instead would make a null result ambiguous
    between "the direction is unreachable" and "the coupling exists but never
    yields this rotation here" -- see the module docstring.
    """
    assert direction_position(DIR_E) == HELD_GOAL_POS
    assert HELD_GOAL_ROT == DERIVED_RULE(DIR_E) == 1


def test_every_cell_measures_a_distinct_geometry() -> None:
    """Two cells sharing a geometry would dedup to one share code on upload."""
    cells = build_cells()
    assert len({c.key for c in cells}) == len(cells)


def test_render_order_front_loads_the_two_known_actives() -> None:
    """A harness problem must cost 2 renders, not 9."""
    ordered = _render_order(build_cells())
    assert ordered[0].kind == "control"
    assert ordered[1].kind == "sweep" and ordered[1].starter_rot == 0
    assert [c.starter_rot for c in ordered[2:7]] == [1, 2, 3, 4, 5]
    assert {c.kind for c in ordered[7:]} == {"probe", "backfill"}


# --- Variant builder -------------------------------------------------------


def test_control_variant_is_byte_identical_to_generator() -> None:
    """The sweep's core precondition, asserted the way the script asserts it."""
    base = generate_minimal()
    _assert_control_matches_generator(base)  # raises if it diverges
    rebuilt = build_variant(
        base, starter_rot=0, goal_pos=CONTROL_GOAL_POS, goal_rot=CONTROL_GOAL_ROT
    )
    assert serialize_course(rebuilt) == serialize_course(base)


# sha256 over the serialized bytes of every variant `_every_variant()` yields,
# computed on 2026-12-01 (s55-t47) with the old builder, which edited
# `generate_minimal()`'s layer in place, and reproduced by the
# `layout.build_course` delegation before the old code was deleted.
EVERY_VARIANT_SHA256 = "9b07f9f3b5419ee64a53eb8a9fedaab0c39f5d77bdc2b6d7aa6648b1a68080ec"


def _every_variant() -> list[bytes]:
    """4,320 variants: the default starter and 19 explicit cells within 2 of the origin,
    each with a goal on all six neighbours, at every starter and goal rotation."""
    base = generate_minimal()
    starts: list[HexVector | None] = [None] + [
        HexVector(y=y, x=x)
        for y in range(-2, 3)
        for x in range(-2, 3)
        if ORIGIN.distance_to(HexVector(y=y, x=x)) <= 2
    ]
    payloads = []
    for starter_pos in starts:
        centre = ORIGIN if starter_pos is None else starter_pos
        for dy, dx in HEX_DIRECTIONS:
            for s in range(6):
                for r in range(6):
                    payloads.append(
                        serialize_course(
                            build_variant(
                                base,
                                starter_rot=s,
                                goal_pos=centre + HexVector(y=dy, x=dx),
                                goal_rot=r,
                                starter_pos=starter_pos,
                            )
                        )
                    )
    return payloads


def test_every_variant_keeps_the_bytes_it_had_before_delegation() -> None:
    """Moving `build_variant` onto `layout.build_course` changed no sweep's payload."""
    payloads = _every_variant()
    assert len(payloads) == 4320
    digest = hashlib.sha256(b"".join(payloads)).hexdigest()
    assert digest == EVERY_VARIANT_SHA256


def test_control_check_catches_generator_drift() -> None:
    """A generator whose layer drifts no longer matches the control.

    Before delegation the variant copied `base`'s layer, so the drift reached
    both sides and this check passed it (plan item 7(a)).
    """
    base = generate_minimal()
    layer = base.layer_construction_data[0]
    drifted = dataclasses.replace(
        base,
        layer_construction_data=(dataclasses.replace(layer, layer_height=-0.2),),
    )
    with pytest.raises(RuntimeError, match="byte-identical"):
        _assert_control_matches_generator(drifted)


def test_variant_refuses_a_starter_and_goal_on_one_cell() -> None:
    """Two tiles in one cell would measure neither."""
    with pytest.raises(ValueError, match="same cell"):
        build_variant(
            generate_minimal(),
            starter_rot=0,
            goal_pos=HexVector(y=1, x=1),
            goal_rot=0,
            starter_pos=HexVector(y=1, x=1),
        )


@pytest.mark.parametrize("starter_rot", STARTER_ROTATIONS)
def test_variant_sets_the_starter_rotation_and_leaves_it_at_the_origin(
    starter_rot: int,
) -> None:
    """The starter moves in rotation only -- never in position."""
    course = build_variant(
        generate_minimal(),
        starter_rot=starter_rot,
        goal_pos=HELD_GOAL_POS,
        goal_rot=HELD_GOAL_ROT,
    )
    cells = course.layer_construction_data[0].cell_construction_datas
    starter = next(
        c
        for c in cells
        if c.tree_node_data.construction_data.kind is TileKind.STARTER
    )
    assert starter.local_hex_position == ORIGIN
    assert starter.tree_node_data.construction_data.hex_rotation == starter_rot


def test_variant_moves_the_goal_and_introduces_no_rail() -> None:
    """Two tiles, zero rails -- the shape the app certified."""
    course = build_variant(
        generate_minimal(), starter_rot=3, goal_pos=PROBE_GOAL_POS, goal_rot=PROBE_GOAL_ROT
    )
    cells = course.layer_construction_data[0].cell_construction_datas
    assert len(cells) == 2
    goal = next(
        c
        for c in cells
        if c.tree_node_data.construction_data.kind is TileKind.GOAL_RAIL
    )
    assert goal.local_hex_position == PROBE_GOAL_POS
    assert goal.tree_node_data.construction_data.hex_rotation == PROBE_GOAL_ROT
    assert course.rail_construction_data == ()


def test_each_starter_rotation_produces_distinct_bytes() -> None:
    """If starter rotation never reaches the wire, the sweep measures one course six times.

    The endpoint dedups by content hash, so six identical payloads would return
    one share code and six identical `active` verdicts -- which classify() would
    read as STARTER_ROTATION_IRRELEVANT. That is a fabricated finding, not a
    null result, so it is guarded here as well as in the script's phase 0.
    """
    base = generate_minimal()
    digests = {
        serialize_course(
            build_variant(
                base, starter_rot=s, goal_pos=HELD_GOAL_POS, goal_rot=HELD_GOAL_ROT
            )
        )
        for s in STARTER_ROTATIONS
    }
    assert len(digests) == len(STARTER_ROTATIONS)


def test_the_two_live_directions_are_two_apart() -> None:
    """The reading that motivates the sweep: E (0) and NW (2) are the 2026-08-07 actives.

    Four "unreachable" directions look arbitrary until you notice the two live
    ones sit exactly two apart -- the signature of a starter with two exits.
    That reframes the derived rule as goal-side and total, with the *direction
    set* restricted rather than the rotation mapping.
    """
    live = {DIR_E, DIR_NW}
    assert (DIR_NW - DIR_E) % 6 == 2
    assert {d for d in range(6) if d not in live} == {1, 3, 4, 5}


def test_probe_is_the_cell_the_rotating_exit_set_predicts() -> None:
    """At s=1 the exit set {E, NW} becomes {NE, W}; NE takes goal rotation (d+1)%6."""
    s = PROBE_STARTER_ROT
    exits_at_s = {(DIR_E + s) % 6, (DIR_NW + s) % 6}
    assert exits_at_s == {DIR_NE, 3}
    assert direction_position(DIR_NE) == PROBE_GOAL_POS
    assert PROBE_GOAL_ROT == DERIVED_RULE(DIR_NE) == 2
    # And the held cell must die at s=1 under the same hypothesis.
    assert DIR_E not in exits_at_s


# --- classify(): every pre-declared condition -------------------------------


def test_inactive_control_is_harness_suspect_whatever_the_data_said() -> None:
    """A lying oracle outranks every reading taken through it."""
    verdict, _ = classify(_rendered(control="inactive"))
    assert verdict == "HARNESS_SUSPECT"


def test_inactive_s0_cell_is_a_replication_failure() -> None:
    """s=0 reproduces a 2026-08-07 measurement; disagreement invalidates the run."""
    sweep = dict.fromkeys(STARTER_ROTATIONS, "active") | {0: "inactive"}
    verdict, detail = classify(_rendered(sweep=sweep))
    assert verdict == "REPLICATION_FAILED"
    assert "2026-08-07" in detail


def test_active_backfill_cell_is_model_wrong() -> None:
    """NW connecting at rot 0 as well as rot 3 breaks one-rotation-per-direction."""
    verdict, detail = classify(_rendered(backfill="active"))
    assert verdict == "MODEL_WRONG"
    assert "NW" in detail


def test_model_wrong_outranks_a_clean_sweep_result() -> None:
    """The backfill can falsify the premise the sweep's own reading rests on."""
    verdict, _ = classify(_rendered(backfill="active", probe="inactive"))
    assert verdict == "MODEL_WRONG"


def test_all_six_active_with_a_dead_probe_means_starter_rotation_is_irrelevant() -> None:
    """The outcome that resolves #14 toward a partial function and unblocks M5.c."""
    verdict, detail = classify(_rendered())
    assert verdict == "STARTER_ROTATION_IRRELEVANT"
    assert "genuinely unreachable" in detail


def test_all_six_active_with_a_live_probe_means_rotation_unlocks_directions() -> None:
    """Not a contradiction: a starter already connects in two directions at s=0."""
    verdict, _ = classify(_rendered(probe="active"))
    assert verdict == "STARTER_UNLOCKS_DIRECTIONS"


def test_dead_s1_with_a_live_probe_means_the_exit_set_rotates() -> None:
    """The held cell dies exactly where a rotating exit set says it should."""
    sweep = dict.fromkeys(STARTER_ROTATIONS, "active") | {1: "inactive"}
    verdict, detail = classify(_rendered(sweep=sweep, probe="active"))
    assert verdict == "EXIT_SET_ROTATES"
    assert "total, not partial" in detail


def test_any_other_mixed_pattern_is_starter_rotation_matters() -> None:
    """Real coupling, neither modelled shape -- reported with the surviving rotations."""
    sweep = dict.fromkeys(STARTER_ROTATIONS, "active") | {3: "inactive", 4: "inactive"}
    verdict, detail = classify(_rendered(sweep=sweep))
    assert verdict == "STARTER_ROTATION_MATTERS"
    assert "[3, 4]" in detail


def test_a_live_probe_without_a_dead_s1_is_not_reported_as_exit_set_rotation() -> None:
    """The hypothesis requires the held cell to die at s=1, not merely the probe to live."""
    sweep = dict.fromkeys(STARTER_ROTATIONS, "active") | {2: "inactive"}
    verdict, _ = classify(_rendered(sweep=sweep, probe="active"))
    assert verdict == "STARTER_ROTATION_MATTERS"


def test_informative_verdicts_excludes_every_failure_condition() -> None:
    """Exit code 0 must mean "we learned something", not "the script finished"."""
    for failure in ("HARNESS_SUSPECT", "REPLICATION_FAILED", "MODEL_WRONG", "INCOMPLETE"):
        assert failure not in INFORMATIVE_VERDICTS
    assert {
        "STARTER_ROTATION_IRRELEVANT",
        "EXIT_SET_ROTATES",
        "STARTER_UNLOCKS_DIRECTIONS",
        "STARTER_ROTATION_MATTERS",
    } == INFORMATIVE_VERDICTS


# --- Resume ----------------------------------------------------------------


def test_resume_key_separates_cells_that_differ_only_in_starter_rotation(tmp_path) -> None:
    """A three-field key would copy one sweep cell's verdict onto all six."""
    prior = build_cells()
    for cell in prior:
        if cell.kind == "sweep" and cell.starter_rot == 2:
            cell.placement = "inactive"
            cell.code = "AAAAAAAAAA"
    sidecar = tmp_path / "results.json"
    _write_sidecar(sidecar, prior, {})

    fresh = build_cells()
    restored = _load_resume(sidecar, fresh)
    assert restored == 1
    by_rot = {c.starter_rot: c for c in fresh if c.kind == "sweep"}
    assert by_rot[2].placement == "inactive"
    assert all(by_rot[s].placement is None for s in STARTER_ROTATIONS if s != 2)


def test_resume_ignores_cells_that_never_got_a_verdict(tmp_path) -> None:
    """An upload_error or a render_error must not read back as a measurement."""
    prior = build_cells()
    for cell in prior:
        if cell.kind == "backfill":
            cell.upload_error = "UploadError: HTTP 520"
    sidecar = tmp_path / "results.json"
    _write_sidecar(sidecar, prior, {})

    fresh = build_cells()
    assert _load_resume(sidecar, fresh) == 0
    assert all(c.placement is None for c in fresh)


def test_sidecar_round_trips_every_field_classify_reads(tmp_path) -> None:
    """A crash mid-run must leave a file the resume path can actually use."""
    cells = _rendered()
    sidecar = tmp_path / "results.json"
    _write_sidecar(sidecar, cells, {"timestamp": "2026-08-08T00:00:00+00:00"})
    payload = json.loads(sidecar.read_text())
    assert payload["timestamp"] == "2026-08-08T00:00:00+00:00"
    assert len(payload["cells"]) == len(cells)
    assert {c["placement"] for c in payload["cells"]} == {"active", "inactive"}


def test_backfill_cell_is_the_one_the_goal_sweep_never_measured() -> None:
    """NW rot 0: HTTP 520 on upload, then a false active that was cleared."""
    backfill = next(c for c in build_cells() if c.kind == "backfill")
    assert (backfill.y, backfill.x) == (CONTROL_GOAL_POS.y, CONTROL_GOAL_POS.x)
    assert backfill.goal_rot == BACKFILL_GOAL_ROT == 0
    assert backfill.goal_rot != CONTROL_GOAL_ROT


# --- The campaign start every sweep and probe shares (s57-t19) ---------------
#
# `start_campaign` replaced a reset followed by a fixed 35 s sleep. These run
# the real `reset_to_main_menu` and `read_app_version` against `FakeAdb`, the
# stand-in for `adb` that records each command and answers from a script: the
# screen it serves decides whether the main-menu wait passes, so the wait's own
# logic is what is under test, not a stub of it.


def test_start_campaign_records_the_version_and_the_menu_wait(tmp_path) -> None:

    fake = FakeAdb(screencap_png=MAIN_MENU_PNG)
    meta: dict = {}

    assert start_campaign(ctx_with(fake), meta, tmp_path) is True
    assert meta["app_version"] == "2.8"
    assert "app_version_error" not in meta
    assert "menu_wait_error" not in meta
    [arrival] = meta["menu_arrivals"]
    assert arrival["polls"] == 1 and arrival["unreadable"] == []
    # The app was relaunched, not assumed: force-stop, then launch, then a screencap.
    order = [
        fake.index_of(lambda c: "force-stop" in c),
        fake.index_of(lambda c: "monkey" in c),
        fake.index_of(lambda c: "screencap" in c),
    ]
    assert order == sorted(order)


def test_start_campaign_waits_through_a_splash_rather_than_sleeping(tmp_path) -> None:
    """Two splash frames, then the menu: the wait polls until the menu shows."""

    fake = FakeAdb(screencap_pngs=[PNG_FRAME, PNG_FRAME, MAIN_MENU_PNG])
    meta: dict = {}

    assert start_campaign(ctx_with(fake), meta, tmp_path) is True
    assert meta["menu_arrivals"][0]["polls"] == 3


def test_start_campaign_reports_a_menu_that_never_comes(tmp_path) -> None:
    """False, with the reason in the sidecar and the last frame kept beside it."""

    meta: dict = {}

    assert start_campaign(ctx_with(FakeAdb(screencap_png=PNG_FRAME)), meta, tmp_path) is False
    assert meta["menu_wait_error"].startswith("UiConditionTimeout:")
    assert "menu_arrivals" not in meta
    assert list(tmp_path.glob("menu_wait_timeout_*.png"))


def test_start_campaign_records_a_version_it_could_not_read(tmp_path) -> None:
    """A dump with no versionName is recorded as missing, never guessed."""

    fake = FakeAdb(screencap_png=MAIN_MENU_PNG, package_dump="Unable to find package\n")
    meta: dict = {}

    assert start_campaign(ctx_with(fake), meta, tmp_path) is True
    assert meta["app_version"] is None
    assert meta["app_version_error"] == "dumpsys package carried no versionName"


@pytest.mark.parametrize(
    "module",
    [
        "run_sweep_queue",
        "probe_plate_membership",
        "probe_half_hole",
        "probe_plate_boundary",
        "sweep_goal_rotation",
        "sweep_starter_rotation",
        "sweep_parity_model",
    ],
)
def test_no_campaign_sleeps_a_fixed_settle(module: str) -> None:
    """The fixed settle is gone from every campaign, not moved somewhere else."""
    source = (Path(__file__).parents[1] / "scripts" / f"{module}.py").read_text()
    code = [line for line in source.splitlines() if not line.lstrip().startswith("#")]
    assert not any("sleep(SETTLE_SECONDS" in line for line in code)
    assert not any("import" in line and "SETTLE_SECONDS" in line for line in code)
    assert not any(line.strip() == "SETTLE_SECONDS," for line in code)


def _render_calls(module: str) -> list[ast.Call]:
    """Every `render_course(...)` call in a campaign's source."""
    source = (Path(__file__).parents[1] / "scripts" / f"{module}.py").read_text()
    return [
        node
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "render_course"
    ]


@pytest.mark.parametrize(
    "module",
    [
        "probe_plate_membership",
        pytest.param(
            "probe_plate_boundary",
            marks=pytest.mark.xfail(
                strict=True,
                reason="s59-t20 held it back: the fake device in "
                "tests/test_probe_plate_boundary.py never shows the link dialog",
            ),
        ),
        "sweep_goal_rotation",
        "sweep_parity_model",
        "sweep_side_hex_rot",
        "sweep_starter_rotation",
    ],
)
def test_every_campaign_render_opens_its_course_by_share_link(module: str) -> None:
    """Every `render_course` call in a campaign passes `by_link=True` (s59-t20).

    Left out, the library falls back to the typed route, which garbled codes in
    s41-t3. `probe_half_hole` renders through `probe_plate_boundary.render_arm`.
    """
    calls = _render_calls(module)
    assert calls, f"no render_course call found in scripts/{module}.py"
    typed = [
        call.lineno
        for call in calls
        if not any(
            kw.arg == "by_link" and isinstance(kw.value, ast.Constant) and kw.value.value is True
            for kw in call.keywords
        )
    ]
    assert typed == [], f"scripts/{module}.py, lines {typed}: pass by_link=True"


# --- moved from tests/test_graph.py (s58-t7): they build courses with `build_variant` ---


EDGE = HexVector(0, 1)
INTERIOR = HexVector(-3, 2)


def _start_goal_violations(course: Course) -> list:
    return [
        v
        for v in validate(course, PRO_VERTICAL_STARTER_SET)
        if v.rule is Rule.START_GOAL_CONNECTED
    ]


def _with_goal_kind(course: Course, kind: TileKind) -> Course:
    """The same course with every goal tile re-kinded -- geometry untouched."""
    layers = []
    for layer in course.layer_construction_data:
        cells = []
        for cell in layer.cell_construction_datas:
            node = cell.tree_node_data
            data = node.construction_data
            if data.kind in GOAL_KINDS:
                node = dataclasses.replace(
                    node, construction_data=dataclasses.replace(data, kind=kind)
                )
            cells.append(dataclasses.replace(cell, tree_node_data=node))
        layers.append(dataclasses.replace(layer, cell_construction_datas=tuple(cells)))
    return dataclasses.replace(course, layer_construction_data=tuple(layers))


def test_the_other_certified_shape_s1_ne_also_passes() -> None:
    """The 2026-08-08 sweep's one active cell at s=1: NE (-1,1), goal rot 2."""
    course = build_variant(
        generate_minimal(), starter_rot=1, goal_pos=HexVector(-1, 1), goal_rot=2
    )
    assert start_goal_status(course) is ConnectionStatus.CONNECTED
    assert _start_goal_violations(course) == []


def test_a_wrong_goal_rotation_is_a_validator_error() -> None:
    course = build_variant(
        generate_minimal(), starter_rot=0, goal_pos=HexVector(-1, 0), goal_rot=4
    )
    (violation,) = _start_goal_violations(course)
    assert violation.severity is Severity.ERROR
    with pytest.raises(ValidationError):
        validate_strict(course, PRO_VERTICAL_STARTER_SET)


def test_a_goal_basin_at_a_wrong_rotation_is_not_a_validator_error() -> None:
    """The course-level face of the kind-blind key: `START_GOAL_CONNECTED`.

    `GOAL_BASIN` is in the PRO Vertical Starter-Set inventory, so it is a
    piece the generator will be asked to place once it takes a build palette
    (plan item 14; `vision.md`'s user story). Today only a hand-built course
    reaches it -- `generate_minimal()` emits GOAL_RAIL and the CLI has no
    piece option -- which is why this test rebuilds one. Before s33 it
    validated as a measured-disconnected ERROR off campaigns that only ever
    rendered GOAL_RAIL. UNMEASURED reports as WARNING (D034: severities mirror
    the epistemics), and the rail-kinded twin beside it keeps the ERROR.
    """
    rail = build_variant(
        generate_minimal(), starter_rot=0, goal_pos=HexVector(-1, 0), goal_rot=4
    )
    basin = _with_goal_kind(rail, TileKind.GOAL_BASIN)
    assert {t.kind for t in placed_tiles(basin)} == {TileKind.STARTER, TileKind.GOAL_BASIN}
    assert start_goal_status(rail) is ConnectionStatus.DISCONNECTED
    (violation,) = _start_goal_violations(rail)
    assert violation.severity is Severity.ERROR
    assert start_goal_status(basin) is ConnectionStatus.UNMEASURED
    (violation,) = _start_goal_violations(basin)
    assert violation.severity is Severity.WARNING


def test_a_dead_direction_at_a_swept_rotation_is_a_validator_error() -> None:
    """At s=1 only NE connects; the certified NW geometry is measured dead."""
    course = build_variant(
        generate_minimal(), starter_rot=1, goal_pos=HexVector(-1, 0), goal_rot=3
    )
    (violation,) = _start_goal_violations(course)
    assert violation.severity is Severity.ERROR


@pytest.mark.parametrize(
    ("starter_rot", "goal_pos", "goal_rot"),
    [
        (0, HexVector(0, 1), 1), (0, HexVector(-1, 0), 3),
        (1, HexVector(-1, 1), 2),
        (2, HexVector(0, 1), 1), (2, HexVector(-1, 0), 3),
        (3, HexVector(-1, 1), 2),
        (4, HexVector(0, 1), 1), (4, HexVector(-1, 0), 3),
        (5, HexVector(-1, 1), 2),
    ],
)
def test_every_measured_active_geometry_passes_at_course_level(
    starter_rot: int, goal_pos: HexVector, goal_rot: int
) -> None:
    """The full parity table, replayed as whole courses through the validator:
    all nine harness-certified geometries classify CONNECTED."""
    course = build_variant(
        generate_minimal(), starter_rot=starter_rot, goal_pos=goal_pos, goal_rot=goal_rot
    )
    assert start_goal_status(course) is ConnectionStatus.CONNECTED
    assert _start_goal_violations(course) == []


def test_a_course_with_rails_is_out_of_scope_for_the_rule() -> None:
    """Railed connection paths are unmodeled (open unknowns #2, #7): the rule
    must stay silent rather than manufacture findings about them."""
    exit_1 = RailConstructionExitIdentifier(
        retainer_id=100, cell_local_hex_pos=HexVector(0, 0), side_hex_rot=0, exit_local_pos_y=0.0
    )
    exit_2 = RailConstructionExitIdentifier(
        retainer_id=100, cell_local_hex_pos=HexVector(-1, 0), side_hex_rot=3, exit_local_pos_y=0.0
    )
    rail = RailConstructionData(
        exit_1_identifier=exit_1, exit_2_identifier=exit_2, rail_kind=RailKind.STRAIGHT
    )
    disconnected = build_variant(
        generate_minimal(), starter_rot=0, goal_pos=HexVector(-1, 0), goal_rot=4
    )
    railed = dataclasses.replace(disconnected, rail_construction_data=(rail,))
    assert _start_goal_violations(railed) == []


def test_the_interior_sw_course_is_no_longer_a_false_error() -> None:
    """The bug report, executable.

    SW at an interior starter rendered **active** on 2026-08-21 after being dark
    in all six exhaustive corner sweeps. Before s22 this course classified
    DISCONNECTED and `START_GOAL_CONNECTED` threw ERROR at it -- a validator
    rejecting a geometry the app had certified. It now classifies from the run
    that measured it.
    """
    direction = 4  # SW
    goal_pos = INTERIOR.neighbor(direction)
    course = build_variant(
        generate_minimal(),
        starter_rot=0,
        starter_pos=INTERIOR,
        goal_pos=goal_pos,
        goal_rot=goal_rotation_for(direction),
    )
    assert start_goal_status(course) is ConnectionStatus.CONNECTED
    assert _start_goal_violations(course) == []


@pytest.mark.parametrize("direction", [0, 2, 4])  # E, NW, SW -- the interior run's live set
def test_every_live_cell_of_the_interior_run_passes_at_course_level(
    direction: int,
) -> None:
    """All three cells the interior run rendered active, replayed as whole courses."""
    course = build_variant(
        generate_minimal(),
        starter_rot=0,
        starter_pos=INTERIOR,
        goal_pos=INTERIOR.neighbor(direction),
        goal_rot=goal_rotation_for(direction),
    )
    assert start_goal_status(course) is ConnectionStatus.CONNECTED


def test_an_off_plate_goal_at_a_rendered_position_is_a_measured_error() -> None:
    """The edge run's E cell: port-allowed, off-plate, and it rendered inactive.

    That is a measured negative at a rendered position, so ERROR is the honest
    severity -- the same claim the corner rows earn, now for the plate term.
    """
    direction = 0  # E, off-plate from (0,1)
    course = build_variant(
        generate_minimal(),
        starter_rot=0,
        starter_pos=EDGE,
        goal_pos=EDGE.neighbor(direction),
        goal_rot=goal_rotation_for(direction),
    )
    assert start_goal_status(course) is ConnectionStatus.DISCONNECTED
    (violation,) = _start_goal_violations(course)
    assert violation.severity is Severity.ERROR


def test_an_unrendered_starter_position_warns_rather_than_errors() -> None:
    """The minimum honest behaviour off the measured positions.

    The conjunction predicts this course connects, and no render has visited the
    cell -- so the rule warns. Before s22 the position was invisible and the
    corner table answered for it; a wrong answer here was an ERROR.
    """
    starter = HexVector(y=-2, x=3)
    direction = 4  # SW: on-plate here, and port-allowed at rotation 0
    course = build_variant(
        generate_minimal(),
        starter_rot=0,
        starter_pos=starter,
        goal_pos=starter.neighbor(direction),
        goal_rot=goal_rotation_for(direction),
    )
    assert start_goal_status(course) is ConnectionStatus.UNMEASURED
    (violation,) = _start_goal_violations(course)
    assert violation.severity is Severity.WARNING
    validate_strict(course, PRO_VERTICAL_STARTER_SET)


def test_plate_membership_is_local_even_when_the_layer_sits_off_origin() -> None:
    """The board can sit anywhere in the world; membership is a fact about the board.

    Every other fixture in this suite puts the layer's world_hex_position at the
    origin, so local and world coordinates coincide and a bug that reads the
    starter's *world* position where its *board* position belongs is invisible
    to all of them -- the s22 panel review demonstrated exactly that mutation
    passing the full suite. This course breaks the coincidence: the layer is
    translated so the interior starter's world position lands on (0, 0), the
    plate corner. Confusing the frames turns the render-certified SW course
    into the corner's measured-dead SW -- DISCONNECTED at ERROR severity, the
    original s22 symptom -- while the honest local reading keeps it CONNECTED.
    """
    direction = 4  # SW -- rendered active at the interior on 2026-08-21
    course = build_variant(
        generate_minimal(),
        starter_rot=0,
        starter_pos=INTERIOR,
        goal_pos=INTERIOR.neighbor(direction),
        goal_rot=goal_rotation_for(direction),
    )
    moved_layers = tuple(
        dataclasses.replace(layer, world_hex_position=HexVector(y=3, x=-2))
        for layer in course.layer_construction_data
    )
    moved = dataclasses.replace(course, layer_construction_data=moved_layers)
    starter_world = {
        t.world_pos for t in placed_tiles(moved) if t.kind in STARTER_KINDS
    }
    assert starter_world == {HexVector(0, 0)}  # the trap is armed: world == corner
    assert start_goal_status(moved) is ConnectionStatus.CONNECTED
    assert _start_goal_violations(moved) == []


def test_the_layout_is_read_relative_to_the_starters_own_plate() -> None:
    """Translating the whole course leaves the recorded layout unchanged.

    This is why the record keys on offsets rather than absolute world
    positions, and it is not a free choice: under absolute keying the s22
    moved-board fixture above would return UNMEASURED, and so would the
    world/local confusion it exists to catch -- the two become
    indistinguishable and the blind spot #26 closed reopens.

    What the choice assumes is that the absolute world offset of a course does
    not affect connection. No render has tested that; every campaign to date
    sits at world (0, 0). The shipped model has always claimed it, because
    `connection_status` never sees a world coordinate at all. The test states
    the claim rather than establishing it.
    """
    course = build_variant(
        generate_minimal(), starter_rot=0, goal_pos=HexVector(-1, 0), goal_rot=3
    )
    moved = dataclasses.replace(
        course,
        layer_construction_data=tuple(
            dataclasses.replace(layer, world_hex_position=HexVector(y=7, x=-4))
            for layer in course.layer_construction_data
        ),
    )
    assert course_plate_positions(course) != course_plate_positions(moved)

    for variant in (course, moved):
        (starter,) = [t for t in placed_tiles(variant) if t.kind in STARTER_KINDS]
        offsets = plate_offsets_from(course_plate_positions(variant), starter)
        assert offsets == STARTER_PLATE_ONLY
        assert start_goal_status(variant) is ConnectionStatus.CONNECTED
