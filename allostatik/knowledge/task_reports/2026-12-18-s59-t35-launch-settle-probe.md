# s59-t35 — why GraviTrax closes itself after a relaunch, and a probe that tests waiting for the screen to settle (morning item 4, part 3)

**Status:** DONE

**In one paragraph:** The change before every A1 relaunch is not the switch to landscape. It is an asset-path configuration change (`Config changes=80000000`). It follows the emulator's own post-boot commands that turn on its Pixel 6 overlays (`cmd overlay enable-exclusive ... emulation.pixel_6`). If GraviTrax's screen has started when that change lands, Android relaunches it and the app kills itself. If the change lands first, nothing happens. That held in 23 of 23 boots and 29 of 29 boots, by the probe's own census over the 140 saved evidence files. The landscape switch shows up in clean boots too (27 of 30), and GraviTrax's manifest says it handles that change itself. The settle condition is to wait until the phone's log shows that change after the first overlay request, then launch. On the evidence that costs about 2 s median, once 66.5 s. `scripts/probe_launch_settle.py` tests it over K cold boots per arm. Its counting is tested offline on real log lines, and its verdict prints one of five outcomes the doc declared before any run. Nothing ran live, and the harness is unchanged.

## Open (written before the work)

- **Goal:** s59-t31 found 11 of 17 dead boots began with GraviTrax closing itself 2 to 7 s after launch, always right after Android relaunched its activity (`UnityPlayerActivity,handleRelaunchActivity`), with the home screen relaunched in the same second. Find from the saved phone logs what configuration changed at that moment, write the settle condition that would wait it out before launching, and build a probe script that runs K cold boots per arm (launch as today vs launch after the settle) and counts, per boot, the relaunch and the app's self-close from the phone's log. Colby approved testing this fix (morning answers, 4). No live run in this task.
- **Scope:** `scripts/probe_launch_settle.py`, `tests/test_probe_launch_settle.py`, `allostatik/knowledge/docs/s59-launch-settle.md`
- **Budget:** 120 minutes; read-only on the device side: no renders, no adb, no emulator (a night is running); tests with `-n 1`.
- **Done check:**
  1. *Step:* grep the evidence logs around each A1 relaunch for the configuration change (e.g. `Config changes=`, `Configuration changed`, `updateGlobalConfigurationLocked`, orientation, density, uiMode lines); name it with quoted lines and counts; define a settle predicate the phone can be polled for; build the probe script with injected adb/boot functions so its counting is tested offline; write the doc.
  2. *True after:* the doc names the configuration change seen before each A1 relaunch (or says it varies, with counts), and the settle condition, labelled measured / inferred / guess; the probe script's per-boot counting is tested on saved logs (an A1 boot counts a relaunch and a self-close; a clean boot counts neither); its dry run prints the plan and the time (about 1.5 min per boot).
  3. *Miss cases:* a settle that is just a fixed sleep with no reason; counting from timing instead of log lines; the probe changing the harness (`scripts/emulator.py`, `traxgen/android.py`) before anything is measured; rotating the emulator by hand (environment.md: rotating mid-session breaks the graphics stack).
  4. *Reads:* s59-t31's doc `allostatik/knowledge/docs/s59-dead-boot-causes.md`; `screenshots/device_evidence/*.txt` logcat sections; `scripts/emulator.py` (boot, session, launch); `traxgen/android.py` (launch, `wait_for_main_menu`); environment.md's rotation gotchas.
  5. *Check:* affected tests pass with `-n 1`; the doc's table of configuration changes before A1 relaunches with counts; the probe's dry-run line quoted.

## Close

