# tests/test_task_check.py
"""Offline tests for `scripts.task_check`, the scope check behind the task routine (s38).

The check's five slots are in `allostatik/workflow.md`, Part 2, *Task routine*. Each
miss case there has a test here: a changed file outside the declared scope, tracked
or not; a session-close file, even declared, in either record shape; a task with no
usable `TASK-OPEN` line; and a declaration that did not come first -- never committed,
committed on another base, or committed together with the work (s38-t4, the reader's
finding). git is faked through the injected `run`, the same seam the harness uses for
adb, except in the last tests, which run real git in a throwaway repo (s59-t10).
"""

from __future__ import annotations

import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path

import pytest

from scripts.task_check import (
    TaskCheckError,
    close_only,
    covers,
    main,
    outside_scope,
    parse_task_open,
    unclosed,
)

LEDGER = (
    "OPENED s38 2026-09-21\n"
    "TASK-OPEN s38-t2 base=aaa1111 scope=scripts/emulator.py\n"
    "TASK-CLOSED s38-t2 FAILED\n"
    "TASK-OPEN s38-t2 base=abc1234 scope=scripts/emulator.py,tests/\n"
)
BASE_FULL = "abc1234" + "0" * 33
OPEN_SHA = "d4d9e4b" + "1" * 33
OPEN_FILES = (
    "allostatik/session-ledger.md",
    "allostatik/knowledge/task_reports/2026-09-21-s38-t2-x.md",
)

Run = Callable[..., "subprocess.CompletedProcess[str]"]


