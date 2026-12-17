# s59-t10 — task_check, close_check and make_record_index work in both record shapes

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Make the three project scripts that hard-code the record's old file names (`scripts/task_check.py`, `scripts/close_check.py`, `scripts/make_record_index.py`) work in the files shape and the entries shape alike, so a conversion Colby approves needs no script fix (s59-t7's finding).
- **Scope:** `scripts/task_check.py`, `tests/test_task_check.py`, `scripts/close_check.py`, `tests/test_close_check.py`, `scripts/make_record_index.py`, `tests/test_make_record_index.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* in the entries shape: `task_check` refuses a task that writes into `allostatik/decisions/`, `observations/`, `changes/` or `log/` (the session-close files); `close_check` asks for a new `log/` entry where it asked for a changed `log.md`; `make_record_index` says the index is built by `build-index.sh` there and exits cleanly; nothing changes in the files shape.
  2. *True after:* each script's tests cover both shapes; run read-only against branch `s59-convert` (the rehearsal conversion, `593fd99`), each script gives the right answer on the real converted record.
  3. *Miss cases:* a task writing an entry file passes `task_check`; the files-shape behaviour changes; tests only on made-up repos with no run against `s59-convert`; `s59-convert` modified.
  4. *Reads:* s59-t7's report, `allostatik/workflow.md` Part 1 (*The record's two shapes*) and Part 2 (*Task routine*), branch `s59-convert`.
  5. *Check:* the three test files pass, and the report quotes each script's output on a scratch worktree of `s59-convert`.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
