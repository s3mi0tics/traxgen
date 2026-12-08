# s58-t5 — close_check.py, the read-back pass as a script

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Build `scripts/close_check.py`, the script `workflow.md` Part 2's read-back pass has been waiting for.
- **Scope:** `scripts/close_check.py`, `tests/test_close_check.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* compare the working tree's canonical files (`plan.md`, `log.md`, `decisions.md`, `observations.md`, `vision.md`, `knowledge/environment.md`) against a base commit.
  2. *True after:* it names the changed `##` sections per file; it fails when `plan.md` changed and `log.md` gained no new dated session entry (the session log moved to `log.md` in s31); it lists the numerals in the changed lines.
  3. *Miss cases:* a section renamed rather than edited reads as unchanged; a log edit that only touched an old entry passes as a new entry; numerals inside code spans counted twice or missed.
  4. *Reads:* git diffs built in temporary repos in the tests; one real run against `ef1a7ac`.
  5. *Check:* the tests cover a plan-only change (fails), a plan plus new log entry (passes), an old-entry edit (fails), and section naming; the real run prints sections and exits 0 on a clean tree.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
