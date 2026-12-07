"""
Tests for the SkyTrax (save version 7) schema and parser.

Upstream is lfrancke/murmelbahn at e5a3d692e132 (lib/src/app/course.rs,
layer.rs, rail.rs, skytrax.rs). The enum tables below are copied from there,
so a renumbered or respelled member fails a test rather than a render.

Fixtures:
  - tests/fixtures/oracle/{4YCV8JHLX7,X3WEQ6F296}.course: app-built v7 courses,
    already committed (plan.md, Artifact status).
  - tests/fixtures/skytrax/*.dump.txt: murmelbahn's /api/course/{code}/dump for
    those two codes, fetched 2026-12-07 (s57-t4).
  - A synthetic course built byte by byte in `_synthetic_course`, for the
    parts the two oracles do not exercise (rails, pillars, walls, connectors,
    stacked tiles, set signal modes). No corpus file is committed (D043).

Path: traxgen/tests/test_skytrax.py
"""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

import pytest

from traxgen._diff import diff_structures
from traxgen._dump_format import _name_to_camel, skytrax_course_to_dump_dict
from traxgen.domain import Course, SkyTraxCourse
from traxgen.parser import (
    UnsupportedVersionError,
    parse_any_course,
    parse_course,
    parse_skytrax_course,
)
from traxgen.types import (
    CourseElementGeneration,
    CourseSaveDataVersion,
    LayerKind,
    LightStoneColorMode,
    PowerSignalMode,
    RailKind,
    TileKind,
)

FIXTURES = Path(__file__).parent / "fixtures"
ORACLE_CODES = ["4YCV8JHLX7", "X3WEQ6F296"]
CORPUS = Path.home() / "Claude" / "Projects" / "traxgen-corpus" / "raw"


# --- Enum fidelity: names and numbers copied from upstream ------------------

UPSTREAM_TILE_KINDS_94_126 = [
    "ElectricCannon", "K2In1Slope", "K3In1Slope", "K120DoubleCurveSlope",
    "KBoomerangSlope", "KCrossingSlope", "KCurveSlope1", "KCurveSlope2",
    "KJumpCrossingSlope", "Kst2In1L", "Kst2In1R", "Kst120CatchDrop60L",
    "Kst120CatchDrop60R", "Kst180Catch6060", "KstCrossingCatchDrop",
    "KstCurveCatch", "KstCurveDrop", "KstFinish", "KstGtDrop", "KstHs5",
    "KstHs20", "KstMultiCatchDrop", "KstMultiCatcher",
    "KstSpiral120CatchDropCatchL", "KstSpiral120CatchDropCatchR",
    "KstSpiral180CatchDropL", "KstSpiral180CatchDropR", "KstSpiral240CatchL",
    "KstSpiral240CatchR", "KstSpiral300L", "KstSpiral300R", "KstStarter",
    "Kst3In1",
]


def test_tile_kinds_94_to_126_match_upstream() -> None:
    """Every SkyTrax tile kind has upstream's number and renders as upstream's name."""
    got = [(k.value, _name_to_camel(k.name)) for k in TileKind if k.value >= 94]
    assert got == list(enumerate(UPSTREAM_TILE_KINDS_94_126, start=94))


def test_pre_skytrax_tile_kinds_are_untouched() -> None:
    """The 93 older members keep their numbers, with the gap at 76 still open."""
    old = [k.value for k in TileKind if k.value < 94]
    assert old == [v for v in range(94) if v != 76]


def test_generation_10_to_13_match_upstream() -> None:
    got = [(g.value, _name_to_camel(g.name)) for g in CourseElementGeneration if g.value >= 10]
    assert got == [(10, "Autumn2024"), (11, "Spring2025"), (12, "Advent2025"), (13, "SkyTrax")]


def test_save_versions_6_and_7_match_upstream() -> None:
    assert _name_to_camel(CourseSaveDataVersion(6).name) == "PreSkyTraxDuringDevelopment"
    assert _name_to_camel(CourseSaveDataVersion(7).name) == "SkyTrax"


def test_rail_kinds_17_to_22_match_upstream() -> None:
    got = [(r.value, _name_to_camel(r.name)) for r in RailKind if r.value >= 17]
    assert got == [(17, "KstBernoulliL"), (18, "KstBernoulliR"), (19, "KstSlide60L"),
                   (20, "KstSlide60R"), (21, "KstSlide120L"), (22, "KstSlide120R")]


# --- The two app-built oracle fixtures -------------------------------------

@pytest.mark.parametrize("code", ORACLE_CODES)
def test_oracle_matches_murmelbahn_dump(code: str) -> None:
    """An app-built v7 course parses to the same structure murmelbahn's /dump serves."""
    course = parse_skytrax_course((FIXTURES / "oracle" / f"{code}.course").read_bytes())
    expected = json.loads((FIXTURES / "skytrax" / f"{code}.dump.txt").read_text())
    diffs = diff_structures(skytrax_course_to_dump_dict(course), expected)
    assert not diffs, "\n".join(str(d) for d in diffs)


