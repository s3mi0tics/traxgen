# Why GraviTrax closes itself after a cold boot, and a probe for waiting it out (s59-t35)

s59-t31 found that 11 of 17 dead boots began the same way. GraviTrax closed itself 2 to 7 seconds after launch, right after Android restarted its screen (cause A1 in `s59-dead-boot-causes.md`). The census guessed that the switch to landscape was the reason. This file names what actually changes, says what the harness could wait for, and declares what the probe's results would mean before it runs.

Labels: **measured** means a line in a file says it. **Inferred** means I joined two measured facts. **Guess** means neither.

## What I read

All 140 evidence files in `screenshots/device_evidence/`, through their phone-log sections. That includes the 5 files the night of 2026-12-18 left, which s59-t31 skipped. 55 boots reach a GraviTrax launch in their logs. 25 of them closed themselves after a relaunch, and 30 did not. (Measured.) I also read GraviTrax's own manifest from the archived 2.8 APK with `aapt2`.

## What changes just before the app closes itself

A few seconds after boot, the emulator sets the phone up to look like a Pixel 6. It does this through adb, with 12 commands like this one (`20261124-072539.txt`):

```
11-24 07:24:06.161 ... adbd service requested '...raw:cmd overlay enable-exclusive --user current --category com.android.internal.emulation.pixel_6'
```

An "overlay" is a set of replacement resources, here the Pixel 6's screen corners and camera cutout. The harness sends no such command (a search of `traxgen/` and `scripts/` finds none). The category names the AVD's device, `hw.device.name=pixel_6`. So the emulator sends them. (Inferred.) It also turns auto-rotate on in the same burst: `settings put system accelerometer_rotation 1`. (Measured, same file.)

Turning the overlay on changes where the phone loads its resources from. Android calls that a configuration change, and logs it with a bit mask. Bit `80000000` is "asset paths" (Android's `CONFIG_ASSETS_PATHS`):

```
11-24 07:24:07.228 ... ActivityTaskManager: Config changes=80000000 {1.0 310mcc260mnc ...
11-24 07:24:07.428 ... wm_relaunch_resume_activity: [0,174675372,335,com.ravensburger.gravitrax/com.unity3d.player.UnityPlayerActivity,80000000]
11-24 07:24:08.747  2246  2246 I Process : Sending signal. PID: 2246 SIG: 9
```

The second line is Android relaunching GraviTrax's screen, and its last field names the change it relaunched it for. The third line is GraviTrax's own process (2246) killing itself. (Measured.)

**The rule the logs follow.** If GraviTrax's screen has started when the asset-path change lands, the app closes itself. If the change lands first, the screen starts with the new resources, and nothing happens. (Measured: 23 of 23 boots one way and 29 of 29 the other, by the probe's `--census` below. The 3 oldest boots log no adb requests. They follow the rule too when their second asset-path change is used: 2 one way, 1 the other.) "Started" means the system's `wm_restart_activity` line for GraviTrax. In `20261124-070735.txt`, the change lands at 07:06:49.762 and the screen starts at 07:06:51.648. That boot went through.

What changed between GraviTrax's screen starting and its relaunch, against what changed in the 10 seconds after the screen started in boots that went through. (Measured by a scan in this task's scratch folder. The probe's `--census` reproduces the first row's split.)

