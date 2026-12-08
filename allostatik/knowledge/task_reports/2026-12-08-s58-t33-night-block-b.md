# s58-t33 — night runner, block B (to 04:00, swap limit 10 GB)

**Status:** DONE

**In one paragraph:** Block B ran unattended from 00:08 to 01:53 and stopped itself on D132's grader alarm, the rule doing what it exists for. Seven boots: two dead (the phone's adb stopped answering, with the Mac's load average at 27 to 59), four rounds played and met their declared outcomes, handing out 17 codes, all verified, and round 7's control rendered with the wrong hash. The cause is tonight's polling change (s58-t12/t22/t28): the wait for a still course frame timed out, the render went ahead anyway, and it captured a panel sliding in at the top right. The control's before-play frame matched its reference exactly.

## Open (written before the work)

- **Goal:** Run the night runner unattended until 04:00 under D132's stop rules, with the swap limit at 10 GB by Colby's one-night exception (s58), rotating cover, levels, rails, with-climb, a random palette and plain rounds.
- **Scope:** nothing beyond the ledger and this report; plan `screenshots/night/s58-blockA.json`, night record under `screenshots/night/` (gitignored). Runs from its own worktree at the open commit, which carries s58-t27's limit option and s58-t31's per-boot memory readings.
- **Budget:** until 04:00; the runner's estimate caps uploads.
- **Done check:**
  1. *Step:* `caffeinate -di uv run python -m scripts.night --plan screenshots/night/s58-blockA.json --repeat --until 04:00 --swap-limit-gb 10`.
  2. *True after:* `night.json` lists every round with exit code, handed-out codes and labels, uploads, and swap and memory free before its boot, and a stop reason.
  3. *Miss cases:* a round with no memory reading; a grader alarm that did not stop the night; a stop with no reason; the window overrun.
  4. *Reads:* `night.json`, each round's `deliver.json`, `night_report`.
  5. *Check:* `night_report` on the night folder prints every round, codes by label, and the stop reason, and every round in `night.json` has a `swap_mb`.
- **Outcomes declared before any live run:** each round's `min_handed_out` in the plan (cover 6, levels 4, rails 5, with-climb 2, palette 1, plain 6); no grader alarm; the night ends on the 04:00 window, or on a stop rule named with its reading.

## Close

- **What happened:** `night --plan s58-blockA.json --repeat --until 04:00 --swap-limit-gb 10`, exit 5. Rounds (night_report): 1 cover dead boot (28 min, adb `am force-stop` timed out after 14 plays); 2 levels dead boot (20 min, adb timeouts from the start); 3 rails 8 handed out, all verified, met; 4 with-climb 4, met; 5 palette 3, met; 6 plain 7, met (deliver exit 3, fewer than the 8 asked); 7 cover grader alarm, `control KN6F459ZR3: screenshot md5 9a8d5682..., expected 6a0e12a3...`. Swap before boots 5.76 to 7.28 GB, memory free 61 to 66% (s58-t31's readings). 63 uploads.
- **What changed:** this report only; `screenshots/night/20261208-000830/night.json`, the round folders under `screenshots/deliver/20261208-0*` and `-01*` (gitignored).
- **Evidence:** `s58-t33: in scope -- 1 files changed since open commit 47fdc3b, all declared`; night exit 5; night_report: 7 boots (2 dead), 17 codes (17 verified), 63 uploads; stop `grader alarm: round 7`.
- **Decisions made inside the task:** honour the grader alarm: no further live rounds tonight, and block C (`screenshots/night/s58-blockC.json`) not started.
- **For the record:** declared outcomes: rounds 3 to 6 met; the night did not reach its 04:00 window; it ended on a named stop rule with its reading. The grader alarm found a harness regression from tonight's polling: `screenshots/deliver/20261208-014102/grader/KN6F459ZR3/` holds `before.png` (identical to the reference), `rendered.png` (34,581 px differ, box x 1943-2232, y 29-166: a panel at the top right) and `stable_wait_timeout_20261208-014302.png`. The polling merged in s58-t28 should not ship to the next night until fixed or reverted. Two dead boots came with a load average of 27 to 59 (Spotlight indexing, other sessions on the Mac).
- **Friction:** none in the runner; it stopped on the right rule with the right reading.
- **Next:** fix or revert the polling's timeout path (it captures after a timed-out wait instead of retrying), on a branch, proved live before the next night.
