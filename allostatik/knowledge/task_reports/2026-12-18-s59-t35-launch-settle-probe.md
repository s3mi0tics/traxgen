# s59-t35 — why GraviTrax closes itself after a relaunch, and a probe that tests waiting for the screen to settle (morning item 4, part 3)

**Status:** open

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
