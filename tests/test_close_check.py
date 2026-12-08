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
