# s58-t37 — repair: probe_race after piece_timing's rename, and t3's long lines

**Status:** OPEN

**In one paragraph:** (written at close)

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

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
