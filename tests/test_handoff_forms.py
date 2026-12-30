"""Tests for `scripts/handoff_forms.py`, the handoff's exact forms (s61-t5).

Each test builds a small throwaway git repo, so the script's real git calls run.
"Pushed" there is made by pointing the repo's own `origin/main` name at a commit,
which is what a real push does on this Mac.
"""

from __future__ import annotations

import subprocess
from datetime import date
from pathlib import Path

import pytest

from scripts.handoff_forms import (
    LEDGER,
    UnreadableError,
    handoff_name,
    main,
    rename_line,
    session_number,
)

DAY = date(2026, 12, 30)
LEDGER_TEXT = (
    "OPENED s59 2026-12-16 12:57 c363da4\n"
    "CLOSED s59 2026-12-28 17:47\n"
    "OPENED s60 2026-12-28 19:12 b6109af\n"
    "TASK-OPEN s60-t1 base=b6109af scope=scripts/x.py\n"
    "TASK-CLOSED s60-t1 DONE\n"
    "STEP-BLOCKED close 6/8 push not available here\n"
)


def git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=root,
        check=True,
        capture_output=True,
    )


def commit(root: Path, name: str) -> None:
    (root / name).write_text(name)
    git(root, "add", "-A")
    git(root, "commit", "-qm", name)


def push(root: Path) -> None:
    git(root, "update-ref", "refs/remotes/origin/main", "HEAD")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    (tmp_path / "allostatik").mkdir()
    (tmp_path / LEDGER).write_text(LEDGER_TEXT)
    (tmp_path / ".gitignore").write_text("Claude outputs/\n")
    commit(tmp_path, "base")
    push(tmp_path)
    return tmp_path


def run(root: Path, *argv: str) -> int:
    return main(list(argv), root=root, today=DAY)


def test_pushed_repo_prints_every_form_word_for_word(repo, capsys):
    assert run(repo) == 0
    out = capsys.readouterr().out.splitlines()
    name = "Claude outputs/traxgen-handoff-2026-12-30-s60-to-s61.md"
    assert f"Handoff file:  {name}  (not written yet)" in out
    assert "Its title:     traxgen handoff — 2026-12-30 (s60 → s61)" in out
    assert out[-3:] == [
        "/clear",
        f"s61 kickoff. Run the session open. The handoff is {name}.",
        "This session is closed.",
    ]


def test_the_commit_it_names_is_the_one_git_gives(repo, capsys):
    run(repo)
    head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=repo, capture_output=True, text=True
    ).stdout.strip()
    assert f"Its commit:    {head}" in capsys.readouterr().out.splitlines()


def test_an_unpushed_commit_prints_no_form(repo, capsys):
    commit(repo, "later")
    assert run(repo) == 1
    out = capsys.readouterr().out
    assert out.startswith("NOT PUSHED")
    assert "1 commit ahead" in out
    assert "kickoff" not in out and "Handoff file" not in out


def test_two_unpushed_commits_are_counted(repo, capsys):
    commit(repo, "later")
    commit(repo, "later-still")
    assert run(repo) == 1
    assert "2 commits ahead" in capsys.readouterr().out


def test_head_behind_the_remote_prints_no_form(repo, capsys):
    commit(repo, "later")
    push(repo)
    git(repo, "reset", "-q", "--hard", "HEAD~1")
    assert run(repo) == 1
    out = capsys.readouterr().out
    assert "behind" in out and "kickoff" not in out


def test_an_uncommitted_change_prints_no_form(repo, capsys):
    (repo / "stray.txt").write_text("not committed")
    assert run(repo) == 1
    out = capsys.readouterr().out
    assert out.startswith("NOT COMMITTED")
    assert "kickoff" not in out


def test_a_written_handoff_is_seen_and_does_not_count_as_a_change(repo, capsys):
    outputs = repo / "Claude outputs"
    outputs.mkdir()
    (outputs / handoff_name(60, DAY)).write_text("handoff")
    assert run(repo) == 0
    assert "(exists)" in capsys.readouterr().out


def test_the_session_is_the_last_opened_line():
    assert session_number(LEDGER_TEXT) == 60
    assert session_number(LEDGER_TEXT + "OPENED s61 2026-12-28 21:06 9b76433\n") == 61


def test_a_ledger_with_no_opened_line_cannot_be_checked(repo, capsys):
    (repo / LEDGER).write_text("TASK-OPEN s60-t1 base=b6109af scope=x\n")
    git(repo, "commit", "-qam", "ledger")
    push(repo)
    assert run(repo) == 2
    assert capsys.readouterr().out.startswith("CANNOT CHECK")
    with pytest.raises(UnreadableError):
        session_number("CLOSED s59 2026-12-28 17:47\n")


def test_a_repo_with_no_origin_main_cannot_be_checked(repo, capsys):
    git(repo, "update-ref", "-d", "refs/remotes/origin/main")
    assert run(repo) == 2
    assert capsys.readouterr().out.startswith("CANNOT CHECK")


@pytest.mark.parametrize("pushed", [True, False])
def test_the_rename_line_prints_pushed_or_not(repo, capsys, pushed):
    if not pushed:
        commit(repo, "later")
    run(repo, "--name", "load cut on the project's own text")
    out = capsys.readouterr().out.splitlines()
    assert "Session name:  /rename s60 Traxgen load cut on the project's own text" in out


def test_no_name_no_rename_line(repo, capsys):
    run(repo)
    assert "/rename" not in capsys.readouterr().out


def test_a_name_given_whole_is_not_doubled():
    assert rename_line(61, "s61 Traxgen load cut") == "/rename s61 Traxgen load cut"
    assert rename_line(61, "load cut") == "/rename s61 Traxgen load cut"
