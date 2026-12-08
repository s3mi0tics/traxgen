# s58-t42 — tonight's measured rules on a branch: THREEWAY rails, spiral gap 6

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Put s58-t29's two live results into the track rules on a branch for Colby to approve (the rules decide labels under D134): a STRAIGHT rail may enter or leave a THREEWAY, and a SPIRAL may sit 6 small stackers above its CATCH.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* THREEWAY joins the rail pieces (s58-t17's proposal), LEVEL_DROP_GAP accepts 6 for SPIRAL (or the gap rule widens to what was measured, no further), each with a test citing the live board.
  2. *True after:* the four gap-6 and THREEWAY-rail boards check VALID; every search route and labelled run that was VALID stays VALID; new VALID routes are counted.
  3. *Miss cases:* the gap widened for DROP or funnel too, which were not measured at 6; the branch merged.
  4. *Reads:* s58-t17 and s58-t29 reports, the boards' course files, `scripts/audit_checker_corpus.py --generated`.
  5. *Check:* the tests pin both rules against the measured boards, and the report lists how many search routes change verdict and in which direction.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
