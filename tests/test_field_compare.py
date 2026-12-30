"""Tests for `scripts/field_compare.py`, the drift-check's field comparison (s61-t4).

The script normally reads the Mac's clipboard. These tests hand `main` a stand-in
reader instead (`clipboard=lambda: "..."`), so they never touch the real one.
"""

from __future__ import annotations

import io
from pathlib import Path

import pytest

from scripts import field_compare
from scripts.field_compare import SAVED_COPIES, UnreadableError, differences, main, read_clipboard

SAVED = "The plan lives in the repo.\n\nRead the plan before the first reply.\n"


@pytest.fixture
def saved(tmp_path: Path) -> str:
    path = tmp_path / "saved-copy.md"
    path.write_text(SAVED, encoding="utf-8")
    return str(path)


def check(saved: str, copied: str, *flags: str) -> int:
    return main([saved, *flags], clipboard=lambda: copied)


def test_same_text_matches(saved, capsys):
    assert check(saved, SAVED) == 0
    assert capsys.readouterr().out.startswith("MATCH")


def test_blank_lines_wrapping_and_spacing_do_not_count(saved):
    pasted = "The plan lives\nin the repo.\nRead   the plan"
    pasted += " before\tthe first\N{NO-BREAK SPACE}reply."
    assert check(saved, pasted) == 0


@pytest.mark.parametrize(
    ("copied", "shown"),
    [
        (SAVED.replace("repo", "folder"), "[folder.]"),  # a word changed
        (SAVED.replace("first reply", "very first reply"), "[very]"),  # a word added
        (SAVED.replace("Read the plan", "Read plan"), "the repo. Read [] plan before"),
        (SAVED.replace("plan", "Plan"), "[Plan]"),  # capitals count
    ],
)
def test_a_changed_added_or_removed_word_differs_and_is_shown(saved, capsys, copied, shown):
    assert check(saved, copied) == 1
    out = capsys.readouterr().out
    assert out.startswith("DIFFERS")
    assert shown in out


def test_a_removed_word_that_stands_elsewhere_still_differs():
    # "the" stays in the text three more times, so a check that only asks which
    # words are present, not where, would pass this.
    assert differences(SAVED, SAVED.replace("Read the plan", "Read plan"))


def test_each_place_shows_both_sides_with_the_words_around_it(saved, capsys):
    check(saved, SAVED.replace("repo", "folder"))
    out = capsys.readouterr().out
    assert "saved:  The plan lives in the [repo.] Read the plan before the first ..." in out
    assert "copied: The plan lives in the [folder.] Read the plan before the first ..." in out


@pytest.mark.parametrize("copied", ["", "  \n\t\n"])
def test_an_empty_clipboard_cannot_be_checked(saved, capsys, copied):
    assert check(saved, copied) == 2
    assert capsys.readouterr().out.startswith("CANNOT CHECK")


def test_a_missing_saved_copy_cannot_be_checked(tmp_path, capsys):
    assert check(str(tmp_path / "no-such-file.md"), SAVED) == 2
    assert capsys.readouterr().out.startswith("CANNOT CHECK")


def test_no_pbpaste_cannot_be_checked(monkeypatch):
    def missing(*args, **kwargs):
        raise FileNotFoundError("pbpaste")

    monkeypatch.setattr(field_compare.subprocess, "run", missing)
    with pytest.raises(UnreadableError):
        read_clipboard()


def test_from_reads_a_file_and_leaves_the_clipboard_alone(saved, tmp_path):
    copy = tmp_path / "field.txt"
    copy.write_text(SAVED, encoding="utf-8")

    def refuse() -> str:
        raise AssertionError("the clipboard was read")

    assert main([saved, "--from", str(copy)], clipboard=refuse) == 0


def test_from_dash_reads_standard_input(saved, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO(SAVED.replace("repo", "folder")))
    assert main([saved, "--from", "-"]) == 1


def test_quiet_prints_the_verdict_line_only(saved, capsys):
    assert check(saved, SAVED.replace("repo", "folder"), "--quiet") == 1
    assert len(capsys.readouterr().out.splitlines()) == 1


def test_unrelated_text_is_named_as_a_likely_wrong_copy(saved, capsys):
    assert check(saved, "git status\nOn branch main, nothing to commit") == 1
    assert "right field" in capsys.readouterr().out


def test_a_small_difference_is_not_called_a_wrong_copy(saved, capsys):
    check(saved, SAVED.replace("repo", "folder"))
    assert "right field" not in capsys.readouterr().out


@pytest.mark.parametrize("name", sorted(SAVED_COPIES))
def test_each_named_copy_matches_itself_once_pasting_strips_blank_lines(name, capsys):
    path = field_compare.ROOT / SAVED_COPIES[name]
    pasted = "\n".join(line for line in path.read_text(encoding="utf-8").splitlines() if line)
    assert check(name, pasted) == 0
    assert SAVED_COPIES[name] in capsys.readouterr().out