def fake_git(
    *,
    diff: Sequence[str] = (),
    untracked: Sequence[str] = (),
    open_commits: Sequence[str] = (OPEN_SHA,),
    parent: str = BASE_FULL,
    open_files: Sequence[str] = OPEN_FILES,
    returncode: int = 0,
) -> Run:
    """Answers each git subcommand the check uses, and records what it was asked."""
    calls: list[list[str]] = []
    answers = {
        "log": open_commits,
        "rev-parse": (parent,),
        "show": open_files,
        "diff": diff,
        "ls-files": untracked,
    }

    def run(cmd: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        calls.append(cmd)
        lines = answers[cmd[2]]
        stderr = "fatal: bad revision" if returncode else ""
        return subprocess.CompletedProcess(cmd, returncode, "\n".join(lines) + "\n", stderr)

    run.calls = calls  # type: ignore[attr-defined]
    return run


def check(tmp_path: Path, run: Run, task: str = "s38-t2", text: str = LEDGER) -> int:
    ledger = tmp_path / "ledger.md"
    ledger.write_text(text)
    return main([task], run=run, ledger=ledger)


def test_the_last_open_line_for_a_task_is_the_one_read() -> None:
    opened = parse_task_open(LEDGER, "s38-t2")
    assert (opened.base, opened.scope) == ("abc1234", ("scripts/emulator.py", "tests/"))
    assert opened.line == "TASK-OPEN s38-t2 base=abc1234 scope=scripts/emulator.py,tests/"


def test_a_task_with_no_open_line_is_refused() -> None:
    with pytest.raises(TaskCheckError, match="no TASK-OPEN line for s38-t9"):
        parse_task_open(LEDGER, "s38-t9")


def test_an_open_line_without_a_scope_is_refused() -> None:
    with pytest.raises(TaskCheckError, match="lacks base= or scope="):
        parse_task_open("TASK-OPEN s38-t3 base=abc1234\n", "s38-t3")


def test_a_folder_entry_covers_its_contents_and_a_file_entry_only_itself() -> None:
    assert covers("tests/", "tests/test_emulator.py")
    assert not covers("tests/", "tests_old/x.py")
    assert covers("scripts/emulator.py", "scripts/emulator.py")
    assert not covers("scripts/emulator.py", "scripts/emulator.py.bak")


def test_the_ledger_and_the_reports_never_need_declaring() -> None:
    assert outside_scope(OPEN_FILES, ()) == []


def test_work_inside_the_scope_passes_and_names_the_open_commit(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    run = fake_git(
        diff=["scripts/emulator.py", "allostatik/session-ledger.md"],
        untracked=["tests/test_new.py"],
    )
    assert check(tmp_path, run) == 0
    assert "in scope -- 3 files changed since open commit d4d9e4b" in capsys.readouterr().out
    assert all(cmd[:2] == ["git", "--no-optional-locks"] for cmd in run.calls)  # type: ignore[attr-defined]


def test_an_undeclared_record_file_fails_the_close_and_is_named(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The likeliest miss: a task edits `plan.md`, which only the session close writes."""
    assert check(tmp_path, fake_git(diff=["scripts/emulator.py", "allostatik/plan.md"])) == 1
    assert "OUT OF SCOPE -- 1 of 2 changed files are not this task's: allostatik/plan.md" in (
        capsys.readouterr().out
    )


def test_a_session_close_file_fails_even_when_declared(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """One writer for shared files: declaring `plan.md` does not make it a task's to change."""
    text = "TASK-OPEN s38-t4 base=abc1234 scope=allostatik/plan.md,scripts/x.py\n"
    run = fake_git(diff=["allostatik/plan.md", "scripts/x.py"])
    assert check(tmp_path, run, task="s38-t4", text=text) == 1
    assert "allostatik/plan.md (session close only)" in capsys.readouterr().out


def test_an_untracked_file_outside_the_scope_is_caught_too(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert check(tmp_path, fake_git(untracked=["traxgen/new_module.py"])) == 1
    assert "traxgen/new_module.py" in capsys.readouterr().out


def test_a_declaration_never_committed_cannot_pass(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Without an open commit nothing shows the declaration came before the work."""
    assert check(tmp_path, fake_git(open_commits=())) == 2
    assert "commit the open before the first edit" in capsys.readouterr().out


def test_an_open_commit_that_carried_work_is_out_of_order(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Edit first, then commit the TASK-OPEN line with the work: the reader's backdating case."""
    run = fake_git(open_files=(*OPEN_FILES, "scripts/emulator.py"))
    assert check(tmp_path, run) == 1
    out = capsys.readouterr().out
    assert "OUT OF ORDER" in out and "also changed scripts/emulator.py" in out


def test_an_open_commit_on_another_base_is_out_of_order(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert check(tmp_path, fake_git(parent="fff9999" + "0" * 33)) == 1
    assert "not base=abc1234" in capsys.readouterr().out


def test_the_oldest_commit_carrying_the_line_is_the_open_commit(tmp_path: Path) -> None:
    newer = "eee5555" + "2" * 33
    run = fake_git(open_commits=(newer, OPEN_SHA))
    assert check(tmp_path, run) == 0
    assert ["git", "--no-optional-locks", "rev-parse", f"{OPEN_SHA}^"] in run.calls  # type: ignore[attr-defined]


def test_no_open_line_cannot_pass(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert check(tmp_path, fake_git(), task="s38-t9") == 2
    assert "CANNOT CHECK" in capsys.readouterr().out


def test_a_git_failure_cannot_pass(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert check(tmp_path, fake_git(returncode=128)) == 2
    assert "fatal: bad revision" in capsys.readouterr().out


def test_a_task_left_open_is_named() -> None:
    text = LEDGER + "TASK-OPEN s38-t3 base=abc1234 scope=x.py\n"
    assert unclosed(text) == ["s38-t2", "s38-t3"]


def test_unclosed_is_quiet_when_every_task_closed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ledger = tmp_path / "ledger.md"
    ledger.write_text(LEDGER + "TASK-CLOSED s38-t2 DONE\n")
    assert main(["--unclosed"], ledger=ledger) == 0
    assert capsys.readouterr().out.strip() == "no task left open"


def test_unclosed_fails_on_a_task_left_open(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ledger = tmp_path / "ledger.md"
    ledger.write_text(LEDGER)
    assert main(["--unclosed"], ledger=ledger) == 1
    assert "left open: s38-t2" in capsys.readouterr().out


# The record in the entries shape (`workflow.md` Part 1, *The record's two shapes*): one
# file per entry, in folders. Only the session close writes them, the same as the old files.
ENTRY_FILES = (
    "allostatik/decisions/s59-tests-run-first.md",
    "allostatik/observations/s59-probe-first.md",
    "allostatik/changes/s59-001-promoted.md",
    "allostatik/log/s59-outcomes.md",
    "allostatik/record-conversion/log.list",
)


@pytest.mark.parametrize("path", ENTRY_FILES)
def test_a_record_entry_file_fails_even_when_its_folder_is_declared(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], path: str
) -> None:
    folder = path.rsplit("/", 1)[0] + "/"
    text = f"TASK-OPEN s59-t1 base=abc1234 scope={folder},scripts/x.py\n"
    run = fake_git(diff=["scripts/x.py"], untracked=[path])
    assert check(tmp_path, run, task="s59-t1", text=text) == 1
    assert f"1 of 2 changed files are not this task's: {path} (session close only)" in (
        capsys.readouterr().out
    )


def test_a_record_folder_does_not_cover_its_old_file_or_a_neighbour() -> None:
    assert close_only("allostatik/log/s59-outcomes.md")
    assert close_only("allostatik/log.md")
    assert not close_only("allostatik/logbook.md")
    assert not close_only("allostatik/knowledge/task_reports/2026-12-17-s59-t1-x.md")


@pytest.mark.parametrize(
    "path",
    [
        "allostatik/knowledge/render.md",
        "allostatik/knowledge/tools.md",
        "allostatik/knowledge/other-surfaces.md",
        "allostatik/knowledge/accounts.md",
        "allostatik/knowledge/docs/plan-items-s61.md",
    ],
)
def test_a_page_that_took_over_state_in_s61_is_close_only(path: str) -> None:
    assert close_only(path)


@pytest.mark.parametrize(
    "path",
    [
        "allostatik/knowledge/task-routine.md",
        "allostatik/knowledge/close-additions.md",
        "allostatik/knowledge/drift-surfaces.md",
        "allostatik/knowledge/panel.md",
        "allostatik/knowledge/docs/s61-load-cut/rows.md",
        "allostatik/knowledge/docs/plan-items-s61.md.bak",
    ],
)
def test_a_page_of_rules_moved_in_s61_is_still_a_task_s_to_write(path: str) -> None:
    assert not close_only(path)


def real_git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=root, check=True, capture_output=True, text=True,
    )
    return result.stdout.strip()


@pytest.fixture
def opened_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A real repo in the entries shape, with s60-t1 opened on it by an open commit."""
    (tmp_path / "allostatik" / "log").mkdir(parents=True)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "allostatik" / "session-ledger.md").write_text("OPENED s60 2026-12-18 09:00\n")
    (tmp_path / "allostatik" / "log" / "s59-outcomes.md").write_text("- s59 did 3 things.\n" * 5)
    (tmp_path / "scripts" / "x.py").write_text("X = 1\n")
    real_git(tmp_path, "init", "-q")
    real_git(tmp_path, "add", "-A")
    real_git(tmp_path, "commit", "-qm", "base")
    base = real_git(tmp_path, "rev-parse", "--short", "HEAD")
    with (tmp_path / "allostatik" / "session-ledger.md").open("a") as ledger:
        ledger.write(f"TASK-OPEN s60-t1 base={base} scope=scripts/\n")
    real_git(tmp_path, "commit", "-qam", "s60-t1 open")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_real_git_work_inside_the_scope_passes(
    opened_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (opened_repo / "scripts" / "x.py").write_text("X = 2\n")
    assert main(["s60-t1"]) == 0
    assert "in scope -- 1 files changed" in capsys.readouterr().out


def test_real_git_a_new_entry_file_fails(
    opened_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (opened_repo / "allostatik" / "log" / "s60-outcomes.md").write_text("- s60 did 1 thing.\n")
    assert main(["s60-t1"]) == 1
    assert "allostatik/log/s60-outcomes.md (session close only)" in capsys.readouterr().out


def test_real_git_moving_an_entry_into_the_scope_fails_on_its_old_path(
    opened_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """git's rename detection would list only the new path, so the deletion would pass."""
    real_git(opened_repo, "mv", "allostatik/log/s59-outcomes.md", "scripts/moved.md")
    assert main(["s60-t1"]) == 1
    assert "allostatik/log/s59-outcomes.md (session close only)" in capsys.readouterr().out
