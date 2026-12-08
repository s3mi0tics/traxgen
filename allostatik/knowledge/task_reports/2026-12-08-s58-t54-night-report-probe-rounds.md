# s58-t54 — night_report reads probe rounds

**Status:** DONE

**In one paragraph:** `night_report` now prints probe rounds (codes played, judge and its exit, dead or not) and counts their boots, and a night mixing deliver and probe rounds no longer crashes it.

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

- **What happened:** The report now reads a night with probe rounds. It no longer crashes.
- **What changed:** `scripts/night_report.py` has a `probe_line`: round name, played or DEAD, codes, plays loaded, the judge and its exit. `build` skips the deliver folder for probe rounds. A test pins a night with a deliver round and two probe rounds.
- **Evidence:** 10 tests pass, ruff clean. Both night folders (`20261207-231939`, `20261208-000830`) print as before. task_check: `s58-t54: in scope -- 3 files changed since open commit 0af1df0, all declared`.
- **Decisions made inside the task:** Probe codes are not "handed out", so they stay out of the codes list. A probe round's dead boot counts in the boot count through its outcome, as before. A judge that did not run prints "not run".
- **For the record:** `night_report` reads probe rounds (s58-t54).
- **Friction:** None.
- **Next:** none.
