# s59-t43 — the step rule, merge-ready on a branch for Colby's yes

**Status:** open

## Open (written before the work)

- **Goal:** Make branch `s59-t43` = main plus `s59-t38`'s step rule, ready to fast-forward on Colby's yes: resolve the conflict with s59-t42's `plan_unknowns` changes (both rewrote `test_search_tally_checks_every_stride_th_course_only`), re-pin `tests/test_tower_census.py`'s what-if test to the walk's new stop (`heights 32 and 8`, as s59-t38 found), set the 16 generalization cases' expected reads from today's plays (night 20261218-143110: 5 closed finished, 3 open refused, controls finished; plus s59-t32's boards), and re-run the audits on the merged result.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`, `tests/test_tower_census.py`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 90 minutes; no renders, no uploads; tests with `-n 1`.
- **Done check:**
  1. *Step:* merge `s59-t38` into this branch; resolve; re-pin; set the cases' reads; run every affected test, `plan_unknowns` (sample), `audit_checker_corpus` and `--generated`.
  2. *True after:* the full affected list passes; every one of the 14 step test boards (6 from s59-t32, 8 from s59-t42) and their controls read through the checker as the app played them; the sample, app-saved and generated counts match s59-t38's (or every difference is explained); s60-unknowns.md says the rule is measured on 14 boards and lists what remains unmeasured (the 14 sampled courses whose shapes no board played).
  3. *Miss cases:* a conflict resolved by dropping either side's test; a case read set from the rule instead of the play; counts carried from s59-t38 instead of re-run.
  4. *Reads:* s59-t38's and s59-t42's reports; `screenshots/night/20261218-131709/round_01_judge.txt`, `round_02_judge.txt`, `screenshots/night/20261218-143110/round_01_judge.txt`, `round_02_judge.txt`, `screenshots/night/20261218-120339/round_04_judge.txt`.
  5. *Check:* affected tests pass with `-n 1`; the three audits' counts quoted.
