# scripts/label_corrections.py
"""Stored hand-out labels that a later reading corrected (s59-t54, Colby's call 15).

The night records (deliver.json, night.json) are never rewritten. A report reads a
code's stored label through `reported_label`, which swaps in the correction's label
only for an exact code match whose stored label is the one the correction replaces.
"""

from __future__ import annotations

from dataclasses import dataclass

from scripts.night_coverage import UNVERIFIED, VERIFIED


@dataclass(frozen=True)
class Correction:
    """One stale label: what the record holds, what to report instead, and on whose word."""

    code: str
    stored: str  # the label the record holds; any other stored label is left as it is
    label: str  # the label to report
    goal_hidden: bool  # in Colby's goal-hidden bucket (`night_coverage.GOAL_HIDDEN`)
    why: str
    decided_by: str
    rejudged_by: str  # the task that re-read the saved frames with the later reader


_RAISED_GOAL = (
    "stored verified on 2026-12-07 from earlier frames; today's trail reader labels it "
    "unverified valid, goal hidden, because the goal is drawn under the raised part of "
    "the route (s59-t3), and the rules call it VALID")

CORRECTIONS: dict[str, Correction] = {
    code: Correction(code, VERIFIED, UNVERIFIED, goal_hidden=True, why=_RAISED_GOAL,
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
