# s59-t42 — boards for the step shapes the rule reaches but no board played

**Status:** open

## Open (written before the work)

- **Goal:** s59-t38's step rule (on its branch, for Colby's yes) moves 80 sampled search courses; 33 match a played board, 25 use a played piece at a height no board used, 22 a lower piece no board used (SWITCH, THREEWAY, CROSS). Build, upload and plan the boards that test those: at least an open THREEWAY, an open CROSS and a closed SWITCH below a pad 2 up, plus the heights the 25 need most, each with its control at one height, declared outcomes written first, as a night plan.
- **Scope:** `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/night_plans/`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 90 minutes; uploads of the boards allowed; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* from s59-t38's sampled moves (run its rule's what-if, `plan_unknowns`' step forms with side and height), list the untested (piece, side open/closed, height) shapes by count; build one board per top shape, at most 8 test boards, each with a control; upload; write `scripts/night_plans/s59-generalize.json`; dry-run it.
  2. *True after:* the plan covers the three named piece shapes and the heights that cover most of the 25; each round's declared outcomes name what the rule predicts (closed: plays, one trail to the route's goal; open: pale button) and what a contrary reading would mean; the dry run fits in about 30 minutes.
  3. *Miss cases:* a board that differs from its control in more than the one height; a shape picked without its count; declared outcomes written after a play.
  4. *Reads:* s59-t38's report and branch (`git -C` the main repo `show s59-t38:...` for its code), s59-t32's boards and judge, today's judge outputs.
  5. *Check:* affected tests pass with `-n 1`; the shapes table (shape, count of the 47, board codes) in the doc; the dry-run schedule quoted.
