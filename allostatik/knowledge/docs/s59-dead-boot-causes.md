# Why boots die: a census of the saved evidence (s59-t31)

Colby, on morning item 4: "there are various reasons a boot can die it should be determined". This file names the reasons the saved evidence can show, and how often each one happened.

Each claim carries a label. **Measured** means a line in a file says it. **Inferred** means I joined two measured facts. **Guess** means neither.

## What I read

- **138 failed attempts.** Each one left one evidence file, with a `why:` line, the phone's memory report and the phone's own log. 135 files are in `screenshots/device_evidence/` (2026-10-05 to 2026-12-08). 3 are in the s59-t9 worktree's `screenshots/device_evidence/` (2026-12-17). I skipped the two 2026-12-18 files, which belong to the night running now. (Measured.)
- **The s58 nights' `night.json`.** Night 2 (`screenshots/night/20261208-000830/`) has two rounds marked `dead boot`, rounds 1 and 2. Their deliver folders' `frames.json` files point at their evidence files by path. Round 1 played 14 codes twice, which makes 28 failed attempts. Round 2 played 12 codes twice, which makes 24. Those are 28 and 24 of the 138 files: every evidence file between each round's start and end, 52 in all. The `frames.json` I opened names its evidence file by the same file name. They are not counted again. No evidence file falls inside night 1. (Measured.)
- **Render sidecars with a failure.** Only one has failed attempts: the s59-t9 worktree's `rendered_KN6F459ZR3.json`. Its two failed attempts are the evidence files `20261217-012110` and `20261217-012145`, so they are not counted again. (Measured.)

**The attempt table below sums to 138.** The dead-boot table further down sums to 17.

An attempt is one try at loading one course. A boot is one cold start of the emulator, and one boot holds many attempts. A dead boot is a boot in which no attempt worked. The evidence files record failures only, so they cannot tell a dead boot from a boot that recovered. For that I used the run records: `night.json`, the s59-t9 sidecar and report, and the boot table in `scripts/swap_evidence.py`, which cites task reports.

## The attempts, by cause

"The phone's log" is the `logcat` part of the evidence file. "Machine-readable today" names the JSON field where a program could read the cause. Text inside a string field does not count.

