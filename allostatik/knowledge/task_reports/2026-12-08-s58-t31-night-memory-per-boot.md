# s58-t31 — the night runner records memory before every boot

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Write swap used and memory free into `night.json` before every boot, not only when the swap rule stops the night, so the next decision on D132's swap rule has a reading for every boot (s58-t24's recommendation under every option).
- **Scope:** `scripts/night.py`, `tests/test_night.py`.
- **Budget:** 30 minutes, no renders.
- **Done check:**
  1. *Step:* read `sysctl vm.swapusage` and `memory_pressure`'s free percentage before each round's boot and store both with a timestamp in that round's record (and in the stop record when the rule fires).
  2. *True after:* every round in `night.json` carries `swap_mb` and `memory_free_pct` read before its boot.
  3. *Miss cases:* the reading taken after the round; an unreadable memory_pressure crashing the night (it must record null and go on; only swap decides the stop); old night.json files failing to load.
  4. *Reads:* `tests/test_night.py`.
  5. *Check:* tests show both readings on every round, a null when `memory_pressure` fails, and an old night.json resuming.
- **Outcomes declared before any live run:** none, because there is no live run in this task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
