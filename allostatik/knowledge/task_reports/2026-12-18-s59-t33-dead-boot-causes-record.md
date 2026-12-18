# s59-t33 — each dead boot records its cause, and the night's rule depends on it (morning item 4)

**Status:** DONE

**In one paragraph:** A dead boot now names its cause. `scripts/boot_cause.py` gives one failed attempt a cause from s59-t31's fixed list (A1 to E1, plus `unknown`), from the error's type and fields and the phone's log. Run over the census's 138 evidence files, it matches s59-t31's table on 137 of them. The one difference is a timeout whose log shows Android's watchdog killing the system process; the census called it C1, the classifier calls it C3, and both are whole-boot causes. Each evidence file now names when its boot started and keeps the error's fields on their own lines. deliver and the probe keep every failed try, the first included, with those fields. The night stores each dead boot's cause and evidence path. A deliver round whose control played and passed, but whose planted check would not load for a one-course reason (D1 to D3) while candidates still played, is a new outcome, `check not loaded`. It hands nothing out and ends a run of dead boots. Two in a row stop the night with exit 7, naming the code and the screen. Whole-boot causes, and causes no record can tell, stay dead boots and feed the swap wait as before.

## Open (written before the work)

- **Goal:** Carry out Colby's yes to morning item 4: (1) every failed attempt's evidence names its boot and keeps the error's type, adb command, return code, stderr and notes as fields; (2) the night gives every dead-boot round a `cause` from a fixed list, read from the boot's first failure (s59-t31's causes A1-E1 plus `unknown`); (3) whole-boot causes stay dead boots and feed the swap rule; a planted check that won't load while the control played is a new outcome, not a dead boot, and two in a row stop the night naming the course and the screen.
- **Scope:** `scripts/boot_cause.py`, `tests/test_boot_cause.py`, `scripts/emulator.py`, `tests/test_emulator.py`, `tests/test_emulator_session.py`, `scripts/render_course.py`, `tests/test_render_course_script.py`, `scripts/probe_finish_frames.py`, `tests/test_probe_finish_frames.py`, `scripts/deliver.py`, `tests/test_deliver.py`, `scripts/night.py`, `tests/test_night.py`, `scripts/night_report.py`, `tests/test_night_report.py`, `README.md`
- **Budget:** 150 minutes; no renders, no adb, no uploads (the emulator is in use); tests with `-n 1`.
- **Done check:**
  1. *Step:* a `boot_cause` module classifies one failure from its structured fields and the phone's log (the three plain-text matches s59-t31 names: relaunch-then-SIG 9, `Fatal signal` from GraviTrax, `WATCHDOG KILLING SYSTEM PROCESS`); evidence files carry a header with the boot's start stamp and the error's fields; deliver/render_course/probe records keep those fields; night.py reads the first failure of a dead boot, stores `cause` in night.json, and applies the rule by cause; night_report prints it.
  2. *True after:* the classifier, run over the 138 saved evidence files, reproduces s59-t31's table (counts per cause); a round whose control played but whose planted level miss raised a refused screen is the new outcome, not DEAD_BOOT, and does not count toward the three-dead-boots swap rule; two such rounds in a row stop the night with a stop reason naming the code and the screen; a night.json without `cause` (s58's) still reads.
  3. *Miss cases:* a cause read from the boot's last failure instead of its first; an old evidence file without the header breaks the classifier; the new outcome lets a round hand out courses (it must not: the grader didn't fully run); a whole-boot failure misread as the new outcome, so the swap rule never fires; `grader_alarm` changes for a check that did run.
  4. *Reads:* s59-t31's doc `allostatik/knowledge/docs/s59-dead-boot-causes.md` (causes, signals, the four gaps, 'what a cause field would need'); `scripts/night.py` (`read_deliver`, `read_probe`, `grader_alarm`, `dead_boots_in_a_row`, `dead_boots_stop`, `Outcome`, `Stop`); `scripts/emulator.py` `save_device_evidence`; `traxgen/android.py`'s error classes; Colby's words in `s59-colby-calls.md`, morning answers 4.
  5. *Check:* affected tests pass with `-n 1`; the classifier's table over the 138 files quoted beside s59-t31's; a fresh reviewer runs on the night.py diff before merge.

## Close

