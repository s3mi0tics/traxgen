# s58-t45 — earlier frames that a vanishing marble cannot fool (branch only)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** s58-t30 showed offline that D134's earlier-frames upgrade calls `XM353ZDJNJ` verified from a run cut at frame 5, when the marble had left the funnel but not reached the goal: the "growth inside the goal" was the hidden marble vanishing. Build a fix on a branch for Colby (the grader is his gate) and score it.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* tighten the earlier-frames reading along s58-t30's proposal (e.g. require the trail to keep reaching into the goal over more than one frame, or to stop growing inside the goal before the stop square ends), and score it over the 142 s57-t21 runs, tonight's 20 handed-out runs, and s58-t30's cut test.
  2. *True after:* the cut `XM353ZDJNJ` no longer reads verified; tonight's three hidden-goal codes (`MZUAK96LU6`, `TV7WBR7QUI`, `XM353ZDJNJ`) still read verified on their full runs, or the report says which do not; no labelled miss is handed out.
  3. *Miss cases:* a fix that only works on the cut run; a labelled finish turned into a miss without saying so; the branch merged.
  4. *Reads:* s58-t23 and s58-t30 reports, `scripts/probe_hidden_miss.py --cut`, `scripts/eval_hidden_miss.py`, the labelled runs.
  5. *Check:* the tests pin the cut run and the three full runs, and the report has a before/after table over all scored runs.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
