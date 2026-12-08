# s58-t24 — does swap predict a bad boot? (D132's swap rule)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Gather every boot this project has recorded with the Mac's memory readings beside it, and say whether swap used, memory free or neither predicts a failed boot, so Colby can decide on D132's swap rule with numbers.
- **Scope:** `allostatik/knowledge/docs/swap-rule-evidence.md`, `scripts/swap_evidence.py`, `tests/test_swap_evidence.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* collect boots and their outcomes from task reports, `night.json` files, `screenshots/device_evidence/`, and `log.md`'s swap mentions (s49 to s58); tabulate swap used, memory free and outcome.
  2. *True after:* the doc shows the table, what each reading predicts, and two or three options for the rule with a recommended pick.
  3. *Miss cases:* boots with no reading dropped silently; a reading taken hours away from its boot used as if at the boot; tonight's stop treated as a failed boot.
  4. *Reads:* `allostatik/log.md`, `allostatik/knowledge/task_reports/`, `screenshots/device_evidence/`, `screenshots/night/*/night.json`.
  5. *Check:* `scripts/swap_evidence.py` reprints the table and counts, and its test pins them on a fixture.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
