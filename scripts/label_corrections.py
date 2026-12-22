# scripts/label_corrections.py
"""Stored hand-out labels that a later reading corrected (s59-t54, Colby's call 15).

The night records (deliver.json, night.json) are never rewritten. `night_report` and
`night_coverage` read a code's stored label through `reported_label` (coverage since
s59-t61), which swaps in the correction's label only for an exact code match whose
stored label is the one the correction replaces. Both then read the code's marks
through `reported_marks` (s59-t75), the one place a correction's bucket is added.

The labels are `trail.FinishLabel`'s values, as deliver.json stores them. This module
imports no report, so any report can read through it.
"""

from __future__ import annotations

from dataclasses import dataclass

from traxgen.trail import FinishLabel

# The goal-hidden bucket's key on a deliver.json row and a night.json handed-out entry.
# It is defined here, below every report, so `reported_marks` can add it;
# `night_coverage.GOAL_HIDDEN` is this same name, beside the words a report prints for it.
GOAL_HIDDEN = "goal_hidden"


@dataclass(frozen=True)
class Correction:
    """One stale label: what the record holds, what to report instead, and on whose word."""

    code: str
    stored: str  # the label the record holds; any other stored label is left as it is
    label: str  # the label to report
    goal_hidden: bool  # in Colby's goal-hidden bucket (`GOAL_HIDDEN`)
    why: str
    decided_by: str
    rejudged_by: str  # the task that re-read the saved frames with the later reader


_RAISED_GOAL = (
    "stored verified on 2026-12-07 from earlier frames; today's trail reader labels it "
    "unverified valid, goal hidden, because the goal is drawn under the raised part of "
    "the route (s59-t3), and the rules call it VALID")

CORRECTIONS: dict[str, Correction] = {
    code: Correction(code, FinishLabel.VERIFIED.value, FinishLabel.UNVERIFIED_VALID.value,
                     goal_hidden=True, why=_RAISED_GOAL,
                     decided_by="Colby's call 15, 2026-12-19",
                     rejudged_by="s59-t47 (re-run in s59-t54)")
    for code in ("MZUAK96LU6", "VJ4CM76ARU", "GMLEHTJNTT", "TV7WBR7QUI", "XM353ZDJNJ")
}


def reported_label(code: str, stored: str) -> tuple[str, Correction | None]:
    """The label to report for a code, and the correction that set it (None if none)."""
    fix = CORRECTIONS.get(code)
    if fix is None or fix.stored != stored:
        return stored, None
    return fix.label, fix


def reported_marks(marks: frozenset[str], fix: Correction | None) -> frozenset[str]:
    """The marks to report for a code: its stored ones, plus the goal-hidden bucket when
    `fix`, the correction `reported_label` returned for it, puts it there."""
    return marks | {GOAL_HIDDEN} if fix is not None and fix.goal_hidden else marks
