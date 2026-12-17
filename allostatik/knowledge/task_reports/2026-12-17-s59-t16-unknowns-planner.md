# s59-t16 — the next unknowns: rank what the checker cannot yet judge, and plan the boards that would measure it

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Rank the reasons the checker answers UNMEASURED, over the app-saved corpus and over what the search could build with Colby's set, and for the top few write the measurement each needs (a board, its declared outcome, and how a night would play it), so the next night measures the unknowns that unlock the most valid boards.
- **Scope:** `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/night_plans/`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 120 minutes, no renders; at most 12 uploads, only for boards a plan round names; tests at `-n 1`.
- **Done check:**
  1. *Step:* a script that counts each UNMEASURED reason (corpus: `scripts.audit_checker_corpus`'s data; search: a sample of the walks `route_search` would make if the rule were known, where it can say), ranks them by courses unlocked, and for the top three to five names the smallest board that would measure the rule; build and upload those boards with existing probe helpers where they fit; write `scripts/night_plans/s60-unknowns.json` and a plain-words doc for Colby.
  2. *True after:* the doc lists the ranked unknowns with counts the script prints; each planned board passes `check_course` up to the one unmeasured rule and `validate_strict` against Colby's set; the plan's dry run prints every round.
  3. *Miss cases:* counts copied from older reports; a board whose miss could be blamed on more than one unknown; a rule decided by the planner instead of measured; a plan round with no declared outcome.
  4. *Reads:* `scripts.audit_checker_corpus` output, `traxgen/track_graph.py`'s UNMEASURED reasons, `vision.md`, the s58-t10 and s59-t4 reports.
  5. *Check:* `scripts.plan_unknowns` prints the ranking quoted in the doc, its test passes, and `night --dry-run --plan scripts/night_plans/s60-unknowns.json` prints every round.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
