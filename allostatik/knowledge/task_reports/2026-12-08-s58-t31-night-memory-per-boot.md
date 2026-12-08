# s58-t31 — the night runner records memory before every boot

**Status:** DONE

**In one paragraph:** The night runner now reads swap and memory free before every boot and writes both, with a time, into that round's record.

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

- **What happened:** Added a memory_pressure reader that returns null on any failure. Before each round the runner reads memory, then swap through a wrapper that notes the value the stop rule saw, so there is one swap reading per round.
- **What changed:** `scripts/night.py`: `RoundResult` has `swap_mb`, `memory_free_pct`, `read_at` (default null, so old night.json files load); `main` and `run_night` take `memory_free=`; the stop record carries a `before` block. `tests/test_night.py`: 6 new tests.
- **Evidence:** 59 passed in `tests/test_night.py`; ruff clean. `task_check`: s58-t31: in scope -- 2 files changed since open commit 602e228, all declared
- **Decisions made inside the task:** The reading is stored in the `running` record, so a round the runner died in keeps it. Only swap decides a stop; a memory failure is null.
- **For the record:** From the next night, every round in night.json shows swap and memory free before its boot. Rounds from older nights show null.
- **Friction:** None.
- **Next:** After a night, compare swap_mb and memory_free_pct against boot outcomes (s58-t24's question).
