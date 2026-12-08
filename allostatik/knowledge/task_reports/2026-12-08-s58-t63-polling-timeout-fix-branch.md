# s58-t63 — the polled course wait must not capture after a timeout (branch only)

**Status:** DONE, on branch `s58-t63`, not merged. A live render of the control comes first.

**In one paragraph:** The timeout did not capture anything. It failed attempt 1 and the retry ran, as it should. The bad frame came from attempt 2. Its wait saw three still frames and ended. Then the load took one more screenshot that nothing checked, and that screenshot caught the build tutorial's banner sliding beside the crane button. The fix keeps the frame the wait checked: the wait now needs four still frames, and the fourth is the one kept. A frame that moves starts the count again. The banner itself is not new with polling. It showed the same way under the old fixed sleeps on 2026-11-02.

**Choice for Colby:** merge this fix after one live render of the control hashes right (my pick), or revert s58-t28. The revert brings back the fixed sleeps and their known failure (#20, item 3), it does not remove the banner, and it does not apply cleanly.

## Open (written before the work)

- **Goal:** At 01:53 the grader alarm stopped the night: the control rendered with the wrong hash because s58-t12's wait for a still course frame timed out and the render went on to capture a panel sliding in at the top right. Find what that panel is and why the frame never held still, and make a timed-out wait retry the load rather than capture; on a branch, since it can only merge after a live render of the control, and live runs wait for Colby.
- **Scope:** `traxgen/android.py`, `tests/test_android_polling.py`, `tests/test_render_finish.py`, `tests/test_load_course.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* read the frames in `screenshots/deliver/20261208-014102/grader/KN6F459ZR3/` (before, rendered, the timeout frame) and the polled waits of tonight's other control renders; say what moves at the top right and for how long; change the timeout path so it raises (and the load retries) instead of capturing.
  2. *True after:* a test built from tonight's frames fails on main's code and passes on the branch; the report states the cause, the fix, and the revert option (undo s58-t28's merge) with its cost.
  3. *Miss cases:* the tolerance loosened until the panel counts as still; the timeout path still capturing on some branch of the code; the branch merged.
  4. *Reads:* the frames above, tonight's other grader folders under `screenshots/deliver/20261208-*/grader/KN6F459ZR3/`, `traxgen/android.py`.
  5. *Check:* the new test fails on the open commit and passes on the branch; `affected_tests` passes.
- **Outcomes declared before any live run:** none; the live proof is a later task, after Colby's word.

## Close

- **What happened:**
  - **The goal's premise was wrong.** The timed-out wait did not capture anything. It raised, and `play_in_one_boot` ran attempt 2. The existing test `test_a_course_that_never_holds_still_times_out_naming_the_step` already shows this path saves no frame.
  - **Why attempt 1 timed out.** It was the first app launch after a cold boot, and it landed on the build tutorial (#21). The tutorial's pointing hand moves all the time, so the screen never held still. The wait gave up after 30 s (29 polls, last differences 0.7 to 2.4). The timeout frame is that tutorial screen. It is byte-identical to RODC9VKI8M's timeout frame at 23:50 tonight (md5 `771e6530...`).
  - **Where the bad frame came from.** Attempt 2 reached the menu in 12.3 s and loaded by link. Its wait saw three still frames and ended. Then `load_course` took a separate screenshot (01:43:26) that no check compared. That screenshot is `rendered.png`. About a second later, `before.png` (01:43:27) matched the reference byte for byte.
  - **What the panel is.** It is the build tutorial's instruction banner ("Build tiles. Drag a launch pad onto the base plate."), caught part-way out. In `rendered.png` it covers x 1943-2236, y 29-166, 34,706 pixels, mean colour (211, 226, 234). The tutorial draws its banner in the same colour (212, 226, 235), on the same rows, with the same slanted left edge.
  - **It is not part of a normal load.** On disk, 2 kept frames show it. Both are second attempts, and both catch it mid-slide: tonight's control, and 8D9CU5AEY3 on 2026-11-02. That one ran under the old fixed 5 s sleep, so polling did not create the banner. It shows over a course in 2 of 23 second attempts and 0 of 301 first attempts. (Two old first-attempt records are the tutorial screen itself, from before s48's guard, #68.) My guess (not measured): a first attempt that reaches the tutorial leaves it started, and the next editor shows its banner and then withdraws it.
  - **Did the wait catch the banner still?** Unknown. The wait's own frames are not saved. Two readings fit what is on disk. Either the banner was out and still for the wait's three frames and then slid away, or the course was still and the banner flicked in and out just after. Both end the same way: the kept frame was one that moved.
- **What changed:**
  - `traxgen/android.py`: `wait_for_stable_frame` takes `keep`. It writes the frame that completed the still run there. A timed-out wait writes nothing. `load_course` keeps that frame instead of taking a second screenshot, and asks for 4 still frames instead of 3. On a load that was already right, the kept frame sits where the old screenshot was. On tonight's order of frames, the moving frame starts the count again, and the wait goes on inside the same 30 s limit. Tolerance (0.05) and timeout are unchanged.
  - `tests/test_load_course.py`: a new test built from tonight's frames. It draws the banner on the control render at the measured box and colour. It runs two orders: still course, then the sliding banner, then the course; and still banner, then the sliding banner, then the course. The two loading-screen tests now expect the wait to refuse the white frame (`UiConditionTimeout`, nothing kept) instead of `OracleFrameError` at a later screenshot.
  - `tests/test_android_polling.py`: a new test that `keep` gets the frame that ended the run, and nothing on a timeout.
  - `tests/test_render_finish.py`: the course step's poll count is now 4.
- **Evidence:**
  - `s58-t63: in scope -- 4 files changed since open commit 042626d, all declared`
  - On 042626d's `android.py`, the new test fails twice: `AssertionError: assert 'the sliding banner' == 'the control'`.
  - On the branch: the three scoped files, serially, 85 passed. `affected_tests --base 042626d --run`: 1667 passed in 116.88 s. `ruff check` passes on the four files.
  - Hashes: reference and `before.png` `6a0e12a3...`; `rendered.png` `9a8d5682...`.
  - Revert trial in a scratch worktree: `git revert -m 1 f19427b` conflicts in `traxgen/android.py` and `tests/test_android_polling.py`. Reverting s58-t32's merge `54b31f6` first conflicts too, in `tests/test_render_course_script.py` and `tests/test_render_finish.py`.
- **Decisions made inside the task:**
  - Keep the frame the wait checked, rather than detect the banner. No frame on disk shows a banner sitting still over a course, so a banner detector would rest on nothing seen.
  - 4 frames with the fourth kept, rather than 3 with the third kept. It keeps the old screenshot's place on good loads, and it covers both readings of tonight.
  - The near-white check after the load stays, though the wait now makes it unreachable on this path. s58-t12 named "a guard removed because the poll covers it" as a miss.
  - The timeout path needed no change. It already raised and kept nothing.
- **For the record:**
  - The 01:53 grader alarm came from attempt 2's unchecked screenshot, not from the timeout. The panel is the build tutorial's banner. It shows only on second attempts.
  - Plan item 3: the course wait keeps the frame it checked (branch `s58-t63`). Merge after `render_course KN6F459ZR3 --fresh --detect-finish` hashes to `6a0e12a3...` (D115).
  - Revert option: undoing s58-t28 brings back the fixed sleeps, whose known failure is a sleep that ends on a loading screen (#20, item 3). It would not remove the banner, which showed under the fixed sleep on 2026-11-02. It needs a hand-resolved revert of s58-t32 as well.
  - What this fix does not cover: a banner that sits still for four frames would be kept. D115 still catches that on the control. Trigger for a banner check: the first kept frame with a whole banner.
  - Broken window: the stillness wait spends 30 s on the build tutorial, a screen the refused set already knows. It could refuse it on sight.
  - Broken window: `load_course`'s docstring still lists `OracleFrameError` on a near-white frame. That can no longer happen on this path.
- **Friction:** The worktree refuses compound shell commands, so each scan ran as a scratch script. `uv run` built a `.venv` in the worktree (gitignored).
- **Next:**
  1. The live proof: `uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-finish`. It must exit 0 and hash to `6a0e12a3...`, and the sidecar's course step should show at least 4 polls. Then merge. It proves the normal load, not a second attempt with the banner, which no single render can force.
  2. Refuse the build tutorial inside the stillness wait, to save the 30 s it costs each time.
  3. To settle which reading is true: save the stillness wait's frames on a second attempt.
