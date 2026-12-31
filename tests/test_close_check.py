"""Tests for scripts/close_check.py, using throwaway git repos.

A throwaway repo is a fixture (pytest's `tmp_path`) that builds a real git repo
in a temp folder, so the script's git calls run for real with nothing mocked.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from scripts.close_check import FileDiff, main, run, sections_of

PLAN = "allostatik/plan.md"
LOG = "allostatik/log.md"

PLAN_V1 = "# Plan\n\n## Current state\n\nold 12 facts\n\n## Open questions\n\nq1\n"
LOG_V1 = "# Log\n\n- **2026-12-01 (s55 -- first):** did 3 things.\n"


def git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=root,
        check=True,
        capture_output=True,
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    (tmp_path / "allostatik").mkdir()
    (tmp_path / PLAN).write_text(PLAN_V1)
    (tmp_path / LOG).write_text(LOG_V1)
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "base")
    return tmp_path


def test_clean_tree_passes(repo, capsys):
    assert run("HEAD", repo) == 0
    assert "unchanged" in capsys.readouterr().out


def test_plan_only_change_fails(repo, capsys):
    (repo / PLAN).write_text(PLAN_V1.replace("old 12 facts", "new 40 facts"))
    assert run("HEAD", repo) == 1
    out = capsys.readouterr().out
    assert "section: Current state" in out
    assert "FAIL" in out
    assert "40" in out and "12" in out


def test_plan_plus_new_log_entry_passes(repo, capsys):
    (repo / PLAN).write_text(PLAN_V1.replace("old 12 facts", "new 40 facts"))
    (repo / LOG).write_text(LOG_V1 + "- **2026-12-07 (s58 -- second):** did 5 things.\n")
    assert run("HEAD", repo) == 0
    assert "new log entries: 1" in capsys.readouterr().out


def test_edit_of_old_log_entry_fails(repo):
    (repo / PLAN).write_text(PLAN_V1.replace("q1", "q2"))
    (repo / LOG).write_text(LOG_V1.replace("did 3 things", "did 4 things"))
    assert run("HEAD", repo) == 1


def test_log_only_change_passes(repo):
    (repo / LOG).write_text(LOG_V1.replace("did 3", "did 9"))
    assert run("HEAD", repo) == 0


def test_base_option_compares_against_another_commit(repo):
    (repo / PLAN).write_text(PLAN_V1.replace("q1", "q2"))
    (repo / LOG).write_text(LOG_V1 + "- **2026-12-07 (s58 -- x):** y.\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "second")
    assert run("HEAD", repo) == 0  # clean against HEAD
    assert run("HEAD~1", repo) == 0  # plan changed, log gained an entry


def test_bad_base_is_unrunnable(repo, capsys, monkeypatch):
    monkeypatch.chdir(repo)
    assert main(["--base", "nosuchrev"]) == 2
    assert "UNRUNNABLE" in capsys.readouterr().out


def test_section_names_ignore_fenced_headings():
    lines = ["## A", "x", "```", "## not a heading", "```", "y", "## B", "z"]
    assert sections_of(lines) == ["A", "A", "A", "A", "A", "A", "B", "B"]


def test_renamed_section_shows_both_names():
    d = FileDiff("## Old\nbody\n", "## New\nbody\n")
    assert "Old" in d.sections and "New" in d.sections


def test_numerals_dedupe_and_include_code_spans():
    d = FileDiff("", "## S\nhas `42` and 42 and 1,234 and 3.5\n")
    assert d.numerals() == ["42", "1,234", "3.5"]


# The entries shape (`workflow.md` Part 1, *The record's two shapes*): one file per
# entry, in folders, and no log.md. A new session entry is a new file in log/.
OLD_ENTRY = "allostatik/log/s57-outcomes.md"
DECISION = "allostatik/decisions/d001-language.md"


@pytest.fixture
def entries_repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    for folder in ("decisions", "observations", "changes", "log"):
        (tmp_path / "allostatik" / folder).mkdir(parents=True)
        (tmp_path / "allostatik" / folder / "README.md").write_text(f"# {folder}\n")
    (tmp_path / PLAN).write_text(PLAN_V1)
    (tmp_path / OLD_ENTRY).write_text("Where things stand: 3 things done.\n")
    (tmp_path / DECISION).write_text("| Language | Python 3.12 | Ships with the tools |\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "base")
    return tmp_path


def change_plan(repo: Path) -> None:
    (repo / PLAN).write_text(PLAN_V1.replace("old 12 facts", "new 40 facts"))


def test_entries_clean_tree_passes_and_names_no_old_file(entries_repo, capsys):
    assert run("HEAD", entries_repo) == 0
    out = capsys.readouterr().out
    assert "  allostatik/log/: unchanged" in out
    assert "  allostatik/decisions/: unchanged" in out
    assert "log.md" not in out and "decisions.md" not in out


def test_entries_plan_only_change_fails_naming_the_log_folder(entries_repo, capsys):
    change_plan(entries_repo)
    assert run("HEAD", entries_repo) == 1
    assert "FAIL: plan.md changed but allostatik/log/ gained no new session entry file" in (
        capsys.readouterr().out
    )


@pytest.mark.parametrize("name", ["s58-outcomes.md", "s57-tail.md", "s58-outcomes-2.md"])
def test_entries_plan_plus_new_entry_file_passes(entries_repo, capsys, name):
    change_plan(entries_repo)
    (entries_repo / "allostatik" / "log" / name).write_text("Where things stand: 5 done.\n")
    assert run("HEAD", entries_repo) == 0
    out = capsys.readouterr().out
    assert f"  allostatik/log/{name}: new, +1 -0 lines" in out
    assert "new log entries: 1" in out


def test_entries_edit_of_old_entry_fails(entries_repo, capsys):
    change_plan(entries_repo)
    (entries_repo / OLD_ENTRY).write_text("Where things stand: 4 things done.\n")
    assert run("HEAD", entries_repo) == 1
    assert f"  {OLD_ENTRY}: changed, +1 -1 lines" in capsys.readouterr().out


def test_entries_retired_block_is_not_a_session_entry(entries_repo):
    change_plan(entries_repo)
    (entries_repo / "allostatik" / "log" / "s58-retired.md").write_text("## Retired\n")
    assert run("HEAD", entries_repo) == 1


def test_entries_committed_entry_counts_against_an_older_base(entries_repo):
    change_plan(entries_repo)
    (entries_repo / "allostatik" / "log" / "s58-outcomes.md").write_text("5 done.\n")
    git(entries_repo, "add", "-A")
    git(entries_repo, "commit", "-qm", "close")
    assert run("HEAD", entries_repo) == 0
    assert run("HEAD~1", entries_repo) == 0


def test_entries_each_record_file_is_read_back_with_its_numerals(entries_repo, capsys):
    new_decision = "allostatik/decisions/s58-timeout.md"
    (entries_repo / new_decision).write_text("| Timeout | 45 s | measured 3 times |\n")
    (entries_repo / DECISION).unlink()
    assert run("HEAD", entries_repo) == 0
    out = capsys.readouterr().out
    assert f"  {new_decision}: new, +1 -0 lines\n" in out
    assert "    numerals (2): 45 3\n" in out
    assert f"  {DECISION}: deleted, +0 -1 lines" in out
    assert "  allostatik/observations/: unchanged" in out


@pytest.mark.parametrize(
    "rel",
    [
        "allostatik/knowledge/render.md",
        "allostatik/knowledge/tools.md",
        "allostatik/knowledge/other-surfaces.md",
        "allostatik/knowledge/accounts.md",
        "allostatik/knowledge/docs/plan-items-s61.md",
    ],
)
def test_entries_a_page_that_took_over_state_in_s61_is_read_back(entries_repo, capsys, rel):
    page = entries_repo / rel
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text("# Page\n\n## Tools\n\n- 3 tools\n")
    git(entries_repo, "add", "-A")
    git(entries_repo, "commit", "-qm", "the page")
    page.write_text("# Page\n\n## Tools\n\n- 4 tools\n")
    assert run("HEAD", entries_repo) == 0
    out = capsys.readouterr().out
    assert f"  {rel}: +1 -1 lines\n" in out
    assert "    numerals (2): 4 3\n" in out


def test_entries_a_page_of_rules_is_not_read_back(entries_repo, capsys):
    page = entries_repo / "allostatik/knowledge/task-routine.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text("# The task routine\n\n7 steps\n")
    assert run("HEAD", entries_repo) == 0
    assert "task-routine.md" not in capsys.readouterr().out


def test_entries_bad_base_is_unrunnable(entries_repo, capsys, monkeypatch):
    monkeypatch.chdir(entries_repo)
    assert main(["--base", "nosuchrev"]) == 2
    assert "UNRUNNABLE" in capsys.readouterr().out