- **What happened:** Four steps, each green before the next. (a) `scripts/boot_cause.py`: the `Cause` list, `error_fields`, the classifier, the evidence header's writer and reader, and a command line that prints a cause per evidence file. I ran it over the census's 138 files and diffed its per-file causes against s59-t31's scratch census output. (b) `save_device_evidence` writes the header; deliver and the probe share one two-tries loop that keeps every failed try; render_course's sidecar uses the same fields. (c) `night.py` reads a dead boot's first failure, stores `cause` and `evidence`, and adds the `check not loaded` outcome and its stop. (d) `night_report.py` prints both. No render, no adb, no upload; the live night was not touched.
- **What changed:** `scripts/boot_cause.py` and `tests/test_boot_cause.py` (new); `scripts/emulator.py`, `scripts/deliver.py`, `scripts/probe_finish_frames.py`, `scripts/render_course.py`, `scripts/night.py`, `scripts/night_report.py`, `README.md`; tests `test_emulator_session.py`, `test_deliver.py`, `test_probe_finish_frames.py`, `test_render_course_script.py`, `test_night.py`, `test_night_report.py`.
- **Evidence:**
  - The two tables. s59-t31's attempt table against `uv run python -m scripts.boot_cause screenshots/device_evidence .claude/worktrees/s59-t9/screenshots/device_evidence --skip 20261218`:

    | Cause | s59-t31 census | classifier |
    |---|---|---|
    | A1 app closed itself after a relaunch | 20 | 20 |
    | A2 app crashed | 1 | 1 |
    | A3 home screen in front, no app death in the log | 3 | 3 |
    | B1 main menu never came | 4 | 4 |
    | C1 phone did not answer adb in time | 74 | **73** |
    | C2 phone out of memory | 3 | 3 |
    | C3 Android's system process killed | 1 | **2** |
    | C4 adb lost the phone | 1 | 1 |
    | D1 a refused screen instead of the course | 13 | 13 |
    | D2 a loading screen instead of the course | 9 | 9 |
    | D3 course never settled | 2 | 2 |
    | D4 truncated screenshot | 1 | 1 |
    | E1 harness bug | 6 | 6 |
    | Total | 138 | 138 |

    The classifier's own output, verbatim:

    ```
      20  A1 app closed itself after a relaunch  (boot)
       1  A2 app crashed  (boot)
       3  A3 home screen in front, no app death in the log  (boot)
       4  B1 main menu never came  (boot)
      73  C1 phone did not answer adb in time  (boot)
       3  C2 phone out of memory  (boot)
       2  C3 Android's system process killed  (boot)
       1  C4 adb lost the phone  (boot)
      13  D1 a refused screen instead of the course  (one course)
       9  D2 a loading screen instead of the course  (one course)
       2  D3 course never settled  (one course)
       1  D4 truncated screenshot  (boot)
       6  E1 harness bug  (boot)
     138  total, 138 files
    ```

  - The one difference, file by file (measured, a per-file diff of both outputs): `20261208-005534.txt`. Its `why:` is an `am force-stop` that timed out (`rc=-1`), so the census called it C1. Its log has `Watchdog: *** WATCHDOG KILLING SYSTEM PROCESS: Blocked in handler on ActivityManager ... for 61s` at 00:55:35, one second after the file's stamp. The system process had been blocked since about 00:54:34, so the phone could not answer the force-stop. The classifier reads that watchdog line, as the done check names it, and calls it C3. The census's other C3 file, `20261208-005608.txt`, is the next attempt in the same boot. Both causes are whole-boot, so no night decision differs. Not tuned: the watchdog rule is the census's own signal line.
  - On s58 night 2's two dead rounds, the new `read_deliver` says C1 where the census says A1 (measured, read-only). Those records kept only each code's last try, so the first try's A1 is not in them. That is the gap this task closes for new records.
  - `s59-t33: in scope -- 16 files changed since open commit 1a6aa78, all declared`
  - Affected tests (`affected_tests --base 1a6aa78`, 26 files, `-n 1`): `824 passed in 135.05s`.
  - `ruff check` on the 14 changed Python files: all checks passed.
  - Seven mutants, each breaking one new rule (the one-course check, the candidate-played check, the outcome in BOOTED, first try vs last, the watchdog line, the relaunch requirement, deliver's play order): 7 killed.
  - `scripts.night --until 06:30 --dry-run` runs; `scripts.night_report` reads s58's night 2 unchanged.
- **Decisions made inside the task:**
  - A1-A3 read the app's newest process (the last `Start proc` line), not a time window, so a cause is a function of one file. It agrees with the census's window on all 24 A rows. In `20261130-102905.txt` the retry's process never died, so A3.
  - A1 needs the relaunch line from that process before its own `SIG: 9`, the census's pair. A self-kill without the relaunch falls to A3. No file differs.
  - D1 is any refused screen: the build tutorial, the load-track dialog, track not found. All three are one course not loading. The census's 13 are all the build tutorial.
  - One course is D1 to D3 only. D4, E1 and unknown are whole-boot, which keeps today's behaviour for them.
  - E1 also takes any Python built-in exception outside OSError's family (a harness bug). C4 also takes adb's `device '...' not found`. Neither changes a file's cause.
  - The boot's start is the `qemu-system` process's start time, read on the Mac with `ps -o lstart=`. It still works when the phone stops answering adb, and no caller has to pass it. It is null unless exactly one qemu runs. The format was read from the live night's qemu: `Fri Dec 18 12:35:04 2026`.
  - The header sits under `why:`: `boot_started: <JSON>`, then `error_<key>: <JSON>`, one field a line. `why:` is still the second line, and its later lines are always indented, so census.py-style readers still work and no header line reads as part of it.
  - One error-to-fields function, `boot_cause.error_fields`, serves the header, deliver, the probe and render_course's sidecar. render_course's `_error_record` is deleted. The sidecar's `failed_attempts` gain `command`, `returncode`, `stderr` and `found`, with no `SIDECAR_VERSION` bump.
  - One two-tries loop, `probe_finish_frames.two_tries`, for deliver and the probe. The record's top-level `error`, `notes` and `evidence` stay for old readers. `scripts/finish_record.py` keeps its own loop (out of scope), and its call still works.
  - `check not loaded` needs: the control played with no problems, every planted check that played passed, every try of each check that did not play had a one-course cause, and a candidate played. The last condition is mine: s59-t1 already calls a round with no candidate played a dead boot, and without it a boot that died after its control would be blamed on one course.
  - `check not loaded` counts as a boot, so it ends a run of dead boots. It is not a played round for the second-wait guard.
  - Two in a row counts among rounds that booted, as the dead-boot count does. A resume restarts it, as it does the other after-round rules.
  - A dead boot whose records hold no failure is `unknown`. The round log's `device evidence saved:` line is not read.
  - The new stop's exit code is 7.
- **For the record:**
  - decisions: morning item 4's mechanism. Each dead boot's `cause` comes from `boot_cause.Cause` (s59-t31's A1-E1 plus `unknown`), read from the boot's first failed try. D1-D3 are one-course, and everything else, `unknown` included, is whole-boot. `check not loaded` is a new outcome, two in a row stop the night with exit 7, and whole-boot causes keep the swap wait and the second-wait guard. Colby's words are in `s59-colby-calls.md`, morning answer 4.
  - observations, on t31's A1 candidate: tonight's night (2026-12-18, outside the census) has 5 evidence files so far, 4 A1 and 1 D3 (measured, `boot_cause --each`, read-only).
  - observations: old deliver and probe records keep only a code's last try, so their first failure is lost. On s58 night 2 that turns the census's A1 into C1. New records keep every try.
  - environment.md, tools: `uv run python -m scripts.boot_cause [PATHS] [--skip PREFIX] [--each]` gives a cause per evidence file, about 3 s for 138 files. Evidence files now carry `boot_started:` and `error_*:` lines under `why:`.
  - plan item 20: night.json rounds carry `cause` and `evidence`, and night_report prints them.
- **Friction:** The brief says agent shells refuse compound commands and heredocs that write and run. In this worktree, two heredoc appends to test files ran, as did one in-place Python edit. I used Write and Edit for everything else. The done check's last item, "a fresh reviewer runs on the night.py diff before merge", belongs to the session, not to this task.
- **Next:** A fresh reviewer on `scripts/night.py`'s diff, and on `checks_not_loaded` first, before merge on Colby's yes. Then the last clause of morning item 4: test waiting for the screen to settle before the first launch.
