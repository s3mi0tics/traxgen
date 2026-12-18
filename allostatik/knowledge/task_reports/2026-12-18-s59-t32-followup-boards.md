# s59-t32 — follow-up boards from the day night: which step-downs the app refuses, and the left BERNOULLI again

**Status:** open

## Open (written before the work)

- **Goal:** The day night (screenshots/night/20261218-120339) found: a launch pad 2 or 5 up beside a GOAL_BASIN at 0 makes the play button pale (the app refuses the layout), while a pad 4 up with a lower CURVE beside it whose facing side has no way in plays; and the left BERNOULLI rail falling 6 read a trail/burst disagreement. Build, upload and plan the boards that say how far the step-down refusal reaches across the search's step-down forms, plus a replay of the left BERNOULLI, as a night plan ready to run today.
- **Scope:** `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/night_plans/`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 90 minutes; uploads allowed (boards only, through the script's existing upload path); no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* from `plan_unknowns`' step-down forms in the search sample, pick the forms that cover most of the 65 sampled courses beyond 'pad 2 up beside a basin'; build one test board per form with a control at one height; upload; add a plan `scripts/night_plans/s59-followup.json` with those rounds and a 2-run replay of `53BGHGUWAD` plus its control `KSI4JZPSIC`; record the declared outcomes, now including 'a pale play button says the app refuses the layout'.
  2. *True after:* each new board's code is in the plan and in the doc, with what each outcome teaches; the plan dry-runs under `scripts.night --plan ... --dry-run`; the step-down judge maps a pale button to its own reading instead of 'unread'.
  3. *Miss cases:* boards that test the same form twice; a board whose control differs from the test in more than the one height; a form picked by guess rather than from the sample's counts; a judge that still prints 'unread' for a pale button.
  4. *Reads:* `scripts/plan_unknowns.py` (its forms printout and `--judge`), round 4/5/7 judge outputs in `screenshots/night/20261218-120339/`, `traxgen/track_graph.py`'s `_unmeasured_step` (a CATCH 7 lower by side 5 or 3 is already a measured step, s55-t26).
  5. *Check:* affected tests pass with `-n 1`; the dry run's schedule quoted; the forms table (form, count of the 65, board code) in the doc.
