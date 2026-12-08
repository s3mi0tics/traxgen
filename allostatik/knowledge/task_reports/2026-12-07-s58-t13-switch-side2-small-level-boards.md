# s58-t13 — measurement boards for #31 and #46, offline half

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Build two boards for live runs: one where a second marble follows a first through a switch entered by side 2 (#31), and one with a small level, which the app draws though Colby's set has none (#46, D131).
- **Scope:** `scripts/probe_switch_side2.py`, `tests/test_probe_switch_side2.py`, `scripts/probe_small_level.py`, `tests/test_probe_small_level.py`.
- **Budget:** 90 minutes; uploads allowed (at most 8), no renders.
- **Done check:**
  1. *Step:* build each board from measured pieces, write it with a manifest (what each run should show if the answer is yes, and if no) under `screenshots/`, and upload with `--upload`.
  2. *True after:* each board has a code, a sha256, and declared readings for both answers, so the live run can only be read one way.
  3. *Miss cases:* a board where both answers produce the same frames; a small level placed where the app draws nothing (#43); a declared reading written after the run.
  4. *Reads:* the manifests, the course files, `scripts/probe_switch_flip.py` (s48's board), `scripts/height_pieces.py` (s55's level boards).
  5. *Check:* the tests rebuild each board to its sha256, and the manifest's two readings differ in a named cell.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
