# s58-t53 — the night runner plays measurement boards too

**Status:** DONE

**In one paragraph:** A night plan can now hold probe rounds beside deliver rounds. A probe round plays share codes with `probe_finish_frames --link` in one boot, then runs its judge. It uploads nothing, so the upload cap never stops it. It still boots, so the swap, dead-boot and window rules apply to it. A probe boot where nothing loads is a dead boot. A judge that exits non-zero is recorded and stops nothing. Tested offline with fakes; no renders. One gap is left outside this task's scope: `night_report` crashes on a night that holds a probe round.

## Open (written before the work)

- **Goal:** A night plan can hold probe rounds (play a list of share codes with `probe_finish_frames`, then run a named judge) beside deliver rounds, under the same stop rules, so an unattended night can measure the edges of a rule between hand-out rounds (the s55 loop proposal's first optimisation target).
- **Scope:** `scripts/night.py`, `tests/test_night.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* a plan round may be `{"name": ..., "probe": [codes], "runs": N, "judge": "scripts.probe_x --judge", "declared": "..."}`; the runner plays it in one boot, runs the judge, records exit codes, the judge's output path, and the boot's memory readings.
  2. *True after:* a fake night with one deliver round and one probe round runs both, applies the swap, dead-boot and window rules to the probe round, and writes both to `night.json`.
  3. *Miss cases:* a probe round's uploads counted against the cap though it uploads nothing; a probe boot that dies not counted as a dead boot; a judge failure read as a grader alarm.
  4. *Reads:* `tests/test_night.py`, `scripts/probe_finish_frames.py`'s exit codes.
  5. *Check:* tests cover the mixed plan, a dead probe boot, a failing judge, and old plans still loading.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I read D132, `night.py`, its tests, `probe_finish_frames.py` and `probe_rail_limit.py --judge`. I gave the runner two round types, one each: a deliver round and a probe round. Every rule and record now goes through those two types. The 59 old `test_night` tests and the 9 `test_night_report` tests passed on the new shape before I added any. Then I added 26 tests for probe rounds and checked two of them against broken code (below).
- **What changed:**
  - `scripts/night.py`. A round is a `DeliverRound` or a `ProbeRound`. A plan entry with a `probe` key is a probe round; every other entry is a deliver round, so old plans and old night.json files load as before. A probe round has `probe` (share codes), `runs` (default 1), `judge` (optional) and `declared` (required, #53). The runner plays it with `probe_finish_frames --link --runs N CODES`. The probe's progress goes to `round_NN.log`, and the results it prints go to `round_NN_probe.json`. If any play loaded, the judge runs, with its output in `round_NN_judge.txt`. The round's record in night.json holds the codes, the frame folders, how many plays loaded, the judge's exit code and output path, and the swap and memory read before its boot. A deliver round's record is unchanged.
  - The rules for probe rounds. Uploads: always 0, so the cap never stops one. Swap: read before its boot, like any round. Window: the time estimate is the same model, 120 s plus 60 s a play, with plays = codes x runs. Dead boot: the probe printed no results, or none of its plays loaded; it counts toward three in a row with deliver's dead boots. Judge: a non-zero exit is recorded and stops nothing. A probe round is never judged on its outcome, so it never counts toward "missed twice".
  - `--dry-run` prints a probe round as its codes, runs, judge, declared outcome, plays and "no uploads", with the time from its plays.
  - `tests/test_night.py`: `FakeProbe`, `FakeJudge`, and 26 tests: the mixed night, the full cap letting a probe round run, dead probe boots (no results; nothing loaded), some plays loaded, a failing judge twice, no judge, probe rounds not judged, swap before a probe boot, the window by plays, the dry run, a crash mid-probe and resume, an old plan entry, 13 refused probe entries, and `run_module` splitting stdout from the log with a real subprocess.
- **Example plan, both round types:**

  ```json
  [
    {"name": "cover", "args": ["--cover", "--count", "4", "--candidates", "8"],
     "min_handed_out": 4},
    {"name": "rail-edge", "probe": ["ABCDE12345", "FGHIJ67890"], "runs": 2,
     "judge": "scripts.probe_rail_limit --judge",
     "declared": "(2, 36) not drawn, (3, 29) drawn"},
    {"name": "rails", "args": ["--rails", "--max-rails", "2", "--count", "4", "--candidates", "8"],
     "min_handed_out": 4}
  ]
  ```

  Its real `--dry-run` (the codes are placeholders):

  ```
  round 1 cover at 01:00: deliver --cover --count 4 --candidates 8; declared min_handed_out 4; up to 8 uploads; ~12 min
  round 2 rail-edge at 01:12: probe ABCDE12345 FGHIJ67890 x2, then scripts.probe_rail_limit --judge; declared '(2, 36) not drawn, (3, 29) drawn'; 4 plays, no uploads; ~6 min
  round 3 rails at 01:18: deliver --rails --max-rails 2 --count 4 --candidates 8; declared min_handed_out 4; up to 8 uploads; ~12 min
  3 round(s) fit by estimate before 2026-12-08 06:30 (3 in the plan, run once); up to 16 of 750 uploads; swap is read before each boot, limit 5 GB
  ```
- **Evidence:**
  - `uv run python -m scripts.affected_tests --base 310381c --run`: 100 passed in 1.28 s (`test_night`, `test_night_report`, `test_palette_survey`). `test_night` alone: 85 passed (59 before).
  - Broken code, caught: a probe round counting 1 upload failed 2 tests; a probe boot with nothing loaded read as played failed 1.
  - `ruff check` on both files: clean. `mypy scripts/night.py`: clean (2 errors before, both fixed in passing).
  - `night_report` on a night holding a probe round, run from a scratch script: `KeyError: 'min_handed_out'`.
  - `uv run python -m scripts.task_check s58-t53`: `s58-t53: in scope -- 3 files changed since open commit 310381c, all declared`
- **Decisions made inside the task:**
  - A probe round always loads by link (D094). The plan cannot choose typed loads.
  - `declared` is required on a probe round. #53 asks every live run to declare its outcome first.
  - The judge must be a module under `scripts/`, and may not pass `--upload`. A judge that uploads would put codes past the cap uncounted.
  - The judge runs only when at least one play loaded. Otherwise it would read the previous run's frames as tonight's.
  - A judge's failure stops nothing. Its frames are on disk, so a person can run it again in the morning.
  - A probe round with some plays loaded counts as played, not as a dead boot. Only "nothing loaded" is a dead boot.
  - The probe's stdout is read as JSON whole. Today it prints nothing else there. If it ever does, a good round reads as a dead boot, which is the safe direction.
  - The time model is deliver's, by plays. A probe round has no search, so this rounds up.
- **For the record:**
  - `scripts.night` runs probe rounds: a plan entry with `probe`, `runs`, `judge`, `declared` (s58-t53). They upload nothing; swap, dead boots and the window apply; a judge's failure stops nothing.
  - `scripts.night_report` crashes on a night that holds a probe round (`KeyError: 'min_handed_out'`; it also reads `r["folder"]` on every round). Measured with a scratch run, not on a real night.
- **Friction:** None worth recording.
- **Next:**
  1. `night_report`: branch on `"probe" in r` in `round_line` and `build`, skip `read_folder` for probe rounds, and print loaded plays, the judge's exit and output path. About 10 lines plus a test. This must land before the first night with a probe round, or its morning report fails.
  2. First live use: a plan with one probe round of boards already uploaded, under `--dry-run` first.
