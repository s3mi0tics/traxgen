# s58-t21 — what the app's rail limit measures (#39)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Find a rule for which STRAIGHT rails the app draws that fits both facts: rails one or two past the validator's limit are not drawn (s55-t11, t19), and `EC5F4HNDRB`'s rails 5 and 14, 16 to 29 past, are (s58-t15); then build a board that tests it.
- **Scope:** `scripts/probe_rail_limit.py`, `tests/test_probe_rail_limit.py`.
- **Budget:** 90 minutes; uploads allowed (at most 6), no renders.
- **Done check:**
  1. *Step:* compare the drawn far-past rails with the not-drawn near-past rails (heights at each end, what each end sits on, horizontal length, layer kinds), state one or more candidate rules, and build a board whose rails the candidates disagree about.
  2. *True after:* each candidate rule is checked against every rail with a known live outcome, and the board's manifest says which rails each candidate predicts drawn.
  3. *Miss cases:* a rule fitted to EC5F4HNDRB alone; a board on which every candidate predicts the same; rails past the limit built from pieces Colby's set lacks without saying so.
  4. *Reads:* `scripts/probe_corpus_rails.py` (the 14 flagged rails, s57-t9), `screenshots/corpus_rails/pairs.json`, s55-t11, t19, t71, t72 and s58-t15's reports, `traxgen/validator.py`'s RAIL_DROP_LIMIT and `traxgen/heights.py`.
  5. *Check:* the tests rebuild the board to its sha256, and the report's table lists every known rail with each candidate's prediction and the live outcome.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
