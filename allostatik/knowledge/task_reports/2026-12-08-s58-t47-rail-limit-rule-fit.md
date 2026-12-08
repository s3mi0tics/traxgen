# s58-t47 — a rail-limit rule that fits every rail measured

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Neither the height rule (11 of 15 on tonight's boards) nor s58-t21's length rule (13 of 15; its two misses confirmed real by s58-t43) fits every rail seen live. Find a rule that fits all of them, s55's included, and design the board that would test its edges.
- **Scope:** `scripts/probe_rail_limit.py`, `tests/test_probe_rail_limit.py`.
- **Budget:** 90 minutes; uploads allowed (at most 4), no renders.
- **Done check:**
  1. *Step:* add tonight's 15 outcomes (s58-t29, s58-t43) to the rail table, test candidate rules against every known rail (e.g. the length rule with a band per rail kind, a slope limit, a limit on the drop per cell for 3-cell rails), and build a board where the survivors disagree.
  2. *True after:* the table lists every known rail with each candidate's prediction; at least one candidate fits all, or the report says none does and what the misses share.
  3. *Miss cases:* a rule fitted with one free number per miss; tonight's two misses left out; a board on which the survivors agree.
  4. *Reads:* s58-t21, t29 and t43 reports, `screenshots/rail_limit/boards.json`.
  5. *Check:* the tests pin the table's verdicts for each candidate, and the new board's manifest lists each candidate's prediction per rail.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
