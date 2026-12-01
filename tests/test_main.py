# tests/test_main.py
"""Tests for `traxgen/__main__.py` -- the command Phase 1's definition of done names.

Two kinds of test here, and the distinction is worth knowing.

The in-process tests call ``main([...])`` directly and hand it a **fake generator**
through the ``generate=`` keyword. A fake is a stand-in that returns a value we chose
-- here, a course with its goal removed -- so the failure path runs deterministically
without finding a way to make the real generator fail. The seam is ordinary dependency
injection: ``main`` never imports its collaborator by name inside the body, it takes
it as a parameter with a real default. Playwright's equivalent is ``page.route()``:
you intercept a dependency at its boundary and answer it yourself.

The last test is different in kind. It spawns ``python -m traxgen`` as a **process**,
because that is the claim under test: the module resolves and runs from the command
line. Every in-process test would pass with `__main__.py` misnamed; only the process
test would fail. It carries the ``integration`` marker for that reason -- it crosses
the interpreter boundary, not because it is slow.
"""

from __future__ import annotations

import dataclasses
import hashlib
import io
import subprocess
import sys
from pathlib import Path

import pytest

from tests.test_generator import record_without_the_s36_row
from traxgen import graph
from traxgen.__main__ import BOARDS, SETS, main
from traxgen.domain import Course
from traxgen.generator import generate_minimal, generate_multi_plate
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.types import TileKind
from traxgen.validator import validate_strict

REPO_ROOT = Path(__file__).resolve().parent.parent


# The claim the command prints for the certified single-plate course. Spelled
# out rather than computed from `start_goal_status`, so the assertion is a
# statement about what the record says and not a restatement of the code under
# test: the FLW4TMLP5V geometry is covered by a MeasuredRun, so it is the one
# course this command can honestly call CONNECTED.
CERTIFIED_CLAIM_LINE = "claim: CONNECTED (this placement is in the rendered record)"

# The bytes Phase 1 closed on: `generate --set vertical-starter` with no other flag.
# Pinned as a hash, so no new flag can move them without this test saying so.
PHASE_1_SHA256 = "1ede9be9e5a843b1f09576837be8e80c4c2f579d5eb1a331aed99cc49ff7db1c"


def goalless(inventory: Inventory) -> Course:
    """A fake generator: the minimal course with its GOAL_RAIL cell dropped."""
    course = generate_minimal(inventory)
    layer = course.layer_construction_data[0]
    keep = tuple(
        cell for cell in layer.cell_construction_datas
        if cell.tree_node_data.construction_data.kind is not TileKind.GOAL_RAIL
    )
    assert len(keep) == 1
    bad_layer = dataclasses.replace(layer, cell_construction_datas=keep)
    return dataclasses.replace(course, layer_construction_data=(bad_layer,))


def goalless_list(inventory: Inventory) -> list[Course]:
    """`goalless` in the shape `main` takes: a generator returns a list of courses."""
    return [goalless(inventory)]


def test_generate_writes_exactly_the_library_bytes(tmp_path: Path) -> None:
    out = tmp_path / "vs.course"
    stdout = io.StringIO()
    assert main(["generate", "--set", "vertical-starter", "--out", str(out)], stdout=stdout) == 0
    assert out.read_bytes() == serialize_course(generate_minimal(PRO_VERTICAL_STARTER_SET))
    assert stdout.getvalue() == (
        f"wrote {out.stat().st_size} bytes to {out}\n"
        f"{CERTIFIED_CLAIM_LINE}\n"
    )


def test_default_output_is_the_set_name_in_cwd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    assert main(["generate", "--set", "vertical-starter"], stdout=io.StringIO()) == 0
    assert (tmp_path / "vertical-starter.course").is_file()


def test_invalid_course_is_refused_and_nothing_is_written(tmp_path: Path) -> None:
    out = tmp_path / "bad.course"
    stderr = io.StringIO()
    code = main(["generate", "--set", "vertical-starter", "--out", str(out)],
                generate=goalless_list, stderr=stderr)
    assert code == 1
    assert not out.exists()
    assert "MISSING_STARTER_OR_GOAL" in stderr.getvalue()
    assert stderr.getvalue().startswith(f"refusing to write {out}")


def test_no_validate_writes_the_course_anyway(tmp_path: Path) -> None:
    out = tmp_path / "bad.course"
    code = main(["generate", "--set", "vertical-starter", "--out", str(out), "--no-validate"],
                generate=goalless_list, stdout=io.StringIO())
    assert code == 0
    assert out.read_bytes() == serialize_course(goalless(PRO_VERTICAL_STARTER_SET))


