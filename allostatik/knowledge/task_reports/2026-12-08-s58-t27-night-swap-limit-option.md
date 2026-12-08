# s58-t27 — the night runner's swap limit as an option

**Status:** DONE

**In one paragraph:** `scripts.night --swap-limit-gb N` sets the swap limit the before-boot check uses, writes it to `night.json` as `swap_limit_mb`, and keeps it on `--resume`; the default stays D132's 5 GB and the stop message now names the limit. Colby granted 10 GB for s58 only, awake at about 00:00, after the first block stopped on 5.87 GB.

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

- **What happened:** a `swap_limit_mb` field on `Night`, a keyword on `stop_before`, and the flag in `main`; four tests: 6 GB boots under 10, the default stops at 6 GB and names the limit, 10.0 GB still stops under 10, a resume keeps 10. Breaking the check back to the constant fails 2 of them.
- **What changed:** `scripts/night.py`, `tests/test_night.py`.
- **Evidence:** `s58-t27: in scope -- 2 files changed since open commit 3f83b35, all declared`; `tests/test_night.py` 52 passed; mutation (check reads the constant) 2 failed; dry run prints `limit 10 GB`.
- **Decisions made inside the task:** the limit belongs to the night, not the plan, so a resume cannot fall back to 5 GB silently.
- **For the record:** decisions.md should carry the one-night exception (s58, 10 GB, Colby's word), not a change to D132; s58-t24's evidence is for the rule itself.
- **Friction:** none.
- **Next:** night block B with `--swap-limit-gb 10`.