def test_oracle_carries_the_certified_geometry() -> None:
    """4YCV8JHLX7 is STARTER@(0,0) rot 0 + GOAL_RAIL@(-1,0) rot 3 on one baseplate."""
    course = parse_skytrax_course((FIXTURES / "oracle" / "4YCV8JHLX7.course").read_bytes())
    assert course.generation is CourseElementGeneration.SKY_TRAX
    [layer] = course.layers
    assert layer.layer_kind is LayerKind.BASE_LAYER_PIECE
    assert layer.small_stacker_height == 0
    cells = [(c.local_hex_position.y, c.local_hex_position.x,
              c.tree_node_data.construction_data.kind,
              c.tree_node_data.construction_data.hex_rotation) for c in layer.cells]
    assert cells == [(0, 0, TileKind.STARTER, 0), (-1, 0, TileKind.GOAL_RAIL, 3)]
    assert course.connectors == ()


@pytest.mark.parametrize("code", ORACLE_CODES)
def test_sha256_tail_is_the_hash_of_everything_before_it(code: str) -> None:
    data = (FIXTURES / "oracle" / f"{code}.course").read_bytes()
    course = parse_skytrax_course(data)
    assert course.sha256 == hashlib.sha256(data[:-32]).digest()


# --- Version dispatch ------------------------------------------------------

def test_parse_course_refuses_v7_instead_of_misreading_it() -> None:
    """The v4 entry point must not read a v7 body through the v4 layout."""
    data = (FIXTURES / "oracle" / "4YCV8JHLX7.course").read_bytes()
    with pytest.raises(UnsupportedVersionError, match="SKY_TRAX"):
        parse_course(data)


def test_unsupported_version_is_a_value_error() -> None:
    """Callers that skip unparseable corpus files on ValueError keep skipping v7."""
    assert issubclass(UnsupportedVersionError, ValueError)


def test_parse_any_course_dispatches_on_version() -> None:
    assert isinstance(parse_any_course((FIXTURES / "GDZJZA3J3T.course").read_bytes()), Course)
    v7 = parse_any_course((FIXTURES / "oracle" / "4YCV8JHLX7.course").read_bytes())
    assert isinstance(v7, SkyTraxCourse)


def test_version_6_is_refused_by_every_entry_point() -> None:
    """Upstream recognises v6 in the header but has no body parser; neither do we."""
    data = bytearray((FIXTURES / "oracle" / "4YCV8JHLX7.course").read_bytes())
    data[16:20] = struct.pack("<I", 6)
    for parse in (parse_course, parse_skytrax_course, parse_any_course):
        with pytest.raises(UnsupportedVersionError, match="PRE_SKY_TRAX"):
            parse(bytes(data))


def test_parse_skytrax_course_refuses_a_v4_file() -> None:
    with pytest.raises(UnsupportedVersionError, match="POWER_2022"):
        parse_skytrax_course((FIXTURES / "GDZJZA3J3T.course").read_bytes())


# --- Damage is named, not skipped ------------------------------------------

def _rehash(body: bytes) -> bytes:
    return body + hashlib.sha256(body).digest()


def test_a_changed_byte_fails_the_sha256_check() -> None:
    data = bytearray((FIXTURES / "oracle" / "4YCV8JHLX7.course").read_bytes())
    data[0] ^= 0xFF  # inside the GUID, so the body still parses
    with pytest.raises(ValueError, match="sha256 tail does not match"):
        parse_skytrax_course(bytes(data))


def test_an_extra_byte_fails_the_tail_length_check() -> None:
    data = (FIXTURES / "oracle" / "4YCV8JHLX7.course").read_bytes()
    body = data[:-32] + b"\x00"
    with pytest.raises(ValueError, match="32-byte sha256 tail, found 33"):
        parse_skytrax_course(_rehash(body))


def test_a_truncated_file_fails() -> None:
    data = (FIXTURES / "oracle" / "4YCV8JHLX7.course").read_bytes()
    with pytest.raises(ValueError):
        parse_skytrax_course(data[:-40])


# --- A synthetic course for the parts the oracles leave empty --------------

def _i32(*values: int) -> bytes:
    return struct.pack(f"<{len(values)}i", *values)


def _u32(*values: int) -> bytes:
    return struct.pack(f"<{len(values)}I", *values)


_UNSET = 0x80000000
_NO_RETAINER = -2147483647


def _tile(index: int, kind: TileKind, height: int, rot: int, retainer: int,
          power: int = _UNSET, light: int = _UNSET, children: tuple[bytes, ...] = ()) -> bytes:
    """One tree node: index, child count, kind, height, rotation, retainer, power, light."""
    return (_i32(index, len(children)) + _u32(kind) + _i32(height, rot, retainer)
            + _u32(power, light) + b"".join(children))


