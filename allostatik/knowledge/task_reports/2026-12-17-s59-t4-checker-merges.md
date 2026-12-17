# s59-t4 — the checker reads app-saved baseplates; THREEWAY rails and a SPIRAL 6 above its CATCH

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Carry out Colby's calls 6 and 7 (`knowledge/docs/s59-colby-calls.md`): merge the baseplate half of `s58-t16` (a baseplate saved at -0.2 reads as ground) with the `STANDARD_SQUARE` import fix, holding the CURVE-on-a-pillar-top half until a render, then merge `s58-t42` and `s58-t42-followups`.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`, `tests/test_probe_spiral_height.py`, `tests/test_probe_threeway_rail.py`, `scripts/probe_spiral_height.py`, `scripts/probe_threeway_rail.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* merge `s58-t16`; keep the -0.2 baseplate reading; keep the old refusal of every piece on a pillar's top cell, behind a named constant or flag that the pillar half will flip, with the pillar half's code and tests kept on a branch `s59-t4-pillar`; fix the `STANDARD_SQUARE` import to `traxgen.boards`; merge `s58-t42` then `s58-t42-followups`, resolving the conflict in `tests/test_audit_checker_corpus.py`.
  2. *True after:* `QCRMPL7P75`'s refusal reason changes from the baseplate only if the pillar half is not needed for it (say which); a THREEWAY joins a STRAIGHT rail on any side its table opens; a SPIRAL 6 or 7 above its CATCH is VALID; no search route changes verdict on the sample the branches used.
  3. *Miss cases:* the pillar half merged anyway; the import still names `traxgen.plates`; a followups test left red; the audit's counts quoted from s58 instead of re-run.
  4. *Reads:* `s58-t16`'s and `s58-t42`'s reports, `scripts.audit_checker_corpus`'s output.
  5. *Check:* the affected tests pass, and the report quotes `audit_checker_corpus`'s counts re-run on this branch.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
