# s58-t36 — #12: which upload headers are required

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Answer open question #12 by uploading one known course with each header dropped in turn, so the uploader sends only what the endpoint needs and we know what would break it.
- **Scope:** `scripts/probe_upload_headers.py`, `tests/test_probe_upload_headers.py`.
- **Budget:** 45 minutes; at most 12 uploads, no renders.
- **Done check:**
  1. *Step:* upload the control course's bytes with the full header set, then once with each header left out, recording status and returned code.
  2. *True after:* a table of headers with required or not, and the full set still working at the end.
  3. *Miss cases:* a failure from rate limiting read as a required header; the uploader itself changed; more than 12 uploads.
  4. *Reads:* `traxgen/uploader.py`, `docs/refs/` upload notes, the probe's output file under `screenshots/upload_headers/`.
  5. *Check:* the probe prints one row per header with its response, the last row a full-set control that succeeds; the test checks the row-building against a fake transport.
- **Outcomes declared before any live run:** the full set succeeds first and last; any header whose removal fails is called required only if the failure repeats once.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
