# Path: traxgen/tests/test_audit_checker_corpus.py
"""The track rules against courses people saved in the app (s58-t10).

Two corpus courses are vendored as bytes, since tests/fixtures/ is outside this
task's scope: QCRMPL7P75 and CABTUQ77JR, both v3 and app-saved, fetched from
murmelbahn on 2026-08-19 (`~/Claude/Projects/traxgen-corpus/raw/`).
"""

from __future__ import annotations

import base64
import dataclasses
import hashlib
import struct
from pathlib import Path

import pytest

import scripts.audit_checker_corpus as acc
from traxgen.hex import HexVector
from traxgen.layout import TilePlacement, build_course
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus
from traxgen.types import TileKind

QCRMPL7P75 = base64.b64decode(
    "7W83EwIFKU2TRyEFoKT8rgMAAADy+dKWfgEAAAdLQ18wMV8x/////wEAAAAAAAAAAAAAAAABAAAAgwAAAAAAAADN"
    "zEy+AAAAAAAAAAAJAAAA/////wAAAAABAAAAAAAAAAIAAAAAAAAAAwAAAAEAAID+////AAAAAAIAAAAAAAAAAgAA"
    "AAAAAAADAAAAAQAAgP7///8BAAAABgAAAAAAAAACAAAAAAAAAAAAAAABAACA/f///wEAAAAHAAAAAAAAAA4AAAAA"
    "AAAAAgAAAAEAAID/////AgAAAAkAAAAAAAAAAgAAAAAAAAABAAAAAQAAgPr///8EAAAAFgAAAAAAAAACAAAABgAA"
    "AAQAAAABAACA/P///wUAAAAYAAAAAAAAAAEAAAAGAAAAAAAAAAEAAID7////BQAAABkAAAAAAAAABAAAAAYAAAAA"
    "AAAAAQAAgPr///8FAAAAGgAAAAAAAAACAAAABgAAAAMAAAABAACAAwAAAIMAAAD9////AQAAAAEAAABxPYo+gwAA"
    "APr///8EAAAABAAAAHE9ij4AAAAAgwAAAP////8CAAAAAQAAAHE9ij6DAAAA/P///wUAAAAEAAAAcT2KPgAAAACD"
    "AAAA/////wAAAAACAAAAcT2KPoMAAAD/////AgAAAAUAAABxPYo+AAAAAAAAAAAGAAAAAAAAAA=="
)
CABTUQ77JR = base64.b64decode(
    "dWxTB4IEhky7M2DgV723lwMAAABOBTanfgEAAAhHS0NfMDJfMf////8BAAAAAAAAAAAAAAAAAgAAAIMAAAAAAAAA"
    "zcxMvgAAAAAAAAAACAAAAP////8BAAAABQAAAAAAAAAIAAAAAgAAAAAAAAABAACA/v///wEAAAAGAAAAAAAAAAIA"
    "AAAAAAAAAAAAAAEAAID9////AQAAAAcAAAAAAAAAAgAAAAAAAAAFAAAAAQAAgP7///8CAAAACgAAAAAAAAACAAAA"
    "AAAAAAEAAAABAACA/P///wIAAAAMAAAAAAAAAAIAAAAAAAAABAAAAAEAAID7////AgAAAA0AAAAAAAAABAAAAAAA"
    "AAAFAAAAAQAAgP3///8DAAAADwAAAAAAAAACAAAAAAAAAAIAAAABAACA/P///wMAAAAQAAAAAAAAAAIAAAAAAAAA"
    "AwAAAAEAAICCAAAAAAAAAM3MTL4FAAAAAAAAAAEAAAD+////AQAAAAYAAAAAAAAAAQAAAAgAAAACAAAAAQAAgAEA"
    "AACCAAAA/v///wEAAAAAAAAAcT2KPoMAAAD/////AQAAAAMAAABxPYo+AAAAAAAAAAAGAAAAAAAAAA=="
)
SHA256 = {
    "QCRMPL7P75": "31c86dbd21aea88ba4247be264bcea90fdefb6ddcbac9aa323d9b4087fa52b60",
    "CABTUQ77JR": "0ff36c4c60616fcb28e2d5891fba87fb547aff2d36aa2af93273160423bc614e",
}
U, V, BAD = TrackStatus.UNMEASURED, TrackStatus.VALID, TrackStatus.INVALID


