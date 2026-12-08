# s58-t36 — #12: which upload headers are required

**Status:** DONE

**In one paragraph:** Only the Content-Type header is required by the upload endpoint; x-unity-version, user-agent and accept can be left out. 7 uploads.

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

- **What happened:** I uploaded the control course (177 bytes, code `KN6F459ZR3`) 7 times: full set, each header left out in turn, full set again. Only `Content-Type` is needed. Without it the endpoint answers HTTP 302 with no code, twice. The other three headers can go.

| Header | Needed? | Answer when left out |
|---|---|---|
| Content-Type (multipart boundary) | yes | 302, no code (twice) |
| x-unity-version | no | 200, KN6F459ZR3 |
| user-agent | no | 200, KN6F459ZR3 |
| accept | no | 200, KN6F459ZR3 |

  The full set worked at the start and at the end. No rate limiting seen.
- **What changed:** new `scripts/probe_upload_headers.py` and `tests/test_probe_upload_headers.py` (6 tests, fake transport, pass). `traxgen/uploader.py` is untouched. Results: `screenshots/upload_headers/results.json`.
- **Evidence:** `task_check`: s58-t36: in scope -- 2 files changed since open commit 271751e, all declared. Tests: 6 passed. Uploads used: 7 of 12.
- **Decisions made inside the task:** the probe uses `http.client`, not urllib, because urllib adds its own User-Agent when one is missing, which would hide the test. The uploader keeps sending all four headers; dropping the optional ones is a later choice, not made here.
- **For the record:** #12 answered: only `Content-Type` is required; `x-unity-version`, `user-agent` and `accept` are not (one upload each, 2026-12-08, s58-t36). Caveat: the optional ones were tested one at a time, not together.
- **Friction:** none.
- **Next:** none needed. If the loop wants a lighter request, the uploader can drop the three optional headers; keeping them costs nothing.
