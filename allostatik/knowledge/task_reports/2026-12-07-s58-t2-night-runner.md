# s58-t2 — night runner: deliver rounds under D132's stop rules

**Status:** DONE

**In one paragraph:** `scripts/night.py` runs `deliver` rounds back to back and stops the night by itself on every D132 rule. Each rule has a test against a fake deliver. Deleting each rule's code once made a test fail: 11 of 11 mutations caught. `deliver` now writes `uploads.json` as it uploads, takes `--out`, and records each grader check's problems. That lets the runner count uploads from deliver's own record and tell a dead boot from a grader alarm. No render, no upload, no device.

## Open (written before the work)
- **Goal:** One command runs `deliver` rounds back to back through the night and applies D132's stop rules by itself.
- **Scope:** `scripts/night.py`, `tests/test_night.py`; `scripts/deliver.py` and `tests/test_deliver.py` only for additive output the runner needs (never the hand-out rule).
- **Budget:** 90 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* write `scripts/night.py`: rounds run `deliver` as a subprocess with settings from a schedule (cover, plain, rails, levels, with-climb, random sub-palettes); before each round it checks swap; it counts uploads across rounds; it writes `screenshots/night/<stamp>/night.json` after every round.
  2. *True after:* each D132 stop rule ends the night with its reason in `night.json`: the time window, 750 uploads, three dead boots in a row, swap over 5 GB before a boot, a grader alarm (deliver exit 5), a round missing its declared outcome twice running.
  3. *Miss cases:* a rule that is documented but untested; `night.json` written only at the end, so a crash loses the night; the upload count guessed rather than read from deliver's own manifest; a dead boot read as a grader alarm or the reverse.
  4. *Reads:* `tests/test_night.py`, run against a fake deliver; `scripts/deliver.py`'s exit codes and manifest fields.
  5. *Check:* each stop rule has a test that fails when that rule's code is deleted (shown by deleting it once), and `--dry-run` prints the round schedule.
- **Outcomes declared before any live run:** none, because there is no live run in this task.

## Close

- **What happened:**
  - Reading `deliver.py` showed two gaps the runner could not work around. A dead boot shows two ways. If the emulator session fails, deliver crashes with exit 1, after every upload and before `played.json`, so no manifest says what it uploaded. If the boot is up but nothing loads, the control "never loaded" and deliver exits 5, the same code as a real grader alarm. So deliver gained three small outputs (below). The hand-out rule and the grader are untouched.
  - Built the runner around pure stop checks: `stop_before` (window, upload cap, swap) and `stop_after` (grader alarm, dead boots, missed twice). The loop only calls them and writes `night.json`.
  - First mutation run: 10 of 11 caught. Deleting the after-round write survived, because the next round's start write saved the same data. A crash *between* rounds would still have lost the finished round's exit code. Added a test for that moment; second run 11 of 11.
- **What changed:**
  - `scripts/night.py` (new): the night runner. `--until HH:MM` (required), `--plan FILE`, `--repeat`, `--seed`, `--resume DIR`, `--dry-run`.
  - `tests/test_night.py` (new): 48 tests, with a fake deliver, a fake clock and a fake swap reader.
  - `scripts/deliver.py`: `uploads.json`, rewritten after every upload (`{"candidates": N, "uploaded": [...]}`); `--out DIR` for the run's folder; `problems` beside each grader check in `deliver.json`; the parser moved into `build_parser()` with no change in behaviour, so the runner checks each round's flags before the night starts.
  - `tests/test_deliver.py`: 2 tests for the new outputs.