def test_fixtures_are_the_corpus_bytes() -> None:
    assert hashlib.sha256(QCRMPL7P75).hexdigest() == SHA256["QCRMPL7P75"]
    assert hashlib.sha256(CABTUQ77JR).hexdigest() == SHA256["CABTUQ77JR"]


def test_an_app_saved_baseplate_was_refused_before_s58_t16() -> None:
    """QCRMPL7P75: the app saved its baseplate at -0.2, which the checker read as a raised
    layer until s58-t16. Read as the ground, every route ends in the goal basin."""
    course = parse_course(QCRMPL7P75)
    verdicts = acc.audit(course)
    assert [v.status for v in verdicts] == [U, V, V, V]
    assert "is raised and not a level" in verdicts[0].reason
    assert not acc.is_generated(course)


def test_a_step_between_neighbours_stays_unmeasured_on_every_rung() -> None:
    """CABTUQ77JR: past the baseplate refusal the walk meets a CROSS 2 above its neighbour."""
    verdicts = acc.audit(parse_course(CABTUQ77JR))
    assert [v.status for v in verdicts] == [U, U, U, U]
    assert verdicts[-1].at is not None
    assert "side by side at heights 2 and 0" in verdicts[-1].reason


def test_every_fixture_rail_end_is_on_a_side_its_rule_opens() -> None:
    ends = acc.rail_ends("QCRMPL7P75", parse_course(QCRMPL7P75))
    assert len(ends) == 6 and all(e.open for e in ends)
    assert {e.kind for e in ends} == {TileKind.CANNON, TileKind.CURVE, TileKind.STARTER}
    ends = acc.rail_ends("CABTUQ77JR", parse_course(CABTUQ77JR))
    assert [(e.kind, e.piece_side, e.open) for e in ends] == [
        (TileKind.STARTER, 0, True), (TileKind.CROSS, 5, True)]


def test_a_rail_end_on_a_closed_side_reads_closed() -> None:
    """The rail-end test can fail: turning one rail end round a CURVE's six sides, exactly
    the two sides its rule closes (1 and 5) read closed."""
    course = parse_course(QCRMPL7P75)
    rail = course.rail_construction_data[0]
    seen = {}
    for side in range(6):
        moved = dataclasses.replace(rail, exit_2_identifier=dataclasses.replace(
            rail.exit_2_identifier, side_hex_rot=side))
        one = dataclasses.replace(course, rail_construction_data=(moved,))
        (curve,) = [e for e in acc.rail_ends("X", one) if e.kind is TileKind.CURVE]
        seen[curve.piece_side] = curve.open
    assert seen == {0: True, 1: False, 2: True, 3: True, 4: True, 5: False}


def dead_end_course(layer_height: float = 0.0):
    """A launch pad into a CURVE whose track leads off into an empty cell."""
    return build_course(
        plate_world_positions=(HexVector(y=0, x=0),),
        tiles=(TilePlacement(TileKind.STARTER, 0, HexVector(y=0, x=0), 0),
               TilePlacement(TileKind.CURVE, 0, HexVector(y=-1, x=0), 5)),
        title="dead end",
        layer_height=layer_height,
    )


def test_a_dead_end_reads_invalid_on_every_rung_and_is_described() -> None:
    course = dead_end_course()
    verdicts = acc.audit(course)
    assert [v.status for v in verdicts] == [BAD, BAD, BAD, BAD]
    assert verdicts[-1].reason == "dead end: nothing behind this doorway"
    text = acc.describe(acc.Audited("DEADEND", course, verdicts), 3)
    assert "0 goal(s), 1 STARTER" in text
    assert "CURVE r5 on BASE_LAYER_PIECE" in text
    assert acc.is_generated(course)


