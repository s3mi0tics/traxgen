# s58-t20 — the planted level miss in deliver's grader (branch only)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Add `9SJW2ZA42P` (s58-t4's drop into a turned catch, seen to miss by trail in s58-t15) to deliver's per-boot grader beside `NEJM79WSO7`, on a branch Colby approves before it merges (D132: the grader is his gate).
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* deliver plays both planted misses each boot and fails the grader (exit 5) if either is handed out or never played; the level miss is pinned by sha256 like the first.
  2. *True after:* the grader's record names both misses with their verdicts and problems; nothing else in deliver changes.
  3. *Miss cases:* the second miss checked only for "played"; a boot where it never loaded read as a pass; the hand-out rule changed.
  4. *Reads:* `tests/test_deliver.py`, s58-t15's frames for `9SJW2ZA42P`.
  5. *Check:* tests cover the level miss handed out (exit 5), never played (exit 5) and rejected (pass), and the real frames from s58-t15 grade as a pass.
- **Outcomes declared before any live run:** none; the branch is not merged tonight.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
