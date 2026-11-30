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

# Phase 1's own sha256, for `generate --set vertical-starter` with no new
# flags -- pinned so `--search` and its siblings can be proven to change
# nothing about the bytes or the two-line stdout this command has always
# produced.
DOD_SHA256 = "1ede9be9e5a843b1f09576837be8e80c4c2f579d5eb1a331aed99cc49ff7db1c"


# The claim the command prints for the certified single-plate course. Spelled
# out rather than computed from `start_goal_status`, so the assertion is a
# statement about what the record says and not a restatement of the code under
# test: the FLW4TMLP5V geometry is covered by a MeasuredRun, so it is the one
# course this command can honestly call CONNECTED.
CERTIFIED_CLAIM_LINE = "claim: CONNECTED (this placement is in the rendered record)"


def goalless(inventory: Inventory) -> list[Course]:
    """A fake generator: the minimal course with its GOAL_RAIL cell dropped."""
    course = generate_minimal(inventory)
    layer = course.layer_construction_data[0]
    keep = tuple(
        cell for cell in layer.cell_construction_datas
        if cell.tree_node_data.construction_data.kind is not TileKind.GOAL_RAIL
    )
    assert len(keep) == 1
    bad_layer = dataclasses.replace(layer, cell_construction_datas=keep)
    return [dataclasses.replace(course, layer_construction_data=(bad_layer,))]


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
                generate=goalless, stderr=stderr)
    assert code == 1
    assert not out.exists()
    assert "MISSING_STARTER_OR_GOAL" in stderr.getvalue()
    assert stderr.getvalue().startswith(f"refusing to write {out}")


def test_no_validate_writes_the_course_anyway(tmp_path: Path) -> None:
    out = tmp_path / "bad.course"
    code = main(["generate", "--set", "vertical-starter", "--out", str(out), "--no-validate"],
                generate=goalless, stdout=io.StringIO())
    assert code == 0
    assert out.read_bytes() == serialize_course(goalless(PRO_VERTICAL_STARTER_SET)[0])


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


# --- s54: --search ----------------------------------------------------------


def test_default_generate_emits_exactly_the_dod_bytes_and_two_lines(tmp_path: Path) -> None:
    """Without --search nothing changes: same sha256, same two-line stdout, no checker: line."""
    out = tmp_path / "vs.course"
    stdout = io.StringIO()
    assert main(["generate", "--set", "vertical-starter", "--out", str(out)], stdout=stdout) == 0
    assert hashlib.sha256(out.read_bytes()).hexdigest() == DOD_SHA256
    lines = stdout.getvalue().splitlines()
    assert len(lines) == 2
    assert not any(line.startswith("checker:") for line in lines)


@pytest.mark.parametrize("board", ["single-plate"])
def test_search_without_standard_square_board_exits_2_and_writes_nothing(
    board: str, tmp_path: Path
) -> None:
    out = tmp_path / "s.course"
    with pytest.raises(SystemExit) as exc:
        main(["generate", "--set", "vertical-starter", "--board", board, "--search",
              "--out", str(out)])
    assert exc.value.code == 2
    assert not out.exists()


def test_search_combined_with_measured_only_exits_2_and_writes_nothing(tmp_path: Path) -> None:
    out = tmp_path / "s.course"
    with pytest.raises(SystemExit) as exc:
        main(["generate", "--set", "vertical-starter", "--board", "standard-square",
              "--search", "--measured-only", "--out", str(out)])
    assert exc.value.code == 2
    assert not out.exists()


@pytest.mark.parametrize("flag", [["--count", "2"], ["--max-pieces", "3"]])
def test_count_or_max_pieces_without_search_exits_2(flag: list[str], tmp_path: Path) -> None:
    out = tmp_path / "s.course"
    with pytest.raises(SystemExit) as exc:
        main(["generate", "--set", "vertical-starter", "--out", str(out), *flag])
    assert exc.value.code == 2
    assert not out.exists()


def test_search_count_zero_exits_2(tmp_path: Path) -> None:
    out = tmp_path / "s.course"
    with pytest.raises(SystemExit) as exc:
        main(["generate", "--set", "vertical-starter", "--board", "standard-square",
              "--search", "--count", "0", "--out", str(out)])
    assert exc.value.code == 2
    assert not out.exists()


def test_search_negative_max_pieces_exits_2(tmp_path: Path) -> None:
    out = tmp_path / "s.course"
    with pytest.raises(SystemExit) as exc:
        main(["generate", "--set", "vertical-starter", "--board", "standard-square",
              "--search", "--max-pieces", "-1", "--out", str(out)])
    assert exc.value.code == 2
    assert not out.exists()


def test_search_writes_one_valid_course_with_checker_line(tmp_path: Path) -> None:
    out = tmp_path / "s.course"
    stdout = io.StringIO()
    code = main(
        ["generate", "--set", "vertical-starter", "--board", "standard-square",
         "--search", "--max-pieces", "1", "--out", str(out)],
        stdout=stdout,
    )
    assert code == 0
    assert out.is_file()
    reparsed = parse_course(out.read_bytes())
    assert check_course(reparsed).status is TrackStatus.VALID
    validate_strict(reparsed, PRO_VERTICAL_STARTER_SET)  # raises on failure
    lines = stdout.getvalue().splitlines()
    assert any(line.startswith("claim:") for line in lines)
    assert "checker: VALID" in lines


def test_search_count_three_writes_three_distinct_files_and_no_bare_out(
    tmp_path: Path,
) -> None:
    out = tmp_path / "x.course"
    stdout = io.StringIO()
    code = main(
        ["generate", "--set", "vertical-starter", "--board", "standard-square",
         "--search", "--max-pieces", "1", "--count", "3", "--out", str(out)],
        stdout=stdout,
    )
    assert code == 0
    assert not out.exists()
    written = [tmp_path / f"x-{i}.course" for i in (1, 2, 3)]
    assert all(p.is_file() for p in written)
    payloads = [p.read_bytes() for p in written]
    assert len(set(payloads)) == 3
    assert stdout.getvalue().count("checker: VALID") == 3


def test_two_search_runs_are_byte_identical(tmp_path: Path) -> None:
    out1 = tmp_path / "a.course"
    out2 = tmp_path / "b.course"
    for out in (out1, out2):
        code = main(
            ["generate", "--set", "vertical-starter", "--board", "standard-square",
             "--search", "--max-pieces", "1", "--count", "3", "--out", str(out)],
            stdout=io.StringIO(),
        )
        assert code == 0
    for i in (1, 2, 3):
        assert (tmp_path / f"a-{i}.course").read_bytes() == (
            tmp_path / f"b-{i}.course"
        ).read_bytes()


def test_search_exhausted_exits_3_and_writes_nothing(tmp_path: Path) -> None:
    """`--max-pieces 0` with an unreachable `--count` can't be met -- `NoRouteError` -> exit 3."""
    out = tmp_path / "s.course"
    stderr = io.StringIO()
    code = main(
        ["generate", "--set", "vertical-starter", "--board", "standard-square",
         "--search", "--max-pieces", "0", "--count", "100000", "--out", str(out)],
        stderr=stderr,
    )
    assert code == 3
    assert not out.exists()
    assert stderr.getvalue().startswith(f"refusing to write {out}")
