# s58-t27 — the night runner's swap limit as an option

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** Let a night run with a different swap limit when Colby grants one, as he did for s58 (10 GB, one night), and record the limit used in `night.json`; the default stays D132's 5 GB.
- **Scope:** `scripts/night.py`, `tests/test_night.py`.
- **Budget:** 20 minutes, no renders.
- **Done check:**
  1. *Step:* `--swap-limit-gb` (default 5) sets the limit the before-boot check uses; it is written to `night.json` and kept on `--resume`.
  2. *True after:* with 10, a reading of 6 GB lets the boot go ahead; with the default, it stops the night as before; the stop message names the limit.
  3. *Miss cases:* the flag accepted but the check still reading the constant; a resume falling back to 5 GB silently; the default changed.
  4. *Reads:* `tests/test_night.py`.
  5. *Check:* tests cover 6 GB under 10 (no stop), 6 GB under the default (stop), the limit in `night.json`, and a resume keeping it.
- **Outcomes declared before any live run:** none, because there is no live run in this task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
