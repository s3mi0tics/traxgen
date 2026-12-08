# s58-t4 — planted level miss, offline half

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Build level courses whose marble should miss where the camera can see it, so a live run can pick one as deliver's planted level miss.
- **Scope:** `scripts/probe_level_miss.py`, `tests/test_probe_level_miss.py`.
- **Budget:** 90 minutes; uploads allowed (at most 10), no renders.
- **Done check:**
  1. *Step:* from the search's level routes, build candidates whose goal is not drawn under a level (`occlusion_census.hidden_by`) and which should miss; write the courses and a manifest under `screenshots/level_miss/`, with each candidate's `check_course` verdict and sha256; `--upload` adds share codes.
  2. *True after:* at least four candidates exist on disk, each built so that the trail reader's level path, not `check_course` alone, is what rejects it when played.
  3. *Miss cases:* a candidate whose goal is hidden, so a miss cannot be seen; one the rules refuse, so the trail reader is never exercised (say so if no other kind of miss can be built); a manifest without the sha256 the course file has.
  4. *Reads:* the manifest, the course files, and how `deliver.grade_planted_miss` judges `NEJM79WSO7`.
  5. *Check:* the tests rebuild each candidate to its manifest sha256, and confirm `hidden_by` finds nothing over its goal.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
