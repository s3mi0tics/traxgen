# s58-t59 — the night runner reads every grader check

**Status:** DONE

**In one paragraph:** The night runner now reads every planted grader check in `deliver.json`, not just two. A planted miss that was handed out stops the night as a grader alarm, whatever its name.

## Open (written before the work)

- **Goal:** `night.py`'s grader alarm reads only `control` and `planted_miss` from `deliver.json`; if s58-t20 (a planted level miss) is merged, a handed-out level miss would be filed as a dead boot (s58-t55). Make the runner read every grader check deliver records, so the alarm is right whichever planted misses deliver plays.
- **Scope:** `scripts/night.py`, `tests/test_night.py`.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* the alarm/dead-boot split reads every planted check in `deliver.json` (today's two, and any `planted_*` key), keeping the rule: a check that ran and found a problem is an alarm; a check that never ran is a dead boot.
  2. *True after:* a fake `deliver.json` with a third planted check that was handed out stops the night as a grader alarm.
  3. *Miss cases:* an unknown key crashing the runner; a check that never ran read as an alarm; today's behaviour changed for today's two checks.
  4. *Reads:* `tests/test_night.py`, `git show s58-t20:scripts/deliver.py` (the `planted_level_miss` key's shape).
  5. *Check:* tests cover the third check handed out (alarm), never played (dead boot), rejected (pass), and today's two unchanged.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** The alarm check now reads the control and every `planted_*` key in `deliver.json`. A planted check that ran and has problems is an alarm. One that never ran ("no run") is a dead boot.
- **What changed:** `grader_alarm` in `scripts/night.py`; five new tests in `tests/test_night.py`.
- **Evidence:** 106 passed (affected tests, base 32fbc08); ruff clean. task_check: `s58-t59: in scope -- 3 files changed since open commit 32fbc08, all declared`
- **Decisions made inside the task:** A `planted_*` value that is not a dict, or has no `problems`, counts as an alarm (unsure is a stop). `planted_miss` is still required, so older manifests behave as before.
- **For the record:** The night runner is right whether or not s58-t20 merges. Tests: third check handed out (alarm), never played (dead boot), rejected (pass), malformed (alarm), today's two unchanged.
- **Friction:** None.
- **Next:** Colby decides whether s58-t20 merges.
