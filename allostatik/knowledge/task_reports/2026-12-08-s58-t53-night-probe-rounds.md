# s58-t53 — the night runner plays measurement boards too

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** A night plan can hold probe rounds (play a list of share codes with `probe_finish_frames`, then run a named judge) beside deliver rounds, under the same stop rules, so an unattended night can measure the edges of a rule between hand-out rounds (the s55 loop proposal's first optimisation target).
- **Scope:** `scripts/night.py`, `tests/test_night.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* a plan round may be `{"name": ..., "probe": [codes], "runs": N, "judge": "scripts.probe_x --judge", "declared": "..."}`; the runner plays it in one boot, runs the judge, records exit codes, the judge's output path, and the boot's memory readings.
  2. *True after:* a fake night with one deliver round and one probe round runs both, applies the swap, dead-boot and window rules to the probe round, and writes both to `night.json`.
  3. *Miss cases:* a probe round's uploads counted against the cap though it uploads nothing; a probe boot that dies not counted as a dead boot; a judge failure read as a grader alarm.
  4. *Reads:* `tests/test_night.py`, `scripts/probe_finish_frames.py`'s exit codes.
  5. *Check:* tests cover the mixed plan, a dead probe boot, a failing judge, and old plans still loading.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
