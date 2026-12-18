# s59-t38 — the step-down rule measured on 2026-12-18, built on a branch for Colby's yes

**Status:** open

## Open (written before the work)

- **Goal:** Build, on branch `s59-t38`, the rule the two day nights measured beside a launch pad raised over a lower piece: where the lower piece's side toward the pad takes no marble in, it is no connection, as at one height (basin, CURVE, GOAL_RAIL: `FAMAHTUWHZ`, `JEQ3HSZ7WB`, `MEQGF78C5P`, each with a control, all active and finished); where that side takes a marble in, the app refuses the layout, INVALID (basin 2 and 5 up: `UZZS7P4JUP`, `G8N55XYU7J`; CURVE 2 up: `UNFJB7TCKU`; pale play button). Keep the CATCH step (s55-t26) and leave every other raised piece UNMEASURED. Measure what it changes. It merges only on Colby's yes.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 120 minutes; no renders, no uploads; tests with `-n 1`.
- **Done check:**
  1. *Step:* change `track_graph._Walk._unmeasured_step` (and whatever reads it) for a raised launch pad: closed side -> no connection as at one height; open side -> INVALID with a reason naming the app's refusal; tests from the six boards' layouts (rebuild them through `scripts.plan_unknowns`' builders), each failing on main; run `plan_unknowns` (the sampled search: how many of the 65 step-down courses turn VALID, INVALID, still UNMEASURED), `audit_checker_corpus` (app-saved) and `audit_checker_corpus --generated` (all search courses and the 208 labelled runs).
  2. *True after:* the six boards read as the app played them; no labelled run changes verdict; the counts of search and app-saved courses that change are quoted, with every app-saved course that turns INVALID named (an app-saved course the app played and the rules now refuse would contradict the rule).
  3. *Miss cases:* a rule wider than measured (a raised piece other than a launch pad, a CATCH step changed); an open side read from the pad's side rather than the lower piece's; counts quoted from s59-t16 instead of re-run.
  4. *Reads:* round judge outputs in `screenshots/night/20261218-120339/round_04_judge.txt` and `screenshots/night/20261218-131709/round_01_judge.txt`, `round_02_judge.txt`; `scripts/plan_unknowns.py` builders; `traxgen/track_graph.py`.
  5. *Check:* affected tests pass with `-n 1`; the three audits' before/after counts quoted; the doc's step-down section updated with the measured rule and what it changes.
