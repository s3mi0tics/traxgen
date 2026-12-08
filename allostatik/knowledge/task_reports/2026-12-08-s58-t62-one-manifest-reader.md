# s58-t62 — one manifest reader: piece_timing's wrapper moves home

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** s58-t57 wrapped `analyze_run_times.course_index` inside `piece_timing` to read board, pair and single-object manifests, because the reader's home was out of its scope. Move that reading into `course_index` itself and delete the wrapper, so every caller reads every manifest shape.
- **Scope:** `scripts/analyze_run_times.py`, `scripts/piece_timing.py`, `tests/test_analyze_run_times.py`, `tests/test_piece_timing.py`.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* the extra shapes and the sha256 check live in `course_index`; `piece_timing` calls it directly.
  2. *True after:* runs found with a known course are the same 216 as after s58-t57; `analyze_run_times` finds them too.
  3. *Miss cases:* the wrapper left under another name; a count that moves without saying why.
  4. *Reads:* `affected_tests`, both scripts' output before and after.
  5. *Check:* the affected tests pass and the run counts match before and after.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
