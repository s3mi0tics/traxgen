# s58-t24 — does swap predict a bad boot? (D132's swap rule)

**Status:** DONE

**In one paragraph:** Swap used does not predict a dead boot at the 5 GB line. Of 27 boots with swap read within 15 minutes, 4 of 14 below 5 GB were dead and 6 of 13 above it, a gap chance gives almost half the time (p = 0.44). Dead boots happen at 2.9 and 3.3 GB, three in a row once. The only strong signal is at 15 GB and over, where 1 boot in 7 was clean, and those boots all come from two days with a long-loaded Mac. Memory free has five readings and no pattern. Between 5 and 13.9 GB the record holds one boot. The doc offers three options; my pick is to drop the swap stop, let D132's three-dead-boots rule decide, and log swap and memory free before every boot.

## Open (written before the work)
- **Goal:** Gather every boot this project has recorded with the Mac's memory readings beside it, and say whether swap used, memory free or neither predicts a failed boot, so Colby can decide on D132's swap rule with numbers.
- **Scope:** `allostatik/knowledge/docs/swap-rule-evidence.md`, `scripts/swap_evidence.py`, `tests/test_swap_evidence.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* collect boots and their outcomes from task reports, `night.json` files, `screenshots/device_evidence/`, and `log.md`'s swap mentions (s49 to s58); tabulate swap used, memory free and outcome.
  2. *True after:* the doc shows the table, what each reading predicts, and two or three options for the rule with a recommended pick.
  3. *Miss cases:* boots with no reading dropped silently; a reading taken hours away from its boot used as if at the boot; tonight's stop treated as a failed boot.
  4. *Reads:* `allostatik/log.md`, `allostatik/knowledge/task_reports/`, `screenshots/device_evidence/`, `screenshots/night/*/night.json`.
  5. *Check:* `scripts/swap_evidence.py` reprints the table and counts, and its test pins them on a fixture.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Read every task report from s49 to s58 that mentions swap or a boot, the device evidence stamps, tonight's night logs, `plan.md` #21 and the loop proposal.
  - Listed 35 boots one by one, each with its outcome (clean, retry, dead) and the nearest swap and memory-free reading, with the time between them. Counted 31 more boots that have no reading or no outcome.
  - A reading counts only within 15 minutes of its boot. Tonight swap rose 5.5 GB in 57 minutes, so 30 minutes off can mean about 3 GB wrong. The script also prints the 30-minute window as a check.
  - Within 15 minutes: 27 boots. Under 5 GB, 14 boots, 4 dead. 5 to 10 GB, 1 boot, dead. 10 to 15 GB, 5 boots, 1 dead. 15 GB and over, 7 boots, 4 dead and 1 clean.
  - A stop at 5 GB would have stopped 13 boots (6 dead) and let through 14 (4 dead), p = 0.44. At 15 GB, p = 0.36; with the 30-minute window it reaches 0.05, leaning on readings 19 to 27 minutes after their boots.
  - Memory free: 5 readings near a boot, none on a clean boot. 32% came with a retry and two dead boots.
  - Tonight's three boots: retry at 0.4 GB, retry (reading 28 minutes away), clean (read under 5 GB, value not kept). The 5.87 GB stop had no boot after it.
- **What changed:**
  - `allostatik/knowledge/docs/swap-rule-evidence.md` (new): the table, what each reading predicts, what else swap could be measuring, problems found in the record, and three options with a pick.
  - `scripts/swap_evidence.py` (new): the table as data, each row citing its file and a quote; prints the table, band counts, stop-line scores with a Fisher p, and the uncounted boots. `--check` checks every quote against its file. `--window` sets the minutes.
  - `tests/test_swap_evidence.py` (new): the counting rules on fixtures, a negative control for the quote check, and the real table's counts pinned.
- **Evidence:**
  - `s58-t24: in scope -- 4 files changed since open commit 6be79de, all declared`
  - `uv run pytest tests/test_swap_evidence.py -n 0 -q`: 11 passed. `ruff check` clean on both files.
  - `uv run python -m scripts.swap_evidence --check`: `cites: 0 quotes missing, 0 files not on this disk`.
- **Decisions made inside the task:**
  - Outcome is three-way. A retry is #21's first-launch flake and shows at every swap level, so the rule question is about dead boots.
  - The near window is 15 minutes, and the far rows stay in the table, marked, rather than dropped.
  - Where a report and its own log disagree, the table follows the log (s58-t15) or the evidence folder (s52-t20), and the doc says so.
  - s53-t6's first boot is excluded: it failed on its script's own bug.
- **For the record:**
  - D132's 5 GB swap line does not separate dead boots from good ones on the record (p = 0.44 over 27 boots). Options and the pick are in `knowledge/docs/swap-rule-evidence.md`; Colby's call.
  - `night.py` keeps the swap value only when it stops the night; every option includes writing swap and memory free into `night.json` before each boot.
  - s58-t15's report says its first load was clean; its log shows attempt 1 refused (build tutorial) and attempt 2 working.
  - s58-t1's report says its round ran to about 23:30; its log was last written at 23:02.
  - s52's log entry says first launch 0 of 7; s52-t20's report says all five loaded first try, and no failed attempt is on file in its window.
  - #70 / #21: dead boots at low swap: three in a row at 3.3 GB (s54-t6), one at 2.9 GB with load 9.45 (s55-t8).
- **Friction:** the record gives swap in GB divided by 1000 in some reports and 1024 in others; harmless here (2.4%) but worth one convention. Boot times had to be pieced together from commit times and evidence stamps, because no boot writes its own time and memory.
- **Next:** Colby picks an option. Whatever he picks, `night.py` writes swap and memory free per boot, one small task.
