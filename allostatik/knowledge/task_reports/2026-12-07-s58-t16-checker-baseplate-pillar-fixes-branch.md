# s58-t16 — the checker reads app-saved baseplates and pillar tops (branch only)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Build s58-t10's two proposed checker fixes on a branch, with the corpus audit's numbers before and after, for Colby to approve; under D134 the track rules decide labels, so this is grader work and is not merged tonight.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* (1) `_unmodelled`'s raised-layer check skips baseplate layers (the app saves them at layer_height -0.2, which `heights.py` already reads as 0); (2) the pillar-top refusal narrows to the drop pieces (saved courses put CURVEs on pillar tops in 23% of level tiles; DROP 0 of 153, funnel 0 of 63).
  2. *True after:* the audit's VALID / INVALID / UNMEASURED counts are printed for main and for the branch; every search route and every labelled run keeps its verdict; any course whose verdict changes is listed.
  3. *Miss cases:* a fix that changes a verdict deliver relies on without saying so; a count with no command behind it; the branch merged.
  4. *Reads:* `scripts/audit_checker_corpus.py` on both trees, `tests/test_track_graph.py`, the search's VALID routes.
  5. *Check:* the tests pin both fixes, the audit prints both columns, and the report lists every changed verdict among search routes and labelled runs (expected none).
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
