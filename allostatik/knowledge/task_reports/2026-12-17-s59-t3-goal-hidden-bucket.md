# s59-t3 — the goal-hidden bucket: earlier frames stop verifying a vanishing marble, and a hidden-goal miss is "cannot tell"

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Carry out Colby's calls 3 and 5 (`knowledge/docs/s59-colby-calls.md`): merge `s58-t45`, make a seen miss whose goal sits under a level "cannot tell" (option 3 of `knowledge/docs/hidden-goal-miss-proposal.md`), and mark every course whose goal the camera cannot see as *goal hidden*, so the later verification by rules finds them in one step.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `tests/test_probe_hidden_miss.py`, `scripts/probe_hidden_miss.py`, `scripts/eval_hidden_miss.py`, `tests/test_eval_hidden_miss.py`, `scripts/deliver.py`, `tests/test_deliver.py`, `scripts/night_coverage.py`, `tests/test_night_coverage.py`, `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* merge `s58-t45` (its two pins in `tests/test_probe_hidden_miss.py` flip in the same merge); build option 3 in `trail.py`; add a *goal hidden* reason that `deliver`'s records carry beside the unverified-valid label, and that `night_coverage` and `night_report` show.
  2. *True after:* earlier frames never count growth inside a drop piece's column as arrival; `E6YBPSFZ9B`'s run reads cannot tell, not rejected; no labelled miss becomes verified or unverified valid; every hidden-goal hand-out carries the *goal hidden* mark.
  3. *Miss cases:* a labelled miss changes label; the mark is set only on one of the two paths (earlier frames, seen miss); the mark is printed but not stored in `deliver.json`; option 2 built instead of 3.
  4. *Reads:* `s58-t45`'s and `s58-t6`'s reports, `hidden-goal-miss-proposal.md`, the labelled runs `eval_hidden_miss` reads.
  5. *Check:* `scripts.eval_hidden_miss` (or its `--all` form) reports the same 15 labelled misses rejected and the label counts the report quotes; the pinned tests pass.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
