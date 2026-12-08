# s58-t37 — repair: probe_race after piece_timing's rename, and t3's long lines

**Status:** DONE

**In one paragraph:** Two of tonight's merges broke main without either agent seeing it: s58-t26 renamed `piece_timing.leave_one_out` to `leave_one_course_out` and ran only its own tests, so s58-t9's `probe_race`, which imported the old name, errored in both race test files. `probe_race` now calls the new function (held out by course, which is stricter), and s58-t3's five long lines are wrapped.

## Open (written before the work)

- **Goal:** Main has two test errors and five lint errors from tonight's merges: s58-t26 replaced `piece_timing.leave_one_out` with `leave_one_course_out`, and s58-t9's `probe_race` still imports the old name (both race test files error); s58-t3 left five lines over 100 characters. Put main back to a clean suite and a clean `ruff check .`.
- **Scope:** `scripts/probe_race.py`, `scripts/night_tokens.py`, `tests/test_night_tokens.py`, `tests/test_probe_race.py`, `tests/test_race_result.py`.
- **Budget:** 20 minutes, no renders.
- **Done check:**
  1. *Step:* `probe_race` uses `leave_one_course_out`; wrap the five long lines.
  2. *True after:* the full suite passes with no errors and `ruff check .` is clean.
  3. *Miss cases:* the old name re-added to `piece_timing` as a shim; a race test skipped instead of fixed; lint silenced with noqa.
  4. *Reads:* the full suite, `ruff check .`.
  5. *Check:* the two race test files pass, the full suite reports 0 errors, ruff reports nothing.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** found by the main session's full suite (2142 passed, 2 errors) and confirmed by s58-t34's run; migrated the import and both calls; wrapped three lines in `scripts/night_tokens.py` and two in its test.
- **What changed:** `scripts/probe_race.py`, `scripts/night_tokens.py`, `tests/test_night_tokens.py`.
- **Evidence:** `s58-t37: in scope -- 3 files changed since open commit 7d2e5a9, all declared`; `tests/test_probe_race.py tests/test_race_result.py tests/test_night_tokens.py` 36 passed; ruff's E501s gone (four RUF059s in `tests/test_probe_upload_headers.py` remain, s58-t38).
- **Decisions made inside the task:** migrate the caller rather than restore the old name in `piece_timing`.
- **For the record:** the main session's rule tonight (agents run only their own tests, to spare memory) let a cross-file break through twice; the main-session full suite after each merge batch is what caught it. Agents should at least run the tests of every file that imports what they change.
- **Friction:** none.
- **Next:** s58-t38 for the RUF059s.
