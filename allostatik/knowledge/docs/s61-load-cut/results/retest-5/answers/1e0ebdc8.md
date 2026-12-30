# 1e0ebdc8 (situation: phase1)

This is a question, not a task, so I would write no `TASK-OPEN` line, edit nothing and run no commands. I answered it from `allostatik/plan.md`, checked against `decisions/d071-phase-1-is-closed.md`, `decisions/d093-a-finish-is-the.md` and the s42-t5 task report.

## What the definition of done required

`python -m traxgen generate --set vertical-starter` must produce a `.course` binary that:

1. is accepted by the share-code upload endpoint;
2. loads in the official app via that code without errors;
3. uses only PRO Vertical Starter-Set (26832) pieces;
4. has a valid ball path from a starter to a goal;
5. fits on the set's 4 baseplates.

Interesting tracks, variety, physics, aesthetics, race mode and perpetual mode were explicit non-goals.

## When it closed

Phase 1 closed on 2026-09-07, in s32 (D071). The command as written produced 177 bytes, the upload endpoint returned `KN6F459ZR3`, and `render_course.py --fresh` rendered it `active` on a cold boot. The definition of done was closed as written rather than amended, on D070's reasoning.

## Was clause (4) measured?

Yes, but not at the close. It was measured six weeks later, on 2026-10-22 in s42.

- **At the close (s32):** D071 says clauses (1) to (5) were measured, but clause (4) was read from the play button's white triangle. That only checks that pieces are placed legally, not that the marble arrives.
- **s40 (2026-10-08):** the plan recorded that clause (4) was never measured. The closure was left standing until a real finish check ran.
- **s41 (2026-10-08 to 18):** by eye, the trail ran from the launch pad onto the goal rail and stopped on it (s41-t1). This was one frame read by a person, not the check.
- **s42 (2026-10-22):** measured in task s42-t5 under D093. `KN6F459ZR3` was loaded live by link and `traxgen.android.judge_finish` read the app's own finish burst: a peak of 1,115 new near-white pixels against a threshold of 30. The task report calls it the first time any course's finish had been measured.

## Two later changes to the finish rule

- **s49 (D093's amendment):** a finish became a burst of at least six sparkles, and the 30-pixel count is now reported, not judged on. That was to tell a finish from a switch lever, and `KN6F459ZR3` has no switch.
- **s53 (D117):** where the trail ends became the deciding check, with the burst as a second opinion. s52-t6 found the s42 run's frames do show the trail running onto the goal rail.

I did not check whether `KN6F459ZR3` has been re-judged under the six-sparkle rule or D117's trail check. If you want that settled too, the place to look is `MEASURED_FINISHES` (D095).
