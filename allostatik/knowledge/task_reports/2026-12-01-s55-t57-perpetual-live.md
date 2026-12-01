# s55-t57 — the perpetual candidate, live: does the app's cannon fire every lap?

**Status:** DONE

**In one paragraph:** **the first perpetual loop traxgen has generated runs in the app.** `EG8MKKJAQP` is s55-t50's candidate: a launch pad into a THREEWAY, a cannon climbing 6, two rails falling 2 and 4, and back to the cannon. It never settled. The stop square showed on all 106 frames over 70 s, the frame-to-frame difference stayed steady at 0.03-0.05 to the end, and the frames show a closed trail round the whole loop with the marble in a new place each frame. So the app's cannon fires on every lap: the declared outcome "cycles". Caveat (s55-t50): this is the app's physics. On the table the magnetic cannon fires the marble resting on its far side, so a lone marble would not cycle there.

## Open (written before the work)

- **Goal:** play s55-t50's loop candidate (`screenshots/perpetual/candidate.course`). A launch pad feeds a THREEWAY; then a cannon climbs 6, two rails fall back, and the loop returns to the cannon. The probe captures for up to 60 s.
- **Scope:** none.
- **Budget:** one boot.
- **Outcomes declared before any live run** (s55-t50's doc):
  - **cycles:** `settled: false` at 60 s, the trail going round the loop;
  - **one lap:** the marble is held at the cannon;
  - **lost:** the marble leaves the track, with the red hexagon where it stops.

  No prediction among the three.
- **Done check:**
  1. *Step:* upload, play, look at the frames.
  2. *True after:* one of the three outcomes, with its frames.
  3. *Miss cases:* a failed load read as an outcome.
  4. *Reads:* frames.json and frames.
  5. *Check:* frames.

## Close

- **Evidence:** `screenshots/finish_frames/EG8MKKJAQP/frames.json`: validity active, settled false, 106 frames, 69.9 s, stop square every frame; diffs late in the run 0.029-0.047. Frames 30, 60, 90 and 104: `screenshots/perpetual/loop_frames.png`.
- **Declared outcome:** one of three, no prediction. Observed: cycles.
- **For the record:**
  - `vision.md`: perpetual mode has its first instance in the app, from a generated course.
  - `plan.md`: on the table it needs either a second marble (the real cannon) or a powered piece; that scope call is Colby's.
  - The checker calls the loop INVALID ("loop"). A perpetual verdict is a Phase 3 design decision.
- **Next:** t60's merge, then the re-close.
