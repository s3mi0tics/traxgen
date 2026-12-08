# s58-t5 — close_check.py, the read-back pass as a script

**Status:** DONE

**In one paragraph:** `scripts/close_check.py` compares the canonical files with a base commit, lists changed sections and numerals, and fails when plan.md changed with no new dated log entry.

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

- **What happened:** I built the script and ten tests, and ran it for real. All passed.
- **What changed:** `scripts/close_check.py` and `tests/test_close_check.py`, new files.
- **Evidence:** `uv run pytest tests/test_close_check.py -n 0 -q`: 10 passed. Full suite: 1865 passed, 63 skipped. Real run `uv run python -m scripts.close_check --base ef1a7ac~6` named the changed sections and numerals per file and printed PASS. `task_check`: `s58-t5: in scope -- 2 files changed since open commit 127e39d, all declared`.
- **Decisions made inside the task:** A log entry counts as new only if its bold header is not in the base. Editing an old entry's body therefore fails the check. A renamed section shows as two changed sections. Exit 2 means git could not answer.
- **For the record:** `workflow.md` Part 2 can now say `scripts/close_check.py` is built. The command is `uv run python -m scripts.close_check` (base HEAD, run before the commit) or `--base REV`. Note for the close: new log entries are appended below `## Retired 2026-09-11 (s34)`, so the script reports log.md changes under that heading. Plan item 34 (log order) is the cause. It does not affect the pass or fail.
- **Friction:** Numerals are noisy: a plan change lists 181 of them. The list is for a human to scan against re-derived figures, not to judge by.
- **Next:** Wire the script into the close routine's read-back pass text.
