# tests/test_label_corrections.py
"""Colby's call 15 (s59-t54): five s58 hand-outs stored as verified are reported in the
goal-hidden bucket, and nothing else changes."""

from __future__ import annotations

from dataclasses import replace

import pytest

from scripts.label_corrections import CORRECTIONS, reported_label, reported_marks

FIVE = ("MZUAK96LU6", "VJ4CM76ARU", "GMLEHTJNTT", "TV7WBR7QUI", "XM353ZDJNJ")
SWITCH = frozenset({"switch_one_marble"})  # a mark a row can carry on its own


def test_the_five_codes_of_call_15_are_the_corrections() -> None:
    assert set(CORRECTIONS) == set(FIVE)


@pytest.mark.parametrize("code", FIVE)
def test_a_corrected_code_stored_verified_reports_unverified_valid_goal_hidden(code: str) -> None:
    label, fix = reported_label(code, "verified")
    assert label == "unverified valid"
    assert fix is not None and fix.goal_hidden
    assert fix.decided_by == "Colby's call 15, 2026-12-19"


@pytest.mark.parametrize("stored", ["unverified valid", "rejected", "not played", ""])
def test_a_stored_label_the_correction_does_not_expect_is_left_as_stored(stored: str) -> None:
    assert reported_label("MZUAK96LU6", stored) == (stored, None)


@pytest.mark.parametrize("code", [
    "AAAAAAAAAA",  # unknown
    "mzuak96lu6",  # case
    "MZUAK96LU",  # prefix
    "MZUAK96LU6X",  # longer
    " MZUAK96LU6",  # whitespace
])
def test_only_an_exact_code_is_corrected(code: str) -> None:
    assert reported_label(code, "verified") == ("verified", None)


# --- the goal-hidden mark's one home (s59-t75) -----------------------------------------
# `night_report` and `night_coverage` each added the mark themselves before; both now
# call `reported_marks`, and each has its own test that fails if the mark is dropped.


@pytest.mark.parametrize("code", FIVE)
def test_a_corrected_code_gains_the_goal_hidden_mark_and_keeps_its_own(code: str) -> None:
    _, fix = reported_label(code, "verified")
    assert reported_marks(frozenset(), fix) == {"goal_hidden"}
    assert reported_marks(SWITCH, fix) == {"goal_hidden", "switch_one_marble"}


def test_a_code_with_no_correction_keeps_its_marks_as_stored() -> None:
    assert reported_marks(frozenset(), None) == frozenset()
    assert reported_marks(SWITCH, None) == SWITCH


def test_a_correction_outside_the_bucket_adds_no_mark() -> None:
    outside = replace(CORRECTIONS["MZUAK96LU6"], goal_hidden=False)
    assert reported_marks(SWITCH, outside) == SWITCH
