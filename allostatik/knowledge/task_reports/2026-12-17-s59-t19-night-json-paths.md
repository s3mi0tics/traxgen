# s59-t19 — night.json stores each round's folder so it survives the worktree that ran it

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `night.json` stores each round's folder as an absolute path inside the checkout that ran it, so it goes stale once that worktree is removed (s58-t25, plan.md *Named, not fixed*); store it relative to the night folder, and read old absolute paths as before.
- **Scope:** `scripts/night.py`, `tests/test_night.py`, `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 60 minutes, no renders; tests at `-n 1`.
- **Done check:**
  1. *Step:* write round folders relative to the night folder; resolve them on read; fall back for an absolute path, and for a gone folder as `night_report` already does.
  2. *True after:* a night moved to another checkout still finds its rounds; an s58 `night.json` still reads.
  3. *Miss cases:* an old night.json fails to read; a resumed night writes a mix it cannot read back.
  4. *Reads:* s58-t25's report; `screenshots/night/` in the main checkout (read-only).
  5. *Check:* the scope's tests pass at `-n 1`, and `night_report` on the s58 night's folder prints as before.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