- **What happened:**
  1. Read one A1 boot (`20261124-072539.txt`) line by line from boot to death. The phone logs every adb shell request. After the harness's boot checks, the emulator sends `settings put system accelerometer_rotation 1`, `cmd overlay list`, 12 `cmd overlay enable-exclusive --category com.android.{internal,systemui}.emulation.pixel_6` requests, and a multidisplay broadcast. The harness has none of these (grep of `traxgen/` and `scripts/`), and the AVD is `hw.device.name=pixel_6`. The harness's `monkey` request landed in the middle of that burst. GraviTrax's screen started at 07:24:07.086. `Config changes=80000000` landed at 07:24:07.228, then `wm_relaunch_resume_activity: [...UnityPlayerActivity,80000000]`, then the app's own `SIG: 9`.
  2. Scanned all 140 evidence files (scratch scripts under `/private/tmp/claude-501/s/526551741206/scratchpad/t35-*.py`). Every boot has two asset-path changes: one during boot, and one after the overlay requests. 25 boots relaunched and 30 did not. The sign of (change time minus the screen's `wm_restart_activity`) splits them with no exception. Line order and log timestamps agree in all 55 (the guest clock steps near boot, so the code orders by line).
  3. Tabulated changes in one window (screen start to relaunch, against screen start plus 10 s): asset paths 25/25 against 0/30; landscape (`20000480`) 19/25 against 27/30; SIM codes (`3`) 1/25 against 0/30. Every relaunch line's mask has the asset-path bit (24 `80000000`, 1 `80000400`).
  4. Read GraviTrax 2.8's manifest from the archived APK (`aapt2 dump xmltree`): `UnityPlayerActivity` `configChanges=0x40003fff`. It covers orientation, screen size, density and SIM codes, and not asset paths.
  5. Checked the settle predicate's footing. 52 of 52 boots with overlay requests have exactly one asset-path change after the first request. In 3 of them it lands between requests, so the predicate keys on the first request. The 3 oldest boots (2026-10-05/06) log no adb requests at all.
  6. Built the probe, with a `--census` mode that runs its counting over saved evidence. It printed 23/23 and 29/29, plus 3 unplaced. Wrote the doc for Colby.
- **What changed:** `scripts/probe_launch_settle.py` (new), `tests/test_probe_launch_settle.py` (new), `allostatik/knowledge/docs/s59-launch-settle.md` (new), this report. The harness (`scripts/emulator.py`, `traxgen/android.py`) is unchanged.
- **Evidence:**
  - `s59-t35: in scope -- 4 files changed since open commit 86568a9, all declared`
  - `scripts.affected_tests --base 86568a9` listed `tests/test_probe_launch_settle.py` only; `pytest -n 1 -q tests/test_probe_launch_settle.py`: `22 passed in 0.94s`, the two whole-evidence-file tests included (not skipped).
  - Four seeded mutants, each caught and then reverted (`cmp` against a backup): count every `SIG: 9` (1 test fails); settle on the first line's change (2 fail); settle on any asset change (6 fail); both arms wait (2 fail).
  - `ruff check` on both new files: `All checks passed!`
  - Census: `activity started before the change: 23 boots; relaunched 23; closed itself 23` / `activity started after the change: 29 boots; relaunched 0; closed itself 0` / `change or overlay requests not in the log: 3 boots; relaunched 2; closed itself 2` / `change came after the launch request: median +2.1 s, range -1.0 to +66.5 s, over 51 boots`.
  - Dry run: `plan: 10 cold boots, 5 per arm, in this order: today settled settled today today settled settled today today settled` / `estimated time: 15 min (1.5 min per boot); a boot whose menu never comes adds about 1 min (the 90 s menu wait)`.
- **Decisions made inside the task:**
  - The settle keys on the first overlay request, not the last, because in 3 of 52 boots the change landed between requests.
  - The settle poll reads `logcat -d -s adbd:I ActivityTaskManager:I`, not the full dump, so polls stay small while the phone is busiest. It is untested live; a timeout reads PROBE BROKEN.
  - The bound is 120 s, because the slowest change on record came 68 s after the boot checks.
  - The arms run in ABBA order, so a drift across the run falls on both.
  - The probe refuses while `scripts.night` runs, because `session()` kills any running emulator first.
  - `--census` was added so the doc's split comes from the probe's own counting, which a reviewer can rerun.
  - Test excerpts are inline copies of real lines, because `tests/fixtures/` is outside scope. Two tests read whole evidence files and skip when they are absent.
  - The open half has no "Outcomes declared" line, and I did not edit it after the fact. The five outcomes are declared in the doc and in `verdict()`.
- **For the record:**
  - `s59-dead-boot-causes.md`'s A1 guess ("the switch to landscape") is refuted. The trigger is the emulator's post-boot Pixel 6 overlay, an asset-path change (`0x80000000`) that GraviTrax's manifest does not cover. It kills the app when its screen started before the change: 23/23 and 29/29 (`s59-launch-settle.md`).
  - `environment.md` Gotchas could gain one line. After boot the emulator itself runs adb commands: `settings put system screen_off_timeout`, `logcat -G 2M`, `accelerometer_rotation 1` (auto-rotate on), `cmd overlay enable-exclusive ... pixel_6` ×12, and a multidisplay broadcast. These arrive a few seconds after `sys.boot_completed`, racing the harness's first launch.
  - The night of 2026-12-18 had A1 in 4 of its first 5 boots (`20261218-*.txt`), which s59-t31's census did not include.
  - Plan: run the probe when the emulator is free (about 15 min). If FIX HOLDS, a harness task puts the settle wait into the launch path after a cold boot (Colby's gate).
- **Friction:**
  - The open half lacks the template's "Outcomes declared before any live run" line, so they live in the doc.
  - The doc's three-row change table comes from a scratch scan, not committed. The probe's `--census` reproduces its first row's split, not the other two rows.
  - `screenshots/device_evidence/` grew from 135 to 140 files since s59-t31 (tonight's night), so this task's totals differ from t31's.
- **Next:** Colby runs `caffeinate -di uv run python -m scripts.probe_launch_settle --per-arm 5` when no night or render holds the emulator (about 15 min, up to about 20 if today-arm menus never come). The last line it prints is the declared outcome.