- **Evidence:**
  - `uv run pytest tests/test_night.py -n 0 -q`: 48 passed in 0.50s.
  - `uv run pytest tests/test_deliver.py -n 0 -q`: 37 passed in 77.48s.
  - Full suite, `uv run pytest -q -n 3`: 1968 passed in 239.32s.
  - Mutation battery (`scripts.mutation_battery`, spec kept out of the repo, `-- tests/test_night.py -n 0`): control caught; each of the six stop rules deleted, caught; dead boot read as alarm, caught; alarm read as dead boot, caught; uploads guessed from candidates, caught; after-round write removed, caught; tonight's pace ignored, caught. 11 of 11.
  - `uv run python -m scripts.night --until 06:30 --dry-run --seed 1`: 42 rounds fit before 06:30, up to 280 of 750 uploads, and the last line is the command to run.
  - `read_swap_mb()` on this Mac: `used = 3109.31M` read as 3109.31.
  - task_check: `s58-t2: in scope -- 5 files changed since open commit 127e39d, all declared`
- **Decisions made inside the task:**
  - A **dead boot** is a round whose boot could not run its grader: deliver died after all its uploads and before `played.json`, or exited 5 where no grader check ran (the control never loaded, the planted miss never played). It is never a grader alarm. It neither meets nor misses its declared outcome.
  - A **grader alarm** is exit 5 where a check ran and failed: the control loaded and rendered wrong, or the planted miss played and was not rejected (or its judge raised). A `deliver.json` without per-check problems counts as an alarm, because unsure should stop the night.
  - **Missed twice running** means the last two judged rounds both missed. Dead boots, no-route rounds and interruptions are not judged. A deliver failure outside its boot (a crash before booting, an uploader failure) counts as a miss, so a repeating bug stops the night after two rounds.
  - **Upload cap:** a round starts only if its candidates fit under 750 with tonight's uploads. So the night never passes the cap.
  - **Swap:** over 5120 MiB (sysctl reports MiB) stops before the boot. A swap reading that fails also stops the night.
  - **Time:** a round is estimated at 120 s plus 60 s per play (its candidates and the grader's two), raised to tonight's slowest pace. The model comes from s55's 16 deliver folders on disk: about 46 s per candidate plus 78 s, worst 471 s for 8. Those runs had no grader plays and their clocks start after the search, so the model rounds up.
  - **Plans:** a plan file runs once, so finishing it is a limits night's finish line. `--repeat` cycles it. The default rotation repeats. `--until` is required, since every night has a window.
  - **Resume:** uploads and the window carry over. The dead-boot and missed counts restart, because a resume means someone decided to go on. A round the runner died in is recorded from its folder as it stands.
  - **Default rotation:** cover, plain, rails (up to 2), levels at 8 candidates with 4 declared; with-climb at 4 with 2; a random palette at 4 with 1. The declared numbers are guesses at half the candidates. The main session should set its own in a plan.
  - **Random palettes:** the launch pad, one or both goals, one to four middle kinds at 1 to 6 each, stackers whole. Seeded by the night's seed and the round number, so a resume draws the same palette.
  - **Exit codes:** 0 window, cap or plan finished; 3 swap; 4 dead boots; 5 grader alarm; 6 missed twice; 130 interrupted; 2 usage.
- **For the record:**
  - `environment.md`, s58 tools: `caffeinate -di uv run python -m scripts.night --until HH:MM [--plan FILE [--repeat]]` runs a night; add `--dry-run` first to see the schedule and the command. `--resume screenshots/night/<stamp>` carries on. Its record is `screenshots/night/<stamp>/night.json`, with each round's log beside it; deliver folders stay under `screenshots/deliver/`.
  - `environment.md`: deliver writes `uploads.json` per upload and takes `--out DIR`.
  - `decisions.md` (Colby's call whether it earns a row): how the runner reads D132. A dead boot includes an exit 5 where no grader check ran, and is never a grader alarm. "Missed twice running" counts judged rounds only.
  - `plan.md` item 20: the runner exists; what is left is one live night under it and its token use.
- **Friction:** none new. The worktree's refusal of compound commands is already in `environment.md`.
- **Next:** one live night: the dry run first, then the printed `caffeinate -di` command from the main checkout. Not exercised live here: `run_deliver`'s subprocess. A Ctrl-C lets `subprocess.run` kill deliver 0.25 s after the interrupt, which can cut deliver's emulator teardown short; the close's `scripts.emulator kill` covers that.
