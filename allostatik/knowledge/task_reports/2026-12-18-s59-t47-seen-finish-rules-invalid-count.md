# s59-t47 — how often a seen finish is verified while the rules say the course is not VALID

**Status:** open

## Open (written before the work)

- **Goal:** Count, read-only, for the question waiting on Colby (day report item 8): every labelled or handed-out run on disk whose label is verified by a seen trail end while `track_graph.check_course` says INVALID or UNMEASURED for its course; name each, with the rule that refuses it, and say whether the eye agrees with the trail in its last frame. Write `allostatik/knowledge/docs/s59-seen-finish-vs-rules.md`.
- **Scope:** `allostatik/knowledge/docs/s59-seen-finish-vs-rules.md`
- **Budget:** 60 minutes; read-only; no renders, no adb.
- **Done check:**
  1. *Step:* walk `screenshots/deliver/*/deliver.json` rows, `screenshots/finish_frames/*` with known courses, and `MEASURED_FINISHES`; for each verified-by-trail run, rebuild or load its course and run the checker; tabulate.
  2. *True after:* the doc lists every such run (code, where, the rules' verdict and reason, the trail reading), with totals, labelled measured/inferred/guess; if there are none on disk, it says so and names the synthetic case from s59-t30.
  3. *Miss cases:* a run counted from a stale stored verdict instead of re-running the checker; a course whose bytes can't be found counted as either.
  4. *Reads:* `traxgen/trail.py` `label_run` (the `trail.frame is None or valid` path); `scripts/deliver.py`; s59-t30's report.
  5. *Check:* the doc's totals add up to the runs read.
