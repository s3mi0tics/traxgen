# s59-t44 — boards for the last step shapes no board played

**Status:** open

## Open (written before the work)

- **Goal:** s59-t42 left 8 step shapes (14 of the 80 sampled courses) with no board. Build, upload and plan one board per shape with its control, so the step rule on branch `s59-t43` rests on a play for every sampled shape. Declared outcomes from the rule, written before any play.
- **Scope:** `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/night_plans/`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 75 minutes; board uploads allowed; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* take the 8 shapes from s59-t42's table ('8 shapes with no board'); build one test board and control each; upload; write `scripts/night_plans/s59-remaining-steps.json`; dry-run it.
  2. *True after:* 8 boards (or fewer, each skipped shape named with why: e.g. not buildable from Colby's set), each with its control and declared outcome; the dry run fits in about 25 minutes.
  3. *Miss cases:* a board differing from its control in more than one term; declared outcomes written after a play; a shape skipped without a reason.
  4. *Reads:* s59-t42's report and `plan_unknowns`' step forms printout; s59-t38's rule (branch `s59-t38` or `s59-t43`) for the predictions.
  5. *Check:* affected tests pass with `-n 1`; the shapes table (shape, count, codes) in the doc; the dry-run schedule quoted.
