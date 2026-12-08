# What waits for Colby after s58

Written 2026-12-08 at about 01:15 by s58-t55, while night block B (s58-t33) was still running.
Each section is one decision.
They run from what matters most to an unattended night to what matters least.
Every number names the task report that holds it, in `allostatik/knowledge/task_reports/`.
No branch here is merged. The track rules and the grader are your gates (D132, D134).

## At a glance

| # | Decision | My pick | Its price |
|---|---|---|---|
| 1 | The swap stop (D132), and the one-night 10 GB exception | Drop the swap stop. Three dead boots in a row end the night. Record the exception as a one-night row. | A bad night spends up to three dead rounds, about 1 to 1.5 hours, before it stops. |
| 2 | The grader plays a planted level miss (branch `s58-t20`) | Yes, merged with a small fix to `night.py` | About a minute more per boot |
| 3 | Earlier frames stop verifying a marble that vanishes in a drop piece (branch `s58-t45`) | Yes | 13 hidden-goal finishes drop from verified to unverified valid. |
| 4 | Coverage counts placements held only by unverified-valid codes (#47) | Yes, as `night_coverage` does now | Such a placement rests on the rules, not on a seen finish. |
| 5 | A seen miss under a level (#44) | Option 2, earlier frames only | Some real finishes under a level stay rejected. |
| 6 | The checker reads app-saved baseplates and pillar tops (branch `s58-t16`) | Yes | A CURVE on a pillar top is walked with no render behind it. |
| 7 | THREEWAY rails, and a SPIRAL 6 above its CATCH (branches `s58-t42`, `s58-t42-followups`) | Yes | Each rule rests on one board, played once. |
| 8 | D104's switch guard, or the switch-state search (branch `s58-t48`) | Narrow the guard. Keep the search on its branch. | 1,346 unplayed switch courses join the pool. |
| 9 | Race mode on your table, or in the app only | App only, as for perpetual (D133) | You cannot build a race course from one set. |
| 10 | Whether a small level counts against `transparent_levels` (#46) | Keep D131, which counts it. | None until a palette holds a small level |

## 1. The swap stop (D132), and the one-night exception

**What happened.** Block A stopped itself at 23:35, before its second boot. Swap read 5.87 GB and memory free was still 34%. Its one round had handed out 12 of 12 codes, all verified (s58-t19). The stop cost the three hours left before 02:30 (s58-t24). You then allowed 10 GB for s58 only (s58-t27).

**What the record says.** Swap does not predict a dead boot at 5 GB. Of 27 boots with swap read within 15 minutes, 4 of 14 under 5 GB were dead, and 6 of 13 over it. Chance alone splits them that unevenly 44% of the time (p = 0.44). Dead boots also come at 2.9 and 3.3 GB, once three in a row (s58-t24).

**What block B added under the exception.** Round 1 died at 5.76 GB of swap with 61% memory free. Round 2 died at 7.28 GB with 65% free. In both, an adb command timed out. Round 3 booted clean at 6.86 GB with 67% free, and handed out 8 codes, all verified. The two dead rounds cost 48 minutes and 22 uploads, and handed out nothing (s58-t33's `night.json` and `screenshots/night/s58-t33.log`, read at 01:10). With these three boots added, the 5 to 10 GB band holds 4 boots and 3 dead. The 5 GB line then splits 8 dead of 16 above it from 4 dead of 14 below, p = 0.28 (computed for this page with `scripts.swap_evidence.fisher_p`). That is still inside the noise for this few boots.

**The options (s58-t24).**
1. Raise the line to 15 GB.
2. Drop the swap stop. D132's three-dead-boots rule decides, because it reads the outcome itself.
3. Stop on memory free instead. Five readings near a boot show no pattern (s58-t24). Block B's two dead boots and one clean boot all had 61 to 67% free.

**My pick is option 2.** It stops on what costs us, a dead boot. Swap only guesses at it.

**Its price.** A bad night spends up to three dead rounds before it stops. A dead deliver round took 20 to 28 minutes tonight (block B), so three cost about 1 to 1.5 hours. That is more than s58-t24's 10 to 30 minutes, which came from probe boots with no search and no upload. Three dead rounds can also spend up to 36 of the 750 uploads (s58-t24).

**The one-night exception.** Write it in `decisions.md` as a one-night row: s58, 10 GB, your word at about 00:00. It is not a change to D132 (s58-t27). Your answer above then replaces it. Under option 2 the `--swap-limit-gb` flag goes. The runner keeps logging swap and memory free before every boot, which s58-t31 built.

**One related yes or no.** On a render night, run test suites one at a time. Tonight's swap came from this session's own parallel suites (s58-t19, s58-t24). My pick is yes. Its price is that merges wait longer for their suite.

## 2. The grader plays a planted level miss (branch `s58-t20`)

**If yes.** Every boot plays `9SJW2ZA42P` after the control and `NEJM79WSO7`. If it is handed out, or never plays, the boot fails its grader and hands out nothing (exit 5).

**Why it matters.** The burst decides `NEJM79WSO7`'s miss. The trail reader never reads it (s58-t4). `9SJW2ZA42P` is a drop into a turned catch, and the trail was seen to miss on it live (s58-t15). With it, every boot checks that the trail itself can read a miss.

**Cost.** One more load per boot, about a minute (s58-t2's time model).

**A gap found for this page, to fix in the same merge.** `night.py`'s `grader_alarm` reads only the control and `planted_miss`. With s58-t20 merged alone, a level miss that is handed out is filed as a dead boot, not as a grader alarm. No code goes out from that boot either way. But the night stops after three rounds instead of one, and the morning report says "dead boots". The fix is about 3 lines in `grader_alarm`, plus one test in `tests/test_night.py`.

**Evidence.** On the branch, 42 tests in `tests/test_deliver.py` pass, and the full suite passed 2066 (s58-t20). No live boot has played both misses yet.

**My pick is yes, with the `night.py` fix.**

**One row to lock with it.** s58-t2 wrote down how the runner reads D132. A dead boot is a boot whose grader could not run, an exit 5 where no grader check ran included. It is never a grader alarm. "Missed twice running" counts judged rounds only. Block B counted its two dead rounds this way. My pick is yes, as a row under D132, at no cost.

## 3. Earlier frames stop verifying a vanishing marble (branch `s58-t45`)

**The problem.** Where the goal rail sits under a funnel or a spiral, the drop piece is drawn inside the goal's circle (s58-t30). So earlier frames can read the marble dropping through the funnel as the marble arriving. `XM353ZDJNJ`'s run, cut after frame 5, reads verified while the marble is still in the funnel, checked by eye (s58-t30). The rules refuse every such miss built so far, so this bites only when a rule is wrong. Then the miss goes out labelled verified, not unverified valid.

**If yes.** Growth inside a drop piece's column never counts as arrival. That is the reader's own hand-off rule, applied to earlier frames.

**What it changes.** On the cut test, 1 run read verified before the marble arrived. On the harder out-of-view test, 4 of 11 did. With the fix, 0 do in both (s58-t45). Nothing handed out changes, and no finish becomes rejected. The labels change. 13 hidden-goal finishes drop from verified to unverified valid: tonight's `MZUAK96LU6`, `TV7WBR7QUI` and `XM353ZDJNJ`, and 10 of s57's height boards. On s57's 127 labelled finishes, verified goes from 124 to 114, and all 15 labelled misses stay rejected (s58-t45). By eye, tonight's three did finish (s58-t23).

**Merge note.** Two pins in `tests/test_probe_hidden_miss.py` test the old reading on purpose, and they flip in the same merge (s58-t45).

**My pick is yes.** "Verified" should mean the camera saw the marble arrive. The price is that CATCH r4 courses go out unverified valid again, which brings back #47 (section 4).

Block C's plan also plays s58-t30's eight hidden misses live. If it ran, `uv run python -m scripts.probe_hidden_miss --judge` shows whether earlier frames alone were fooled live. s58-t30 predicted that `HUW2I4F9IP` would fool them.

## 4. Does coverage count unverified-valid placements? (#47)

**Status tonight.** On main, #47 is moot. CATCH r4 went out verified through earlier frames on its first live play (`MZUAK96LU6`, s58-t1). Coverage of the 95 placements reached MET with every code verified (s58-t19). But `MZUAK96LU6` has exactly the layout s58-t45 stops verifying, and all 1,362 VALID CATCH r4 routes put the goal under the level (`plan.md` #47, s57). So with section 3 merged, CATCH r4 goes out unverified valid only, and #47 is live again.

**If yes.** Coverage counts a placement that only unverified-valid codes hold, and marks it `~`. `night_coverage` already does this (its docstring, s57-t21), so a yes changes no code.

**If no.** A night whose finish line is full coverage cannot meet it while CATCH r4 is wanted. It runs to its window.

**My pick is yes.** The price is that such a placement's "met" rests on the rules, not on a seen finish. The `~` mark keeps that visible.

## 5. A seen miss under a level (#44, s58-t6's proposal)

**The question.** `E6YBPSFZ9B` finished. Its trail fades where it crosses under the level's frame, so the reader sees a miss. Under D134 a seen miss is always rejected.

**The options** (`allostatik/knowledge/docs/hidden-goal-miss-proposal.md`):
1. Leave it. A seen miss stays rejected.
2. Earlier frames only. When a goal is under a level, earlier frames may overrule a seen miss. They must see the trail come into the goal and stop, and the rules must call the course VALID.
3. Cannot tell. Such a miss becomes "cannot tell", and the rules decide.

**The numbers (s58-t6).** On 142 labelled runs, options 2 and 3 each change one label. `E6YBPSFZ9B` goes from rejected to verified. Neither hands out a miss. They differ on new courses. About 1 in 10 readable level routes has a goal under a level (272 of 2,665, from every 25th search route).

**If yes to 2.** About 25 lines in `trail.py`, built in one task. `deliver.py` does not change.

**My pick is option 2.** Two checks must agree before it overrules the camera. The price is that a real finish whose earlier frames miss the arrival stays rejected. That loses a course, which is the cheaper mistake.

**Checked for this page.** Option 2 still verifies `E6YBPSFZ9B` with s58-t45's `trail.py` in place. It still reads arrival at frame 1, with 120 of 132 new pixels in the goal. So sections 3 and 5 do not undo each other on that run.

## 6. The checker reads app-saved courses (branch `s58-t16`)

**If yes.** The checker reads a baseplate that the app saved at -0.2 as the ground. On a pillar's top cell it refuses only drop pieces, not every piece.

**What it changes.** Nothing deliver hands out. No search course changes verdict (0 of 4,654,469), and no labelled run does (s58-t16). Today the checker can read 0 of 674 app-saved courses (s58-t10). With the branch, `QCRMPL7P75` becomes VALID and none becomes INVALID. Most stay refused for other reasons: stacked cells (150), two tiles in one cell (142), balconies (114) (s58-t16).

**Cost.** A CURVE on a pillar top is walked with no render behind it. The evidence is the corpus. CURVEs stand on pillar tops in 23% of saved level tiles (s58-t10). The search never places a piece there.

**Merge notes, found for this page.** The branch merges into main as text. But its new audit code and one new test still import `STANDARD_SQUARE` from `traxgen.plates`, which s58-t34 moved to `traxgen.boards`. The merge needs the one-line fix s58-t41 made for another file. The branch also conflicts with `s58-t42-followups` in `tests/test_audit_checker_corpus.py`.

**My pick is yes.** Queue one render of a CURVE on a pillar top, so that half is measured too.

## 7. THREEWAY rails, and a SPIRAL 6 above its CATCH (branches `s58-t42`, `s58-t42-followups`)

**If yes.** A STRAIGHT rail may join a THREEWAY by any side the THREEWAY's table opens. A SPIRAL may sit 6 or 7 small stackers above its CATCH. The DROP and the funnel stay at 7.

**Evidence.** Seven THREEWAY rail tests and their control all read "rule holds". All four SPIRAL courses finished by trail, both gap-6 courses included (s58-t29). One board each, played once.

**What it changes.** Nothing deliver hands out today. No search route changes (0 of 4,654,469), and no labelled run (0 of 160) (s58-t42). The search never puts a rail on a THREEWAY, and it builds every level at 7. In the corpus, 43 courses get past their old refusal and none reads VALID. One, `WG2VGPXIXM`, reads INVALID on a what-if rung. Its dead end is a CURVE into a closed side of a switch on a small level, not yet explained (s58-t42).

**Merge notes.** `s58-t42-followups` fixes three tests outside s58-t42's scope, so the task that merges them must declare those files. Merge after section 6, since the two branches conflict in one test file. D124 and D125 each gain a line (s58-t42).

**My pick is yes.** The price is that each rule rests on one board played once.

## 8. Two marbles at a switch, by D104's guard or by the state search (branch `s58-t48`)

**The numbers (s58-t48).** At deliver's default depth, 212,776 candidates hold a switch. `check_course` calls 210,192 VALID and refuses 2,584 under D104's two-marble guard. The prototype state search decides all 2,584. It calls 1,346 VALID and 1,238 INVALID. None needed the order search. In every one, the launch pad's second marble never touches the switch.

**The options.**
1. Narrow the guard to "a switch that a second marble can reach". D104 says to refine the guard "when the first generated course it blocks needs it", and that has now happened. It recovers the same 1,346 courses, 1,345 of which also pass the validator. It is not built yet, and it is one task.
2. Merge the state search. It is 470 lines, plus 501 lines of tests. It imports 7 private names from `track_graph` and `route_search`, so it needs a public setup there first. It reads 8 measured switch boards right and 1 wrong. On `8D9CU5AEY3` the app lost marbles on six flat X-intersections, which the model cannot do.
3. Neither.

**My pick is option 1.** Keep the state search on its branch until a generated course sends two marbles through one switch. The price is that 1,346 switch courses join the pool unplayed. Deliver still plays each one before it hands it out.

#31's answer makes either option sound. Every marble that passes a switch flips its lever (s58-t43).

## 9. Race mode on your table, or in the app only?

One PRO Vertical Starter-Set has one launch pad and one goal rail. A race board needs three of each, so race boards are app-only on your set (s58-t9). Live, the three marbles on each race board finished within 0 to 0.8 s of each other. The deliberately unequal control spread 1.1 to 1.2 s, in the same order on every run (s58-t29).

**My pick is app only for now, as for perpetual (D133).** The price is that you cannot build a race course from one set.

## 10. Does a small level count against `transparent_levels`? (#46)

D131 counts it. Neither of your sets has a small level, so nothing depends on it today (`plan.md` #46).

**My pick is to keep D131.** It costs nothing until a palette holds a small level.

## The record items tonight changed

- **#12, upload headers: answered.** Only `Content-Type` is required (7 uploads, s58-t36). No decision is needed. I would leave the uploader sending all four headers.
- **#31, a switch entered by side 2: answered yes.** It flips the lever, on both switch kinds (s58-t43). It feeds section 8.
- **#39, the rail limit: narrowed.** It is a length, not a height. At CELL 12.1 the length rule is right on all 39 live rails, and the height rule on 33 (s58-t47). The edge board `9JFXHJKODZ` sets CELL, and branch `s58-t58` is building the validator change. Your yes or no comes once the edge board is read.
- **#46, a small level's height: half answered.** Its tiles stand 1 higher, as a large level's do (D128, one board, s58-t43). The inventory half is section 10.

## Still running when this page was written

- Block B (s58-t33) runs until 04:00 under the 10 GB exception. Its first three rounds are in section 1. Round 4 had started.
- `screenshots/night/s58-blockC.json` plans probe rounds: the race-search boards, the eight hidden misses, the rail edge board and the timing replays. If they ran, they feed section 3 and #39.
- Two branches were being built: `s58-t56` (today a route back into a switch by its first side reads INVALID) and `s58-t58` (the validator's rail limit by length). Each will bring one more yes or no.

## The branches

Regenerate with `git diff --stat main...<branch>` and `git merge-tree --write-tree --name-only main <branch>`. Line counts include each task's report.

| Branch | Section | Files | Lines added, removed | Merge into main |
|---|---|---|---|---|
| `s58-t20` | 2 | 3 | 141, 22 | Clean. Needs the `night.py` fix in section 2. |
| `s58-t45` | 3 | 3 | 157, 6 | Clean. Flip two pins in `tests/test_probe_hidden_miss.py`. |
| `s58-t16` | 6 | 5 | 307, 72 | Clean as text. Two imports of `STANDARD_SQUARE` need `traxgen.boards`. |
| `s58-t42` | 7 | 3 | 151, 7 | Clean |
| `s58-t42-followups` | 7 | 6 (3 beyond `s58-t42`) | 176, 19 | Clean. Conflicts with `s58-t16` in `tests/test_audit_checker_corpus.py`. |
| `s58-t48` | 8 | 3 | 1,008, 5 | Clean |

## What tonight found (no decision needed)

- The night runner ran unattended and stopped itself on a D132 rule. Coverage of the 95 placements reached MET (s58-t19).
- 20 codes went out on 2026-12-07, all verified. By eye, all 20 marbles end in their goal, with 0 disagreements (s58-t23).
- A share-link load now waits for the dialog and for a still course, not a fixed sleep. The control loaded first try and matched its hash (s58-t28).
- The stop square ends 4.55 s after the marble rests, so run time now comes from the trail (s58-t26). With 49 runs, the trail fit's floor is 0.35 s, because courses with the same pieces differ by that much (s58-t52).
- Every palette the night runner draws can be served. A palette comes up empty only without a launch pad or a goal (s58-t46).
- No full night has been measured for tokens yet. Block A's 16 minutes used 215,109 output tokens and 52.8 million cache-read tokens (s58-t25).
- Two cross-file breaks reached main because agents ran only their own tests (s58-t37). `scripts.affected_tests` now lists every test a change can break (s58-t39).
- `plan.md` says every piece in the set has a rule. The 8 Bernoulli rails have none (s58-t35).