def _synthetic_course() -> bytes:
    """A v7 course built from the layout in skytrax.rs, every section non-empty."""
    header = b"\x11" * 16 + _u32(7)
    meta = struct.pack("<Q", 1_700_000_000_000) + bytes([3]) + b"sky" + _i32(-1) + _u32(1, 0) \
        + _i32(2) + b"\x01"
    generation = _u32(13)

    tower = _tile(0, TileKind.STACKER, 0, 0, 1000,
                  children=(_tile(1, TileKind.KST_STARTER, 1, 2, _NO_RETAINER,
                                  power=PowerSignalMode.GREEN,
                                  light=LightStoneColorMode.WHITE),))
    finish = _tile(2, TileKind.KST_FINISH, 0, 5, _NO_RETAINER)
    base = (_i32(129) + _u32(LayerKind.BASE_LAYER_PIECE) + _i32(-3, 2) + _i32(0) + _i32(2)
            + _i32(0, 0) + tower + _i32(-1, 1) + finish)
    level = (_i32(1001) + _u32(LayerKind.SMALL_LAYER) + _i32(-1, 3) + _i32(7) + _i32(0))
    layers = _i32(2) + base + level

    def exit_(retainer: int, y: int, x: int, side: int, pos_y: float) -> bytes:
        return _i32(retainer, y, x, side) + struct.pack("<f", pos_y)

    rail = exit_(1000, 0, 0, 3, 0.63) + exit_(129, -1, 1, 0, 0.27) + _u32(RailKind.KST_SLIDE_60_L)
    rails = _i32(1) + rail
    pillars = _i32(1) + _i32(129, -2, 2, 1001, 0, 0)
    balcony = _i32(1002) + _u32(1) + _i32(4, 2) + b"\x01" + _i32(0, 0) \
        + _tile(0, TileKind.KST_HS_5, 0, 1, _NO_RETAINER)
    walls = _i32(1) + _i32(1000, 0, 0, 1003, -4, 4) + _i32(1) + balcony
    connectors = _i32(2) + _i32(3, -2, 7) + _i32(-1, 4, 0)
    return _rehash(header + meta + generation + layers + rails + pillars + walls + connectors)


def test_synthetic_course_parses_every_section() -> None:
    course = parse_skytrax_course(_synthetic_course())
    assert course.header.version is CourseSaveDataVersion.SKY_TRAX
    assert course.meta_data.title == "sky"
    assert course.generation is CourseElementGeneration.SKY_TRAX

    base, level = course.layers
    assert (base.layer_id, base.position.y, base.position.x) == (129, -3, 2)
    assert (level.layer_kind, level.small_stacker_height, level.cells) == (
        LayerKind.SMALL_LAYER, 7, ())
    tower = base.cells[0].tree_node_data
    [child] = tower.children
    assert child.construction_data.kind is TileKind.KST_STARTER
    assert child.construction_data.power_signal_mode is PowerSignalMode.GREEN
    assert child.construction_data.light_stone_color_mode is LightStoneColorMode.WHITE
    assert tower.construction_data.power_signal_mode is None
    assert base.cells[1].tree_node_data.construction_data.kind is TileKind.KST_FINISH

    [rail] = course.rails
    assert rail.rail_kind is RailKind.KST_SLIDE_60_L
    assert rail.exit_1_identifier.exit_local_pos_y == pytest.approx(0.63)
    assert rail.materialized is None
    [pillar] = course.pillars
    assert (pillar.lower_layer_id, pillar.upper_layer_id) == (129, 1001)
    [wall] = course.walls
    [balcony] = wall.balcony_construction_datas
    assert balcony.cell_construction_data.tree_node_data.construction_data.kind \
        is TileKind.KST_HS_5
    assert [(c.pos_x, c.pos_y, c.height) for c in course.connectors] == [(3, -2, 7), (-1, 4, 0)]


def test_connector_reads_x_before_y() -> None:
    """skytrax.rs declares pos_x, then pos_y: the opposite of a HexVector's (y, x)."""
    [first, _] = parse_skytrax_course(_synthetic_course()).connectors
    assert (first.pos_x, first.pos_y) == (3, -2)


def test_a_negative_count_is_refused() -> None:
    data = _synthetic_course()[:-32]
    # The connector count is the 4 bytes before its two 12-byte connectors.
    at = len(data) - 24 - 4
    with pytest.raises(ValueError, match="negative connector count"):
        parse_skytrax_course(_rehash(data[:at] + _i32(-1) + data[at + 4:]))


# --- The local corpus, when present ----------------------------------------

@pytest.mark.skipif(not CORPUS.is_dir(), reason="corpus not present (D043)")
def test_every_v7_corpus_course_parses() -> None:
    """All of the corpus's v7 files parse, sha256 tail included (31 on 2026-12-07)."""
    v7 = [p for p in sorted(CORPUS.glob("*.course"))
          if struct.unpack("<I", p.read_bytes()[16:20])[0] == 7]
    assert v7
    for path in v7:
        parse_skytrax_course(path.read_bytes())