@pytest.mark.parametrize("argv", [[], ["generate"], ["generate", "--set", "core"]])
def test_bad_usage_exits_2(argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2
    assert "usage: traxgen" in capsys.readouterr().err


def test_only_certified_sets_are_offered() -> None:
    assert set(SETS) == {"vertical-starter"}


def test_boards_offered_are_the_two_the_library_builds() -> None:
    """A board appears here once the library can build on it; the app gates the rest."""
    assert set(BOARDS) == {"single-plate", "standard-square"}


def test_multi_plate_board_writes_the_certified_course_labelled_connected(
    tmp_path: Path,
) -> None:
    """The s35 ruling, end to end, one render later: the label moved and the bytes did not.

    s35 wrote this course labelled UNMEASURED -- a course the command did not
    claim the app accepts. s36 rendered it, the record gained a row, and the
    same command now says CONNECTED about the same 253 bytes.
    """
    out = tmp_path / "square.course"
    stdout = io.StringIO()
    code = main(
        ["generate", "--set", "vertical-starter", "--board", "standard-square",
         "--out", str(out)],
        stdout=stdout,
    )
    assert code == 0
    assert out.read_bytes() == serialize_course(
        generate_multi_plate(PRO_VERTICAL_STARTER_SET)
    )
    assert "claim: CONNECTED" in stdout.getvalue()
    assert "UNMEASURED" not in stdout.getvalue()


def test_multi_plate_board_is_labelled_unmeasured_without_its_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The label is the record's, not the command's: remove the render and it says UNMEASURED."""
    monkeypatch.setattr(graph, "MEASURED_RUNS", record_without_the_s36_row())
    stdout = io.StringIO()
    code = main(
        ["generate", "--set", "vertical-starter", "--board", "standard-square",
         "--out", str(tmp_path / "square.course")],
        stdout=stdout,
    )
    assert code == 0
    assert "claim: UNMEASURED" in stdout.getvalue()
    assert "CONNECTED" not in stdout.getvalue()


def test_measured_only_writes_the_certified_course(tmp_path: Path) -> None:
    """The conservative switch emits now -- and emits exactly the rendered course."""
    out = tmp_path / "measured.course"
    stdout = io.StringIO()
    code = main(
        ["generate", "--set", "vertical-starter", "--board", "standard-square",
         "--measured-only", "--out", str(out)],
        stdout=stdout,
    )
    assert code == 0
    assert out.read_bytes() == serialize_course(
        generate_multi_plate(PRO_VERTICAL_STARTER_SET)
    )
    assert "claim: CONNECTED" in stdout.getvalue()


def test_measured_only_refuses_and_writes_nothing_where_nothing_is_measured(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit 3, not 1: there is no course, so nothing was invalid. The path survives the row."""
    monkeypatch.setattr(graph, "MEASURED_RUNS", record_without_the_s36_row())
    out = tmp_path / "nope.course"
    stderr = io.StringIO()
    code = main(
        ["generate", "--set", "vertical-starter", "--board", "standard-square",
         "--measured-only", "--out", str(out)],
        stderr=stderr,
    )
    assert code == 3
    assert not out.exists()
    assert "CONNECTED in the rendered record" in stderr.getvalue()


@pytest.mark.integration
def test_python_dash_m_traxgen_runs_the_dod_command(tmp_path: Path) -> None:
    out = tmp_path / "dod.course"
    proc = subprocess.run(
        [sys.executable, "-m", "traxgen", "generate", "--set", "vertical-starter",
         "--out", str(out)],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == (
        f"wrote {out.stat().st_size} bytes to {out}\n"
        f"{CERTIFIED_CLAIM_LINE}\n"
    )
    assert out.read_bytes() == serialize_course(generate_minimal(PRO_VERTICAL_STARTER_SET))


# --- --search: courses grown by the route search (s54) -------------------------

SEARCH = ["generate", "--set", "vertical-starter", "--board", "standard-square", "--search"]
# The smallest search that writes several courses: for tests about writing, refusing
# and flags, not about which courses the default search hands out (s55-t23).
SMALL = [*SEARCH, "--max-pieces", "1"]


def test_without_search_the_bytes_and_output_are_phase_1s(tmp_path: Path) -> None:
    out = tmp_path / "vs.course"
    stdout = io.StringIO()
    assert main(["generate", "--set", "vertical-starter", "--out", str(out)], stdout=stdout) == 0
    assert hashlib.sha256(out.read_bytes()).hexdigest() == PHASE_1_SHA256
    lines = stdout.getvalue().splitlines()
    assert len(lines) == 2
    assert not any(line.startswith("checker:") for line in lines)


@pytest.mark.parametrize(
    "argv",
    [
        ["generate", "--set", "vertical-starter", "--search"],
        [*SEARCH, "--measured-only"],
        ["generate", "--set", "vertical-starter", "--count", "2"],
        ["generate", "--set", "vertical-starter", "--board", "standard-square",
         "--max-pieces", "3"],
        [*SEARCH, "--count", "0"],
        [*SEARCH, "--max-pieces", "-1"],
    ],
)
def test_search_usage_errors_exit_2_and_write_nothing(
    argv: list[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2
    assert "usage: traxgen" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


def test_search_writes_one_valid_course_to_the_set_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    stdout = io.StringIO()
    assert main(SMALL, stdout=stdout) == 0
    assert [p.name for p in tmp_path.iterdir()] == ["vertical-starter.course"]
    course = parse_course((tmp_path / "vertical-starter.course").read_bytes())
    assert check_course(course).status is TrackStatus.VALID
    validate_strict(course, PRO_VERTICAL_STARTER_SET)
    lines = stdout.getvalue().splitlines()
    assert any(line.startswith("claim: ") for line in lines)
    assert "checker: VALID" in lines


def test_search_count_writes_numbered_files_and_not_the_bare_name(tmp_path: Path) -> None:
    stdout = io.StringIO()
    out = tmp_path / "x.course"
    assert main([*SMALL, "--count", "3", "--out", str(out)], stdout=stdout) == 0
    names = sorted(p.name for p in tmp_path.iterdir())
    assert names == ["x-1.course", "x-2.course", "x-3.course"]
    payloads = {(tmp_path / n).read_bytes() for n in names}
    assert len(payloads) == 3
    assert stdout.getvalue().splitlines().count("checker: VALID") == 3


def test_search_is_deterministic(tmp_path: Path) -> None:
    a, b = tmp_path / "a.course", tmp_path / "b.course"
    assert main([*SMALL, "--out", str(a)], stdout=io.StringIO()) == 0
    assert main([*SMALL, "--out", str(b)], stdout=io.StringIO()) == 0
    assert a.read_bytes() == b.read_bytes()


def test_search_asking_for_more_routes_than_exist_exits_3(tmp_path: Path) -> None:
    """540 VALID routes have no middle piece, 270 per goal; asking for 1,000 writes nothing."""
    stderr = io.StringIO()
    code = main(
        [*SEARCH, "--max-pieces", "0", "--count", "1000", "--out", str(tmp_path / "x.course")],
        stderr=stderr,
    )
    assert code == 3
    assert list(tmp_path.iterdir()) == []
    assert "found 540 VALID route(s), wanted 1000" in stderr.getvalue()


# The default search's first course, taken from s54-t1's run. It pins what
# `--search` hands out with no other flags: `DEFAULT_MAX_PIECES` (three pieces)
# and `order_key`'s tie-breaks, which no other test reads (s54-t3, s54-t4).
DEFAULT_SEARCH_SHA256 = "48d867ff4505"


def test_the_default_search_hands_out_the_same_course(tmp_path: Path) -> None:
    out = tmp_path / "s.course"
    assert main([*SEARCH, "--out", str(out)], stdout=io.StringIO()) == 0
    assert hashlib.sha256(out.read_bytes()).hexdigest().startswith(DEFAULT_SEARCH_SHA256)


@pytest.mark.parametrize("blocked", ["x-2.course", "x.course"])
def test_an_unwritable_target_refuses_the_run_before_any_write(
    blocked: str, tmp_path: Path
) -> None:
    """A directory where a course would go: exit 2, no file written, no traceback."""
    (tmp_path / blocked).mkdir()
    stderr = io.StringIO()
    count = "3" if blocked == "x-2.course" else "1"
    argv = [*SMALL, "--count", count, "--out", str(tmp_path / "x.course")]
    assert main(argv, stdout=io.StringIO(), stderr=stderr) == 2
    assert [p.name for p in tmp_path.iterdir()] == [blocked]
    assert "is a directory" in stderr.getvalue()


@pytest.mark.parametrize("count", ["1", "2"])
def test_a_missing_parent_refuses_the_run(count: str, tmp_path: Path) -> None:
    stderr = io.StringIO()
    argv = [*SMALL, "--count", count, "--out", str(tmp_path / "nope" / "x.course")]
    assert main(argv, stdout=io.StringIO(), stderr=stderr) == 2
    assert list(tmp_path.iterdir()) == []
    assert "is not a directory" in stderr.getvalue()


# --- the build palette (s55-t6) -------------------------------------------------


def _kinds(path: Path) -> dict[str, int]:
    found: dict[str, int] = {}
    for t in graph.placed_tiles(parse_course(path.read_bytes())):
        found[t.kind.name] = found.get(t.kind.name, 0) + 1
    return found


def test_pieces_holds_every_course_to_the_palette(tmp_path: Path) -> None:
    out = tmp_path / "p.course"
    argv = [*SMALL, "--count", "5", "--pieces", "STARTER=1,GOAL_RAIL=1,CURVE=2", "--out", str(out)]
    assert main(argv, stdout=io.StringIO()) == 0
    files = sorted(tmp_path.iterdir())
    assert len(files) == 5
    for f in files:
        kinds = _kinds(f)
        assert set(kinds) <= {"STARTER", "GOAL_RAIL", "CURVE"}
        assert kinds.get("CURVE", 0) <= 2
        assert check_course(parse_course(f.read_bytes())).status is TrackStatus.VALID


def test_a_palette_with_no_middle_pieces_gives_launch_pad_beside_goal(tmp_path: Path) -> None:
    out = tmp_path / "p.course"
    assert main([*SEARCH, "--pieces", "STARTER=1,GOAL_RAIL=1", "--out", str(out)],
                stdout=io.StringIO()) == 0
    assert _kinds(out) == {"STARTER": 1, "GOAL_RAIL": 1}


def test_a_palette_may_hold_more_than_the_set(tmp_path: Path) -> None:
    """The palette is what to build with, not what is owned: 40 curves is a request."""
    out = tmp_path / "p.course"
    argv = [*SEARCH, "--max-pieces", "4", "--pieces", "STARTER=1,GOAL_RAIL=1,CURVE=40",
            "--out", str(out)]
    assert main(argv, stdout=io.StringIO()) == 0


def test_a_palette_with_no_launch_pad_finds_nothing_and_writes_nothing(tmp_path: Path) -> None:
    stderr = io.StringIO()
    code = main([*SEARCH, "--pieces", "CURVE=3,GOAL_RAIL=1", "--out", str(tmp_path / "p.course")],
                stderr=stderr)
    assert code == 3
    assert list(tmp_path.iterdir()) == []


def test_a_piece_the_search_cannot_place_is_named(tmp_path: Path) -> None:
    stderr = io.StringIO()
    argv = [*SMALL, "--pieces", "STARTER=1,GOAL_RAIL=1,SPIRAL=1", "--out", str(tmp_path / "p")]
    assert main(argv, stdout=io.StringIO(), stderr=stderr) == 0
    assert "not placed by the search yet: SPIRAL" in stderr.getvalue()


@pytest.mark.parametrize(
    "pieces", ["FOO=1", "CURVE", "CURVE=x", "CURVE=1,CURVE=2", "CURVE=-1"]
)
def test_a_malformed_palette_exits_2_and_writes_nothing(
    pieces: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as exc:
        main([*SEARCH, "--pieces", pieces], stderr=io.StringIO())
    assert exc.value.code == 2
    assert list(tmp_path.iterdir()) == []


def test_pieces_without_search_is_a_usage_error(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["generate", "--set", "vertical-starter", "--pieces", "CURVE=1",
              "--out", str(tmp_path / "x")])
    assert exc.value.code == 2


def test_search_with_rails_still_hands_out_the_flat_course_first(tmp_path: Path) -> None:
    out = tmp_path / "r.course"
    plain = tmp_path / "p.course"
    assert main([*SMALL, "--out", str(plain)], stdout=io.StringIO()) == 0
    assert main([*SMALL, "--rails", "--out", str(out)], stdout=io.StringIO()) == 0
    assert out.read_bytes() == plain.read_bytes()


def test_rails_without_search_is_a_usage_error(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["generate", "--set", "vertical-starter", "--rails", "--out", str(tmp_path / "x")])
    assert exc.value.code == 2


def test_max_rails_without_rails_is_a_usage_error(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        main([*SEARCH, "--max-rails", "2", "--out", str(tmp_path / "x")])
    assert exc.value.code == 2


def test_levels_without_search_is_a_usage_error(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["generate", "--set", "vertical-starter", "--levels", "--out", str(tmp_path / "x")])
    assert exc.value.code == 2