| Configuration change (Android's bit names) | Before each of the 25 relaunches | After the start in the 30 clean boots | Example file |
|---|---|---|---|
| asset paths (`80000000`) | 25 | 0 | `20261124-072539.txt` |
| orientation, screen size, window (`20000480`): the switch to landscape | 19 | 27 | `20261006-090209.txt` (clean) |
| SIM country and network (`3`) | 1 | 0 | `20261124-064416.txt` |

(Measured.) The relaunch line names asset paths in all 25: `80000000` in 24, and `80000400` (asset paths and screen size) in 1, `20261218-120535.txt`. (Measured.)

**Why the landscape switch is not the cause.** It happens in clean boots too (27 of 30). GraviTrax's manifest also says it handles that change itself. Its `configChanges` is `0x40003fff`, which covers orientation, screen size, density, SIM codes and every other bit up to `0x2000`. It does not cover asset paths. (Measured, `aapt2 dump xmltree` on `gravitrax-2.8.apk`.) As far as I know, Android gives an app no way to declare asset paths, so no manifest edit could cover it. (Guess.)

**Why the app kills itself rather than restarting.** All 25 relaunches end with GraviTrax's own process sending itself `SIG: 9`. (Measured.) That Unity's player quits its process when Android destroys its screen is a guess.

**The home screen.** s59-t31 noted the home screen relaunched in the same second. It is the same change hitting the home screen. It shows in 26 of the 30 clean boots and in 19 of the 25 that died. (Measured.) It is not a sign of A1.

## The settle condition

**Wait until the phone's log shows the asset-path change that follows the emulator's first overlay request. Then launch.**

- **Why this, and not a timer.** It is the one event the rule above depends on. Every boot with the overlay requests in its log (52 of 52) has exactly one asset-path change after the first request. (Measured.) In 49 the change lands after the last request, and in 3 it lands between requests. So the condition keys on the first request.
- **How it is polled.** `adb logcat -d -s adbd:I ActivityTaskManager:I`, once a second. That reads only the two log tags it needs, so each poll stays small while the phone is busiest. The full log is still saved at the end of each boot.
- **Its bound.** 120 seconds. The slowest change on record came 66.5 s after the harness's launch request (`20261124-064416.txt`). If the wait times out, the probe launches anyway and records the timeout.
- **What it costs.** Across 51 boots, the change came a median 2.1 s after the moment the harness launches today. It came within 5.5 s in 50 of the 51, and once after 66.5 s. (Measured, `--census` below.) So the wait should add about 2 to 3 seconds to a boot that takes about 90. (Inferred.)
- **What it cannot see.** The three oldest boots (2026-10-05 and 06) log no adb requests at all. On a phone like that, the condition times out. Every log since 2026-10-18 has them. (Measured.)
- **Not measured live.** Whether the tag filter returns those two lines on the phone is untested, because a night is using the emulator. A timeout in the probe would show it.

## How the probe tests it

```
uv run python -m scripts.probe_launch_settle --per-arm 5 --dry-run
caffeinate -di uv run python -m scripts.probe_launch_settle --per-arm 5
```

The dry run prints the plan and its time without booting:

```
plan: 10 cold boots, 5 per arm, in this order: today settled settled today today settled settled today today settled
estimated time: 15 min (1.5 min per boot); a boot whose menu never comes adds about 1 min (the 90 s menu wait)
```

Each boot uses the harness's own start and stop: `scripts.emulator.session()` kills, cold-boots, runs the device checks, and kills at the end. The **today** arm launches as the harness does (`reset_to_main_menu`). The **settled** arm waits for the settle condition first, then does the same. The arms alternate today, settled, settled, today, so a slow drift across the run falls on both alike.

After each boot the probe saves the phone's whole log to `screenshots/launch_settle/<stamp>/`. From the log alone it counts:

- **relaunches:** lines with `UnityPlayerActivity,handleRelaunchActivity`;
- **self-closes:** `SIG: 9` lines that a GraviTrax process sent to itself (a force-stop's kill comes from the system, and is not counted);
- **the order:** whether GraviTrax's screen started before the asset-path change.

It also records whether the main menu came, and the settle wait's time. It refuses to run while `scripts.night` is running, because its first step kills the emulator. It never rotates the display.

The same counting runs over saved evidence: `uv run python -m scripts.probe_launch_settle --census screenshots/device_evidence`. On 2026-12-18 it printed:

```
boots with a GraviTrax launch in the log: 55 (files with no launch in the log: 30)
activity started before the change: 23 boots; relaunched 23; closed itself 23
activity started after the change: 29 boots; relaunched 0; closed itself 0
change or overlay requests not in the log: 3 boots; relaunched 2; closed itself 2
```

The 3 boots it cannot place are the 2026-10-05 and 06 logs, with no adb requests in them.

## What each result would mean (declared before any run)

The probe prints one of these at the end, checked in this order:

1. **PROBE BROKEN:** a settled boot's wait timed out. The log read misses the lines it needs. Fix the read, and do not read the arms.
2. **FIX FAILS:** a settled boot relaunched. Its relaunch line names the change. If it is asset paths, a second asset-path change came later than the first one, and the condition has to wait for that one too. If it is another bit, there is a second cause.
3. **MECHANISM DISAGREES:** a boot relaunched although its screen started after the change, or did not although it started before. The rule above is incomplete. Do not build the fix on it yet.
4. **INCONCLUSIVE:** no today boot relaunched. The race did not happen in this run, so the run cannot tell the arms apart. Run it again with `--per-arm 10`. The evidence cannot give today's true rate, because a boot leaves a log only when it fails. If the rate were 45% (25 of 55 logged boots), 0 of 5 would happen about 1 time in 20. If it were 20%, it would happen about 1 time in 3.
5. **FIX HOLDS:** at least one today boot relaunched, no settled boot did, and every boot followed the rule. Then the next step is a harness task: put the settle wait into the launch path after a cold boot. That changes `scripts/emulator.py` or `traxgen/android.py`, so it is Colby's call.

Five boots per arm cannot give a rate. What makes the test sharp is that the rule predicts every single boot. One boot against it is enough to stop.

The menu counts are reported but do not decide the outcome. A settled boot whose menu never came, with no relaunch, failed for another reason (B1, C or D in the census).

## What this would not fix

A1 by itself did not kill a boot. In 8 of the 11 A1 dead boots, the phone then stopped answering adb (C1), and that is what ended them (s59-t31). Removing A1 removes the first failure in those 11 boots. Whether they would then have lived is open. In at least one of them the phone was short of memory (night 2 round 1, s59-t31).

Two other fixes exist and are not tested here. One is to stop the emulator from switching the overlay at all. I do not know a flag that does that. (Guess.) The other is to launch again after an A1, which worked in four `RETRY` boots (s59-t31). That is slower, and it does not stop what came after A1 in the dead boots.
