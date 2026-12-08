# s58-t54 — night_report reads probe rounds

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** `night_report` crashes (`KeyError: 'min_handed_out'`) on a night that holds a probe round (s58-t53); make it report probe rounds: codes played, judge and its exit, dead or not.
- **Scope:** `scripts/night_report.py`, `tests/test_night_report.py`.
- **Budget:** 30 minutes, no renders.
- **Done check:**
  1. *Step:* `round_line` and `build` handle rounds with a `probe` key.
  2. *True after:* a fixture night with a deliver round and a probe round prints both; tonight's night folders still print as before.
  3. *Miss cases:* probe codes counted as handed out; a probe round's dead boot missing from the boot count.
  4. *Reads:* the tests, tonight's night folders.
  5. *Check:* a test pins the mixed night's summary, and the existing tests pass unchanged.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
