# s58-t38 — lint: unused variables in s58-t36's test

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** `ruff check .` is clean on main again: four RUF059 (unused unpacked `calls`) in `tests/test_probe_upload_headers.py`.
- **Scope:** `tests/test_probe_upload_headers.py`.
- **Budget:** 10 minutes, no renders.
- **Done check:**
  1. *Step:* rename the four unused `calls` to `_calls`.
  2. *True after:* `ruff check .` reports nothing; the file's tests pass.
  3. *Miss cases:* a noqa instead of a fix; a test's assertion removed.
  4. *Reads:* ruff, the test file.
  5. *Check:* ruff clean and 6 passed.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
