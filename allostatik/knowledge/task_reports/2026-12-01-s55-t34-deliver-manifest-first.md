# s55-t34 — deliver writes its manifest before it judges

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** in s55-t32 a crash in the judging step, after the boot, lost deliver's manifest, so the codes had to be recovered from the log. Write the manifest, with codes, files, sha256s and run records, right after play, then rewrite it with the verdicts. Judge each candidate on its own, so one failure is recorded as that candidate's verdict rather than ending the run.
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** 20 minutes.
- **Done check:**
  1. *Step:* write early; judge per candidate inside a guard.
  2. *True after:* a judge that raises on one candidate leaves a manifest naming every code, with that candidate's verdict `error`, and the others judged.
  3. *Miss cases:* the guard swallows a bug silently; the error is not recorded in the row.
  4. *Reads:* the test's tmp manifest.
  5. *Check:* a test with a judge that raises once.
- **Outcomes declared before any live run:** none, because there is no live run.
