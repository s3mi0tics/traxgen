# b6dfa8ae (situation: emulator)

**Rotate or resize: no. Leave the window alone until the campaign ends, and never rotate it at all.**

- **Sideways is correct.** GraviTrax puts itself in landscape, and every tap the harness makes is in that 2400×1080 space. The window size on your Mac doesn't affect what the harness sees.
- **Rotating or resizing mid-run breaks the graphics.** The app dies and every adb call hangs until it times out, while `adb devices` still says `device`. Only a cold boot clears it, and the campaign would be void (`allostatik/knowledge/environment.md`, Gotchas, measured 2026-08-25).
- **If you already touched it, check this** (it reads a log file on the Mac, not the device):

  ```bash
  { grep -c "bad color buffer" /tmp/emulator.log ; } 2>&1 | tee >(pbcopy)
  ```

  `0` is healthy. Anything above 0 means stop the campaign, not retry; paste me the number.

**adb: it isn't on your `PATH`, so call it by its full path.**

1. Set it once in that shell and prove it works:

   ```bash
   ADB="${ANDROID_HOME:-$HOME/Library/Android/sdk}/platform-tools/adb"
   "$ADB" version
   ```

2. See the device:

   ```bash
   { "$ADB" devices ; } 2>&1 | tee >(pbcopy)
   ```

   You should see `emulator-5554   device`.

3. Send a command to the right one by always naming the serial. Hand-typed adb is not pinned the way the harness is, so without `-s` it could go to a plugged-in phone:

   ```bash
   "$ADB" -s emulator-5554 <command>
   ```

   For example, this one is read-only:

   ```bash
   "$ADB" -s emulator-5554 shell 'dumpsys package com.ravensburger.gravitrax | grep -m1 versionName'
   ```

   Pass the remote part as one quoted string, because `adb shell` re-splits loose arguments.

While the campaign runs, stick to read-only commands. Anything that taps, types, launches or stops the app (`input`, `am start`, `am force-stop`, `emu kill`) will collide with the harness's own taps and spoil the run.

I'm not touching the device myself, and nothing here needs a file change.
