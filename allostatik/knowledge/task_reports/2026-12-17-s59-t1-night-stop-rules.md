# s59-t1 — the night's stop rules: the planted level miss in every boot, and Colby's dead-boot swap wait

**Status:** DONE

**In one paragraph:** `s58-t20` is merged, so deliver plays the planted level miss `9SJW2ZA42P` in every boot. The night runner reads it as a grader alarm when it is handed out, and as a dead boot when it never plays. The swap stop before a boot is gone. After three dead boots in a row, the night now reads swap every 5 minutes for up to an hour. It resumes at 10 GB or less, and stops if swap is still over 10 GB at the hour. A boot whose grader passed but whose candidates never played is now a dead boot, not a miss.

## Open (written before the work)

- **Goal:** Merge `s58-t20` (the planted level miss `9SJW2ZA42P` in every boot) with `night.py`'s `grader_alarm` reading `planted_level_miss`, and replace the swap stop with Colby's s59 rule (`knowledge/docs/s59-colby-calls.md`, calls 1 and 2).
- **Scope:** `scripts/night.py`, `tests/test_night.py`, `scripts/deliver.py`, `tests/test_deliver.py`, `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* merge `s58-t20`; make `grader_alarm` read `planted_level_miss`; remove `--swap-limit-gb` and the swap-before-boot stop; after three dead boots in a row, read swap every 5 minutes for up to 1 hour, logging swap and free memory each time in `night.json`; stop the night if swap is still over 10 GB at the hour; if it drops under 10 GB, resume and reset the dead-boot count; make sure a dead boot is never a grader alarm (a round with no judged plays does not count toward "missed its declared outcome twice running").
  2. *True after:* `s58-t20`'s commit is in the branch; a boot that hands out or never plays the planted level miss raises a grader alarm; the wait runs with an injected clock and swap reader; an old `night.json` holding `swap_limit_mb` still resumes; `night --dry-run` prints the new rule.
  3. *Miss cases:* `grader_alarm` ignores `planted_level_miss`; the wait really sleeps in tests; a dead-boot round counts as a missed declared outcome, so two dead boots raise a grader alarm before Colby's rule can fire; resuming an s58 `night.json` fails; the hour is counted from the wrong boot.
  4. *Reads:* `tests/test_night.py`, `tests/test_deliver.py`, the `night --dry-run` output, `s58-t20`'s report.
  5. *Check:* the pinned tests pass under `uv run pytest -n 2`, `scripts.affected_tests` passes, and the report quotes the dry run's rule line.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - `git merge s58-t20` merged cleanly. Its deliver tests pass on today's code.
  - `grader_alarm` already read `planted_level_miss`. s58-t59 made it read every `planted_*` key in `deliver.json`. So no change was needed there. I added tests that prove it end to end: a fake night where the level miss is handed out stops at once with exit 5, and a real deliver run's `deliver.json` is read by the night's real reader.
  - The swap rule is Colby's s59 rule. Three dead boots in a row start a wait. Swap and free memory are read at once, then every 5 minutes, up to 13 checks over the hour. Each check is written to `night.json` under `swap_waits` before the next sleep.
  - Item 3 needed a fix. A dead boot was already never an alarm and never a miss. But one case was missed. In a boot where the grader's three codes loaded and then no candidate did, deliver exits 3, and the runner called that a played round that missed. Two of those in a row stopped the night with exit 6 before three dead boots could start the wait. That case is now a dead boot.
- **What changed:**
  - `scripts/night.py`:
    - `--swap-limit-gb` and the swap stop before a boot are removed.
    - Swap, free memory and load are still read before each boot, and recorded only.
    - New `wait_out_swap`, with its records `SwapWait` and `SwapCheck`.
    - `dead_boots_in_a_row` is split out of `stop_after`.
    - `read_deliver` has the new dead-boot case.
    - `night.json` gets `swap_waits` and `swap_line_mb`, and loses `swap_limit_mb`.
    - `main` takes a `sleep` argument, so tests can pass a fake.
    - The dry run prints the rule.
    - The docstring says the new rules and exit codes.
  - `scripts/night_report.py`: one line per swap wait.
  - `scripts/deliver.py`: `s58-t20`'s merged change. The docstring and the `--no-controls` help now name both planted misses.
  - Tests:
    - `tests/test_night.py`: swap and dead-boot sections rewritten. New tests for the wait, the level miss and the item 3 case.
    - `tests/test_deliver.py`: `s58-t20`'s tests, plus checks that the night reads deliver's real output. One lint fix in `s58-t20`'s helper.
    - `tests/test_night_report.py`: the wait lines.
- **Evidence:**
  - Affected tests (`scripts.affected_tests --base b1102c0`, then `uv run pytest -n 2` on its seven files): `207 passed, 6 skipped in 87.01s`. The skips need screenshots that exist only in the main checkout.
  - `tests/test_night.py` alone: `100 passed in 1.83s`. The hour-long waits use a fake clock, so nothing really sleeps.
  - Mutation check (break one rule at a time and see whether a test fails): I broke nine rules in `night.py` one at a time with a scratch script. A test failed every time. The nine rules: 10 GB exactly resumes; 13 checks; the reset; the item 3 case; the window; unreadable swap; each check written; the hour counted from the third dead boot; plan finished before the wait.
  - `ruff check` on the six changed files: clean.
  - The dry run's rule line (`night --until 07:30 --dry-run --seed 7`): `swap: read before each boot, never a stop there; after 3 dead boots in a row, read every 5 min for up to 1 h: 10 GB or less resumes the night, still over 10 GB at the hour stops it`
  - task_check: `s59-t1: in scope -- 7 files changed since open commit b1102c0, all declared`
- **Decisions made inside the task:**
  - A level miss that never plays is a dead boot, not a grader alarm. The brief said "a boot that hands out or never plays the planted level miss is a grader alarm". That is deliver's exit 5. The night splits exit 5 by D132 and s58-t59: a check that ran and failed is an alarm, and a check that could not run is the boot's fault. The ground miss already works this way. Changing it would change the grader rule, so I kept the recorded rule.
  - The first swap check is at minute 0, at the end of the third dead boot. Then one check every 5 minutes, with the last at minute 60. That is 13 checks. Checks are timed from the wait's start, so a slow `memory_pressure` read does not push the times later.
  - Exactly 10 GB resumes. Colby's "too high" is over 10 GB.
  - Unreadable swap never resumes the night. After an hour of unreadable swap, the night stops.
  - If the window ends during a wait, the night stops with "time window".
  - Ctrl-C during a wait records the wait as "interrupted" and stops the night with exit 130.
  - A plan that ends on its third dead boot stops as "plan finished" with no wait, because nothing is left to boot.
  - A wait that resumes resets only the dead-boot count. The missed-twice count goes on as before.
  - The new stop keeps exit 4. Exit 3, the old swap stop, is retired, so a 3 can't be mistaken for the new rule.
  - `night.json`'s `stopped` no longer carries the readings taken before a boot. They were there for the swap stop. The wait's checks now hold the swap readings.
  - Before-boot readings now catch only the Mac's own read failures (`OSError`, `ValueError`, subprocess errors). Any other error is a bug, and it stops the night. Before this task, the memory and load reads hid every exception.
  - A round counts as having no judged plays only when every candidate row's verdict is `no run`. A row the judge crashed on still counts as judged.
- **For the record:**
  - D132's swap stop is replaced by Colby's s59 rule (call 1) as built above. `--swap-limit-gb` is gone. A `night.json` from s58 resumes, and its `swap_limit_mb` is dropped.
  - Call 2 is done. `s58-t20` is merged. A handed-out level miss is a grader alarm, and an unplayed one is a dead boot.
  - A dead boot now also covers a deliver boot whose grader passed and none of whose candidates played.
  - `README.md` line 57 still lists "swap use over 5 GB before a boot (`--swap-limit-gb` changes the limit)". It was outside this task's scope. Fix it at the close.
  - **Question for Colby:** sometimes dead boots don't come from memory. For example, the app updates and preflight refuses every boot. Then swap stays under 10 GB, every wait resumes at once, and the night keeps booting dead until the window or the upload cap ends it. A deliver boot that dies after its uploads spends 8 uploads. Under D132 the night stopped after three dead boots. A guard would be a new stop rule. One option is to stop when a second wait comes with no played round since the first. So the guard is your call, not this task's.
- **Friction:** `tests/test_deliver.py` alone took 157 s with two workers on a loaded Mac.
- **Next:** The main session merges this branch. s59-t2 and s59-t3 also edit `scripts/deliver.py` and `scripts/night.py`. Merge notes are in the handback.
