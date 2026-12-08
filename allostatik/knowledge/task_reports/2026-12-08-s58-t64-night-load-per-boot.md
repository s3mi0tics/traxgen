# s58-t64 — the night runner records load before every boot

**Status:** DONE

**In one paragraph:** The night runner now records the Mac's three load averages before every boot, beside swap and memory free. It only records them. A failed read is null and old night.json files still load.

## Open (written before the work)

- **Goal:** Tonight's two dead boots came with the Mac's load average at 27 to 59 while memory was fine (61 to 66% free), so record the 1-, 5- and 15-minute load averages beside swap and memory free before every boot (s58-t31's readings), giving the next stop-rule decision the reading that may matter.
- **Scope:** `scripts/night.py`, `tests/test_night.py`.
- **Budget:** 30 minutes, no renders.
- **Done check:**
  1. *Step:* read `os.getloadavg()` (or `sysctl -n vm.loadavg`) with the other readings, store it per round and in the stop record.
  2. *True after:* every round in `night.json` carries `load_avg` read before its boot; a failed read records null and decides nothing.
  3. *Miss cases:* load read after the round; a load reading that stops the night (it must not: no rule uses it yet); old night.json failing to load.
  4. *Reads:* `tests/test_night.py`.
  5. *Check:* tests show the reading on every round, null on failure, and an old night.json resuming.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I added the load averages to the night runner. It reads them before each boot, next to swap and memory free. Nothing uses them to stop the night.
- **What changed:** `scripts/night.py` has `read_load_avg()`, a `load_avg` field on every round, and the same reading in the stop record. `tests/test_night.py` has five new tests and one edited test.
- **Evidence:** 111 affected tests pass; ruff clean. task_check: `s58-t64: in scope -- 3 files changed since open commit 70786cf, all declared`
- **Decisions made inside the task:** The reading is a list of three numbers (1, 5, 15 minutes), rounded to 2 places, from `os.getloadavg()`. A failed read stores null. Old night.json files load because the field defaults to null.
- **For the record:** Every round in night.json now carries `load_avg` [1, 5, 15 min], read before its boot. It is recorded only; no stop rule uses it. A rule needs more nights of readings first.
- **Friction:** None.
- **Next:** After a night or two, compare `load_avg` on dead boots with good ones, then decide on a rule.