def test_pillar_tops_allowed_keeps_pillars_under_drop_pieces() -> None:
    from traxgen.domain import PillarConstructionData

    course = dead_end_course()
    layer = course.layer_construction_data[0]
    under = lambda pos: PillarConstructionData(layer.layer_id, pos, layer.layer_id, pos)  # noqa: E731
    with_pillars = dataclasses.replace(course, pillar_construction_data=(
        under(HexVector(y=-1, x=0)), under(HexVector(y=-3, x=3))))
    kept = acc.pillar_tops_allowed(with_pillars).pillar_construction_data
    assert kept == (under(HexVector(y=-3, x=3)),)  # the CURVE's is gone; an empty cell's stays
    drop = dataclasses.replace(with_pillars, layer_construction_data=(dataclasses.replace(
        layer, cell_construction_datas=tuple(
            dataclasses.replace(c, tree_node_data=dataclasses.replace(
                c.tree_node_data, construction_data=dataclasses.replace(
                    c.tree_node_data.construction_data, kind=TileKind.DROP)))
            for c in layer.cell_construction_datas)),))
    assert len(acc.pillar_tops_allowed(drop).pillar_construction_data) == 2


def test_before_fixes_makes_the_checker_s_two_old_refusals() -> None:
    """A baseplate off 0.0, and any tile on a pillar's top cell; nothing else."""
    from traxgen.domain import PillarConstructionData

    course = dead_end_course()
    assert acc.before_fixes(course) is None
    assert acc.before_fixes(parse_course(serialize_course(dead_end_course(-0.2)))) == (
        "layer 100 is raised and not a level")
    layer = course.layer_construction_data[0]
    under = lambda pos: PillarConstructionData(layer.layer_id, pos, layer.layer_id, pos)  # noqa: E731
    empty = dataclasses.replace(course, pillar_construction_data=(under(HexVector(y=-3, x=3)),))
    assert acc.before_fixes(empty) is None
    curve = dataclasses.replace(course, pillar_construction_data=(under(HexVector(y=-1, x=0)),))
    assert acc.before_fixes(curve).startswith("a CURVE on the level cell above a pillar")


def test_generated_report_lists_each_change_between_the_first_two_rungs() -> None:
    courses = [
        ("search", "dead end", dead_end_course()),
        ("labelled", "QCRMPL7P75", parse_course(QCRMPL7P75)),
        ("labelled", "CABTUQ77JR", parse_course(CABTUQ77JR)),
    ]
    assert acc.generated_report(courses).splitlines() == [
        "search: 1 courses, 'before s58-t16' refuses 0",
        "labelled: 2 courses, 'before s58-t16' refuses 2",
        "1 changed from 'before s58-t16' to 'as is'",
        "  labelled QCRMPL7P75: UNMEASURED -> VALID",
    ]
    # The shortcut is exact here: the full check on both rungs agrees.
    for _, _, course in courses:
        if acc.before_fixes(course) is None:
            assert acc.LADDER[0].check(course) == acc.LADDER[1].check(course)


def test_s59_t38_is_watched_on_every_course_and_lifted_exactly() -> None:
    """Where the rule fires, the verdict before s59-t38 and since; where it does not, None.
    A search course it changes is counted; any other is listed."""
    import scripts.plan_unknowns as pu

    step2, basin_closed, step0 = (c.make() for c in (
        pu.board("step-down").cases[0], pu.board("step-closed").cases[0],
        pu.board("step-down").cases[2]))
    assert acc.pad_step_verdicts(step0) is None
    assert acc.pad_step_verdicts(dead_end_course()) is None
    [old, new] = acc.pad_step_verdicts(step2)
    assert (old.status, new.status) == (U, BAD)
    assert old.reason == "pieces side by side at heights 2 and 0: unmeasured"
    assert [v.status for v in acc.pad_step_verdicts(basin_closed)] == [U, V]
    courses = [("search", "step2", step2), ("search", "step0", step0),
               ("labelled", "basin_closed", basin_closed)]
    lines = acc.generated_report(courses).splitlines()
    assert lines[-3:] == [
        "search: s59-t38's rule fires on 1, changes 1: UNMEASURED -> INVALID 1",
        "labelled: s59-t38's rule fires on 1, changes 1: UNMEASURED -> VALID 1",
        "  labelled basin_closed: UNMEASURED -> VALID (every route ends in a goal)",
    ]