| Cause | Count | Boots | The line that shows it (file) | Machine-readable today? |
|---|---|---|---|---|
| **A1. GraviTrax closed itself soon after it started:** 2 to 7 seconds in 18 of 20, once 20 s, once 69 s. The harness then waited 90 s and found the phone's home screen in front. | 20 | 20 | `wm_on_stop_called: [174675372,com.unity3d.player.UnityPlayerActivity,handleRelaunchActivity,1]`, then `Process : Sending signal. PID: 2246 SIG: 9`, sent by the app's own process 2246, then `Process com.ravensburger.gravitrax (pid 2246) has died: fg  TOP` (`20261124-072539.txt`) | Partly. The symptom is a field: `WrongForegroundAppError` in a sidecar's `failed_attempts[].type`, or at the start of `frames.json`'s `error` string. That the app closed itself is only in the phone's log. |
| **A2. GraviTrax crashed as it started.** | 1 | 1 | `Fatal signal 11 (SIGSEGV), code 1 (SEGV_MAPERR) ... pid 2624 (urger.gravitrax)` (`20261022-154223.txt`) | Symptom only, as in A1. The crash is only in the log. |
| **A3. Home screen in front, and the log shows no app death.** | 3 | 2 | `WrongForegroundAppError` in the `why:` line. In two of them the log shows Google's app hanging just before: `ANR in com.google.android.googlequicksearchbox:googleapp` (`20261124-091117.txt`). | Symptom only. The cause is not in the evidence. |
| **B1. The main menu never came, though GraviTrax was in front.** | 4 | 1 | `UiConditionTimeout: timed out after 90.0s (20 polls) waiting for the main_menu screen; com.ravensburger.gravitrax is in front` (`20261102-164355.txt`) | Type yes (`UiConditionTimeout`). Which wait timed out is only in the message text. |
| **C1. The phone did not answer an adb command within its time limit.** By command: 38 `monkey` (launch the app), 31 `am force-stop`, 4 `screencap`, 1 `dumpsys window`. In 22 of the 74, the phone did not answer the evidence capture either, so no log was saved. | 74 | 15 | `adb failed (rc=-1): ... exec-out screencap -p` / `timed out after 30.0 seconds` (`20261208-001036.txt`) | Type yes (`AdbCommandFailedError`). The command, and `rc=-1` meaning a timeout, are only in the message text. |
| **C2. The phone was out of memory and could not start a shell.** | 3 | 3 | `adb failed (rc=126) ... stderr: error: fork failed: Out of memory` (`20261102-162937.txt`) | Only in the message text. |
| **C3. Android's own system process was gone.** Its watchdog had killed it. | 1 | 1 | `stderr: cmd: Can't find service: activity`, and in the log `Watchdog: *** WATCHDOG KILLING SYSTEM PROCESS: Blocked in handler on  on ActivityManager (ActivityManager) for 61s` (`20261208-005608.txt`) | Only in the message text and the log. |
| **C4. adb lost the phone.** | 1 | 1 | `adb failed (rc=1) ... stderr: adb: device offline` (`20261101-205904.txt`) | Only in the message text. |
| **D1. The course did not load. The build tutorial showed instead.** | 13 | 12 | `matches the refused screen 'build_tutorial' (distance 1.841 <= 10.0)` (`20261022-154751.txt`) | Type yes (`RefusedScreenError`). The screen's name is only in the message text. |
| **D2. A loading screen was up when the course should have shown.** | 9 | 9 | `0.650 of the frame is near-white (limit 0.5) -- this looks like a splash or loading screen` (`20261124-070735.txt`) | Type yes (`OracleFrameError`). |
| **D3. The course kept moving and never settled.** | 2 | 2 | `waiting for the course after loaded_track_hex to stop changing (3 consecutive samples within 0.05)` (`20261207-235047.txt`) | Type yes (`UiConditionTimeout`), shared with B1. Only the message text tells them apart. |
| **D4. A screenshot came back cut short.** | 1 | 1 | `screencap returned a truncated PNG -- 574342 bytes, no IEND chunk` (`20261018-111430.txt`) | Type yes (`FrameUnreadableError`). |
| **E1. The harness's own bug.** The s53-t6 script asked for GraviTrax's process before the app was running. | 6 | 1 | `adb failed (rc=1): ... shell pidof com.ravensburger.gravitrax` (`20261130-095821.txt`). The s53-t6 report says: "The first run failed every attempt on my own `pidof` before the app was running." | No type at all. |
| **Total** | **138** | | | |

The counts are measured. A script in this task's scratch folder sorted each `why:` line into a cause and read the log for the app's own start and death lines. A1, A2 and A3 were split by those log lines. The Boots column counts the boots each cause appeared in. One boot can appear on several rows, so that column does not sum to the 53 boots.

## The 17 dead boots on record, by their first failure

The first failure in a boot is the best candidate for its cause. The failures after it are mostly what a broken boot does next.

| First failure | Dead boots | Which ones |
|---|---|---|
| A1, GraviTrax closed itself on its first launch | 11 | s49-t4, s52-t17 boot 1, s52 control after t22, s53-t7, s54-t6 `long`, `two_far` and `two_near`, s55-t8 boot 1, night 2 rounds 1 and 2, s59-t9 try 1 |
| C1, the phone stopped answering | 2 | s52-t17 boot 2 (after the menu came), s59-t9 try 2 (at the first launch, with no log saved) |
| D1, build tutorial instead of the course | 1 | s49-t2 boot 2 (its retry then timed out) |
| B1, the main menu never came | 1 | s49-t3 |
| D2, a loading screen | 1 | s52-t19 control |
| A3, home screen in front with no app death in the log | 1 | s53-t2 run 1 |
| **Total** | **17** | |

How the 17 were found. 13 come from `swap_evidence.py`'s boots marked `DEAD`. 2 are the `dead boot` rounds in `night.json`. 2 are s59-t9's tries, from its sidecar (`exit_code` 3) and its report ("the launch timed out again"). Each was matched to an evidence boot by the phone's start time, which is the evidence file's time minus the phone's `Uptime`, or else the time of the low-memory service's start line in the log. (Measured.)

What the 11 A1 boots have in common:

- **The app closing itself follows a relaunch.** I checked the 21 files where the app's own `SIG: 9` falls inside the failing attempt (the 20 A1 rows and one D4). All 21 show `UnityPlayerActivity,handleRelaunchActivity` in the app's own lines just before it. Across the 135 main files, that relaunch line appears in 62, and each of the 62 comes from a boot where the app then died this way. (Measured.) Android relaunches a screen when the display's settings change. The home screen is relaunched in the same second (`NexusLauncherActivity,handleRelaunchActivity` in `20261124-072539.txt`). So the likely story: something changes the display just after boot, and GraviTrax answers by quitting. (Inferred.) Why the display changes is not in the evidence. A guess: the switch to landscape.
- **The same death happens in boots that recover.** `swap_evidence.py` lists four boots with the same A1 death as `RETRY`: the next launch in the same boot worked (s50-t3, s52-t19 basin, s52-t21, s54-t6 probe). So A1 alone does not kill a boot. (Measured.)
- **What decides it is what comes next.** In 8 of the 11 dead boots, the phone then stopped answering adb (C1). In 7 of those 8 the first timeout was the next `monkey` launch; in night 2 round 1 it was a `screencap` during the menu wait. In 2 (s52-t17 boot 1, s52 control after t22), the boot has one evidence file and no second launch: no retry was made. `swap_evidence.py` notes `render_course --fresh` made one launch per boot until s53-t1. In s53-t7, the retry found the home screen with no death in the log (A3). (Measured.)
- **Swap did not separate them on the night where it was read.** Night 2's two dead rounds read 5,758.69 and 7,275.69 MB of swap before their boots. Its other five rounds (four played, one grader alarm) read 5,546.44 to 6,859.69 MB. (Measured, `night.json`. Five against two is too few to rule swap out.) In night 2 round 1, the phone's own memory was short at the first launch: `lowmemorykiller: Kill 'com.android.traceur' ... reason: low watermark is breached and swap is low`, two seconds before GraviTrax died, and later `reason: device is not responding` (`20261208-001355.txt`). (Measured. That the phone's memory caused the death is a guess.)

## Failures whose cause the evidence cannot tell

- **A3, 3 attempts.** The home screen was in front and the log shows no app death. Nothing saved says how the home screen got there. What is missing is a screenshot and the phone's activity list (`dumpsys activity activities`) at the moment the menu wait gave up.
- **C1 with no log, 22 attempts.** The phone did not answer the evidence capture either, so these files hold only the `why:` line. Their boot can still be found, because another file from the same boot has a log (inferred for 21 of them, by time). What is missing is anything from the phone itself. The emulator's own log (`/tmp/emulator.log`) would still be readable on the Mac, but it is not saved.
- **D2, 9 attempts.** The screenshot showed a loading screen. Nothing says whether the course was slow or would never have loaded. What is missing is a second screenshot some seconds later.
- **Every C1 says the phone was slow, not why.** The logs around them show apps hanging (`ANR in system` in night 2 round 1) and, once, the system process killed by its watchdog (C3). Whether the Mac starved the emulator or the phone starved itself, the evidence cannot say. A guess: both happen.

Four gaps that cost time in this census:

1. **No evidence file names its boot.** I worked out the boot from the phone's `Uptime` or the low-memory service's start line. 23 files had neither: 22 were placed by time, and 1 only with the s59-t9 report. (Measured.)
2. **The `why:` line drops the error's notes.** For `WrongForegroundAppError`, the note "main-menu wait: timed out after 90.0s ... last frame saved: ..." is in the s59-t9 sidecar but not in the evidence file. `deliver` and `render_course` write the bare error (`scripts/deliver.py` line 519, `scripts/render_course.py` line 588). (Measured.)
3. **A success leaves no evidence file,** so a dead boot can only be told from a recovered one with the run's own record. For 13 of the 17 dead boots, that record is a task report in prose. (Measured.)
4. **adb's fields are flattened into one string.** `AdbCommandFailedError` holds the command, the return code and stderr separately (`traxgen/android.py` line 368), but every record saves them as one message. (Measured.)

## What a cause field in night.json would need

A dead-boot round would carry `cause`, picked from a fixed list: the A to E causes above, plus `unknown`. It would be read from the boot's first failed attempt, not its last, along with that attempt's evidence path and the boot's start time. To fill it, a reader needs the evidence file to name its boot and to keep the error's type, adb command, return code, stderr and notes as separate fields. It also needs to search the phone's log for three lines: the relaunch-then-`SIG: 9` pair (A1), `Fatal signal` from GraviTrax's process (A2) and `WATCHDOG KILLING SYSTEM PROCESS` (C3). All three are plain-text matches that this census already made.
