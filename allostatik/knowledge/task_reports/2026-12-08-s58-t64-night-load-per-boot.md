# s58-t64 — the night runner records load before every boot

**Status:** OPEN

**In one paragraph:** (written at close)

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

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
