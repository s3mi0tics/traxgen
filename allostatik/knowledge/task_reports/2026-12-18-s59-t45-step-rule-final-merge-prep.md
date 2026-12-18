# s59-t45 — fold s59-t44's played boards into the step rule's merge branch

**Status:** open

## Open (written before the work)

- **Goal:** Make branch `s59-t45` = main (with s59-t44's 8 boards) plus `s59-t43` (the step rule, merge-ready), with s59-t44's 8 cases' expected reads set from their plays in night 20261218-150632 (closed: basin 7 and 4, SWITCH_LEFT 2, CROSS 2, GOAL_RAIL 4 finished; open: SWITCH_RIGHT 5, THREEWAY 5, CROSS 2 refused; every control finished), so it fast-forwards onto main on Colby's yes.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`, `tests/test_tower_census.py`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 60 minutes; no renders, no uploads; tests with `-n 1`.
- **Done check:**
  1. *Step:* merge `s59-t43` into this branch; resolve s59-t44's named conflicts (PLANS[SIDE_BY_SIDE], the BOARDS tail, the doc table) keeping both sides; set the 8 reads from the plays; run the affected list and `plan_unknowns` (sample).
  2. *True after:* all 22 step test boards and their controls read through the checker as the app played them; the sample still reads 4,635 / 33 / 0 and no sampled step shape is left unplayed; the doc says the rule rests on 22 boards.
  3. *Miss cases:* a read set from the rule instead of the play; a side's test dropped in the merge.
  4. *Reads:* s59-t43's and s59-t44's reports; `screenshots/night/20261218-150632/round_01_judge.txt` and `round_02_judge.txt`.
  5. *Check:* affected tests pass with `-n 1`; the sample counts quoted.