def test_generated_courses_start_with_the_search() -> None:
    from itertools import islice

    first = list(islice(acc.generated_courses(1), 3))
    assert [source for source, _, _ in first] == ["search"] * 3
    assert all(acc.LADDER[1].check(course).status is V for _, _, course in first)


def header(version: int) -> bytes:
    return (123).to_bytes(16, "little") + struct.pack("<I", version) + bytes(8)


def test_read_corpus_counts_every_file_once(tmp_path: Path) -> None:
    """Parse failures and duplicates are counted apart, never dropped from the totals."""
    (tmp_path / "QCRMPL7P75.course").write_bytes(QCRMPL7P75)
    (tmp_path / "CABTUQ77JR.course").write_bytes(CABTUQ77JR)
    (tmp_path / "ZZDUPLICAT.course").write_bytes(QCRMPL7P75)
    (tmp_path / "V7SKYTRAX0.course").write_bytes(header(7))
    (tmp_path / "V2REFUSED0.course").write_bytes(header(2))
    (tmp_path / "TRAXGEN001.course").write_bytes(serialize_course(dead_end_course()))
    (tmp_path / "BROKEN0001.course").write_bytes(serialize_course(dead_end_course(-0.2)))
    corpus = acc.read_corpus(tmp_path)
    assert corpus.files == 7
    assert [a.code for a in corpus.courses] == [
        "BROKEN0001", "CABTUQ77JR", "QCRMPL7P75", "TRAXGEN001"]
    assert corpus.duplicates == (("ZZDUPLICAT", "QCRMPL7P75"),)
    assert corpus.disagreeing == ()
    assert corpus.skytrax == ("V7SKYTRAX0",)
    assert corpus.refused == (("V2REFUSED0", 2),)
    assert corpus.generated == ("TRAXGEN001",)
    text = acc.report(corpus)
    assert "INVALID from 'as is' on (1):" in text  # the app-shaped dead end
    assert "BROKEN0001 'dead end'" in text
    assert ("'before s58-t16' to 'as is', 2 changed: BROKEN0001 UNMEASURED -> INVALID, "
            "QCRMPL7P75 UNMEASURED -> VALID") in text
    assert "TRAXGEN001" in text.splitlines()[1]


@pytest.mark.skipif(not acc.CORPUS.is_dir(), reason="corpus not on this machine")
def test_the_corpus_holds_one_invalid_what_if_and_no_rail_on_a_closed_side() -> None:
    """2026-12-07: 808 files; 0 INVALID on any rung; 0 of 24,470 rail ends on a closed side.

    s58-t16's two fixes change one verdict: QCRMPL7P75, UNMEASURED to VALID.

    2026-12-08 (s58-t42): one INVALID, on the last what-if rung. Once a rail may join a
    THREEWAY, WG2VGPXIXM's walk runs, and a CURVE on a small level read as large sends the
    marble into a SWITCH_LEFT's side 5, which takes none (D103). No THREEWAY is on that route.
    It was on 'pillar tops' until s59-t4-pillar let the checker walk those itself."""
    corpus = acc.read_corpus()
    parsed = len(corpus.courses) + len(corpus.duplicates)
    assert parsed + len(corpus.skytrax) + len(corpus.refused) == corpus.files
    app = [a for a in corpus.courses if a.code not in corpus.generated]
    moved = {a.code for a in app if a.verdicts[0].status is not a.verdicts[1].status}
    assert moved == {"QCRMPL7P75"}
    invalid = {(a.code, acc.LADDER[i].name) for a in app for i, v in enumerate(a.verdicts)
               if v.status is BAD}
    assert invalid == {("WG2VGPXIXM", "small levels")}
    ends = [e for a in app for e in acc.rail_ends(a.code, a.course)]
    assert len(ends) > 20_000
    assert not [e for e in ends if not e.open]
