- **2026-12-16 to 12-28 (s59 -- Colby's ten calls built; a 25-round proof night; the record converted to entries):** s59 set out to walk Colby's calls, clear every old branch, convert the record, fix the first night's defects and run a proof night. It did all of that except lanes. It ends with the reader fix and the step rule built but unmerged, and four tasks parked for an Allostatik upgrade. 81 tasks (74 DONE, 7 STOPPED).

#### s59

**What happened.** Claude Code on the Mac, on the Max account, 2026-12-16 to 12-28. Colby answered the ten calls from s58 one at a time, then nineteen more items over three mornings (`knowledge/docs/s59-colby-calls.md`, his words verbatim). The session built each answer as a task in a worktree, with a fresh reviewer on anything heading for a merge. The decision trail is `knowledge/docs/s59-overnight-decisions.tsv`, 149 rows.

- The first night did not run: the control render died twice at 15.6 GB of swap (s59-t9). After Colby restarted the Mac it rendered byte-identical first time, and `s58-t63` merged (s59-t25).
- A day night on 2026-12-18 played the call 6 and call 7 boards and the first unknowns boards. That afternoon the Mac ran its battery to 1% and hibernated for 82 minutes (trail, 17:19).
- The proof night of 2026-12-19 to 20 ran 25 deliver rounds: 85 handed out, all verified, 176 uploads, 0 dead boots, the grader's checks passed in every boot (s59-t56). Probe plans played between its segments: twins (46 plays), the step sample (36), the two-marble boards (24). Later plans: turned boards and second plays (42 plays), side boards (36).
- The usage limit stopped the session four times. The Mac ran flat once (2026-12-22). On 2026-12-28 the Mac's cleanup emptied the session's `/private/tmp` scratch folder; no commit was lost.
- The record was converted to one file per entry and landed on main on 2026-12-21 (`5a01137`). Lanes are not on.
- On 2026-12-28 Colby parked the four open tasks to get the project ready for an Allostatik upgrade: "ok lets park them for the update".

**What went well.** Independent reviewers read both grader changes before any merge, and both times they found a real hole that the builders' own tests had passed.

**Task reports** (`allostatik/knowledge/task_reports/`), by id. "main" means merged. Main's copies of the reports for t63, t64, t67, t68, t70, t71 and t77 to t81 still say `open`: each finished report is on its own branch.

- t1 DONE, main: the swap wait after three dead boots; `s58-t20` merged (calls 1, 2).
- t2 DONE, main: a rails round places rails; each round has its own seed.
- t3 DONE, main: the goal-hidden bucket; `s58-t45` merged (calls 3, 5).
- t4 DONE, main: app-saved baseplates read as ground; THREEWAY rails and SPIRAL 6 merged (calls 6, 7).
- t5 DONE, main: D104's guard narrowed; the *switch, one marble* mark (call 8).
- t6 DONE, main (report only): what each leftover branch holds, thirteen picks for Colby.
- t7 DONE, main (report only): the conversion studied and rehearsed on a branch; nine calls for Colby.
- t8 DONE, main: the s59 night plan; the pillar-curve board `VL4BDE5IV2` and its control.
- t9 STOPPED: the `s58-t63` control render died twice for memory; kept as `archive/s59-t9`.
- t10 DONE, main: `task_check`, `close_check` and `make_record_index` work in both record shapes.
- t11 DONE, main: s59-t1's review fixes; the second-wait guard; exit 4.
- t12 DONE, main: a deliver test's fake readings fixed.
- t13 DONE, main: both marks travel into `night.json` and the printed hand-out.
- t14 DONE, main: `swap_evidence` cites two quotes the s58 close moved.
- t15 DONE, main: broken windows from s58 and the first night fixed.
- t16 DONE, main: the checker's unknowns ranked; ten boards uploaded; `s60-unknowns.json`.
- t17 STOPPED: the two-marble state search made merge-ready; closed on Colby's "sure" as `archive/s59-t17`.
- t18 DONE, main: no board, the CATCH-side premise did not hold; `rail_cells` raises on a rail not in line.
- t19 DONE, main: `night.json` stores round folders as relative paths.
- t20 DONE, main: five campaigns load by share link.
- t21 DONE, main: `probe_plate_boundary` and `probe_half_hole` load by link too.
- t22 DONE, main: two stale texts about the typed route fixed.
- t23 DONE, main: deliver refuses abbreviated flags.
- t24 DONE, main: `night_tokens` reads the transcripts of the account it runs under.
- t25 DONE, main: the control render hashed `6a0e12a3...`; `s58-t63` merged.
- t26 DONE, main on Colby's yes: the `not played` label.
- t27 DONE, main: the sidecar keeps both marks; `occlusion_census` reads `trail.LEVEL_RADIUS`.
- t28 DONE, main: `night_report` flags a code handed out by more than one round.
- t29 DONE, main: the pillar-top rule merged after its render (call 6, second half).
- t30 DONE, main on Colby's "buckket": a seen finish under a level goes in the bucket.
- t31 DONE, main (a note): why past boots died, a census of 17 dead boots.
- t32 DONE, main: follow-up boards; the day's step-down result read.
- t33 DONE, main through t37: each dead boot records its cause (morning item 4).
- t34 worker STOPPED, merged by the lead, ledger DONE: `not played` covers a play that never started.
- t35 DONE, main: why GraviTrax closes itself after a cold boot; the launch-settle probe.
- t36 DONE, main: the emulator-down check matches the process name.
- t37 DONE, main: the cause record's review fixes; an unjudged planted check is not a pass.
- t38 STOPPED: the first step rule, stopped on one out-of-scope test; carried into t45.
- t39 DONE, main: a basin's trail end is measured where the basin is drawn.
- t40 DONE, main: the second reviewer's three low findings on the cause record.
- t41 DONE, main: one `piece_point` for every reader.
- t42 DONE, main: eight generalization boards for the step rule.
- t43 DONE: the step rule on 14 boards; carried into t45.
- t44 DONE, main: the last eight step-shape boards.
- t45 DONE, main on Colby's "merge it": the step rule on 22 boards.
- t46 DONE, main: the last four judges and `score_trail_maps` read basins where drawn.
- t47 DONE, main (a note): how often a seen finish is verified while the rules disagree.
- t48 DONE, main: `session()` waits for the post-boot settle.
- t49 DONE, main: the s30 emulator mutation spec matches the code again.
- t50 DONE, main on Colby's "sure": the night stops on battery power.
- t51 DONE, main on Colby's "merge": `s58-t56` fitted onto main.
- t52 DONE, main: the state search's four branches closed as archive tags.
- t53 DONE, main: a last-frame finish is verified only when the rules say VALID (call 14).
- t54 DONE, main: the label correction file for five s58 codes (call 15).
- t55 DONE, main: hidden-goal twins, the study, 37 boards and a plan.
- t56 DONE, main: the proof night, planned and read.
- t57 DONE, main: `swap_evidence` finds its quotes in either record shape.
- t58 DONE, main (a note): what lanes would ask of traxgen.
- t59 DONE, main: the 750 second-marble courses; 12 boards and a plan.
- t60 DONE, main: a sample of the courses the step rule changed, 36 uploaded.
- t61 DONE, main: a fresh reviewer's five findings on the 12-19 merges, fixed.
- t62 DONE, main: the three twin misses are the reader's, not the marble's.
- t63 STOPPED, branch `s59-t63` (inside `s59-t78`): the reader fix; one question for Colby.
- t64 DONE, branch `s59-t64` (inside `s59-t77`): the corrected step rule.
- t65 DONE, main: the two-marble boards read; all 12 lose a marble.
- t66 DONE, main: three courses turned and played; the step sample played a second time.
- t67 DONE, branch `s59-t67` (inside `s59-t77`): the step rule narrowed to played shapes.
- t68 DONE, branch `s59-t68` (inside `s59-t78`): a guard on the reader fix's second rule.
- t69 DONE, main: 18 side boards; 30 of 32 open-side shapes now rest on plays.
- t70 DONE, branch `s59-t70` (inside `s59-t77`): the lower piece's side is part of a played shape.
- t71 DONE, branch `s59-t71` (inside `s59-t77`): the side probe works under the narrowed rule.
- t72 DONE, main: two over-long lines in the s30 mutation spec.
- t73 DONE, main: the turned probe's `--upload` leaves a finished manifest alone.
- t74 DONE, main: three probe tools read and record as the rest of the harness does.
- t75 DONE, main: the hand-out records say what they mean; repeats flagged by build.
- t76 DONE, main: stale text, a wrong type and working-directory paths on the render path.
- t77 STOPPED, parked, branch `s59-t77`: the step rule answers only in the played pad form. Unfinished.
- t78 DONE, branch `s59-t78`: the reader fix with three guards. Not merged.
- t79 STOPPED, parked, branch `s59-t79`: three control boards built and uploaded; the live half not run.
- t80 STOPPED, parked, branch `s59-t80`: a script that repoints the reader leaves it as found. Unverified as a whole.
- t81 DONE as built, branch `s59-t81`: deliver does not pick a build an earlier run handed out. Its review was cut off.

**Where the project stands.** Kept short on purpose (#110). The order is `plan.md`'s.

- Colby's ten s58 calls are all answered and built. The decisions are the fifteen `s59-*` files in `decisions/`.
- `deliver` and the night run end to end with no dead boot in 25 rounds. The night records each boot's power source and each dead boot's cause. Coverage after the proof night: 11 of 95 placements missing (s59-t56).
- On disk, 230 hand-outs are 220 distinct builds (s59-t81's census): 9 repeats under the same code and 1 under a new one. The fix is on branch `s59-t81`.
- **The step rule on main is wrong on its open half.** It calls a pad above an open side INVALID; all 12 such sampled courses played (s59-t60, t64). The error is the cautious way. The corrected rule is on branch `s59-t77`, unfinished: 14,588 of 4,654,469 one-rail search courses would move from INVALID to VALID and 280 to UNMEASURED (s59-t70).
- **The trail reader rejects some good level courses.** It splits one trail in two at a drop piece: 4 of the 40 courses the proof night's levels rounds played (s59-t56, inferred). The fix is on branch `s59-t78`: seven saved readings move from missed to finished and none another way, over 860 runs (s59-t78). It has no played control on its miss side yet.
- 750 search courses stay UNMEASURED: two marbles at one switch. All 12 boards that hold their layouts lose a marble, on both runs each (s59-t65). No rule is written.
- The reader does not count marbles. It read four two-marble runs as finished with one marble lost, and the app's burst fired on all 12 runs where one marble of two was lost (s59-t65). Also, `PVILXO5GEU`, a two-port course, is stored verified on one trail; it was not handed out (s59-t78). The rules stand in front of the first case only.
- Three more reader faults beside a raised launch pad, all the cautious way, named and not fixed (s59-t64, t66): a goal hidden behind the pad, a trail partly hidden by it, and a faint first stretch that makes the reader read the trail backwards.
- Hidden-goal twins: every hidden-goal course has a visible twin at 120, 180 and 240 degrees (s59-t55, offline). By the declared outcome twins verify nothing until the reader fix is decided (s59-t62).
- Unknowns boards answered once each, each for its own task and Colby's yes: rail-over `ZO4GOXNRB9`, catch-rail `IWG9UZCJCF`, bernoulli_right `R4TEGL8DMT` finished beside finishing controls (s59-t32).
- Dead boots: 11 of 17 on record began with the app closing itself after a cold boot; the harness now waits out the cause (s59-t31, t35, t48).

**Waiting on Colby.**

1. The push: main and the archive tags, GitHub's old branches deleted, pull request 1 closed. The command was given to him on 2026-12-21. The conversion's step 1 stays blocked until then.
2. The step rule: finish `s59-t77`, then his choice among three in s59-t64's report (merge the corrected rule, keep main's, or revert).
3. The reader fix: s59-t63's question. Are `T4345FD3PA`, `K2VFHAFPEO`, `3OF3VHZCM5` and `MH33G5AEOQ` four more false misses, or known misses? Then the merge of `s59-t78`, and label corrections for the four on his word. A played control (s59-t79) comes first.
4. `s59-t81`: merge after a fresh review, and whether an unreadable earlier record stops a run or is skipped.
5. Whether to write a rule that reads the 750 INVALID (s59-t65's note; it would hand out nothing new).
6. Whether verified should need as many trails as the rules launch marbles (trail, 2026-12-20 21:21).
7. Whether to rename the row flag `delivered` (s59-t75).
8. Whether `VJ4CM76ARU` and `GMLEHTJNTT`, never handed out, stay in the correction file (s59-t54).
9. Whether a night should try for a seen finish on `CATCH r4`, `SPIRAL rail end` and `THREE_ENTRANCE_FUNNEL rail end`, covered only by goal-hidden courses (#47, s59-t61).
10. An `unjudged` level miss that played: a pass, an alarm, or `check not loaded` as now (s59-t40). And s59-t1's "grader passed and no candidate played" rule, which tests only `no run` (s59-t40).
11. The twins note's proposal (`knowledge/docs/s59-hidden-goal-twins.md`), and deliver turning a hidden-goal candidate before upload (s59-t55).
12. Lanes: the seven questions in `knowledge/docs/s59-lanes-readiness.md` (s59-t58).
13. `screenshots/` (13 GB): the lead recommended freeing about 3.9 GB with no byte changed, and waits for his yes (trail, 2026-12-28).
14. Small ones: whether `height_pieces`' two `catch_*` boards should read `unread` and print the burst (s59-t74); the same `--upload` fix for `probe_step_sides` (s59-t73).

**Parked for s60.** Branches `s59-t77`, `s59-t78`, `s59-t79`, `s59-t80` and `s59-t81`, each with its report. `s59-t77` holds t64, t67, t70 and t71; `s59-t78` holds t63 and t68. Uploaded and not played: s59-t79's `VLVMWG9JOP`, `VAH3HF75RD`, `9YRNE5D4AI` (`scripts/night_plans/s59-ground-miss.json`). No s59 report records a play of the edge board `9JFXHJKODZ` (s59-t6). Next boards by s59-t16's ranking: the BERNOULLI straight rail, a DROP 6 above its CATCH, a SPIRAL on the plate. Owed from the conversion: step 8's offers (wording in `plan.md`, `project-instructions.md` and Part 2 that still names the old record files; the paste bundle in `project-instructions.md` reads `allostatik/log.md`, which is gone), then `STEP-DONE convert`. Next after the close: the Allostatik upgrade Colby asked for on 2026-12-28.

**Corrections to the record.**

- s59-t62's report and `s59-hidden-goal-twins.md` say deliver handed out the same build twice, for two pairs. Wrong: one code of each pair was played and never handed out (s59-t75). A `deliver.json` row's `delivered: true` means its label may be handed out; real hand-outs are the file's top-level `delivered` list.
- A reviewer's claim that `PVILXO5GEU` was handed out is wrong, the same trap (trail, 2026-12-22 08:31).
- s59-t47 called five s58 codes hand-outs. Three were (s59-t54).
- s59-t75 counted one build handed out under two codes. That is one of ten repeats: 230 hand-outs are 220 distinct builds (s59-t81).
- The planted level miss `9SJW2ZA42P` does drop its marble, which then stops on the ground one cell out of its turned CATCH. Earlier statements that it never drops (s59-t68's comment and note, a reviewer, s59-t79's goal) were wrong (s59-t79's builder; measured again on 39 runs in s59-t78).
- s59-t68's record said the two-marble hole is older than the fix and that the rules stand in front of it. Half the hole is s59-t63's, and the rules do not stand in front of a two-port pad (s59-t78).
- `measure_goal_points`' full run time is disputed, not measured: the lead said it never finishes; s59-t80's builder inferred about 13 CPU minutes.
- Colby was told on 2026-12-19 that the step rule "decides all 15" second-marble courses. True of the every-997th sample; the full walk leaves 750 (s59-t59). `s60-unknowns.md`'s "every shape in the sample is played" holds for that 80-course sample, not for the search (s59-t60).
- s59-t16's step-down shape was mislabelled: "pad 2 up beside a basin, 13 of 65" were closed basin sides; the board tested an open side, 3 of 65 (s59-t32). Its "second CATCH unknown" does not hold (s59-t18).
- The first step rule's boards were 9 refused and 13 finished, not 8 and 14 (s59-t64).
- "Sides no play has held": 5,564 and 6,832 are both right, for two meanings. 5,564 counts a refused board as a play; 6,832 counts only plays where the pad had another way out; after s59-t69 the second is 280 (s59-t70). s59-t69's "GOAL_BASIN side 2 is unplayed" should read: unplayed below a pad with another way out, refused twice below a pad standing alone.
- `s59-dead-boot-causes.md`'s guess at the A1 trigger, the switch to landscape, is refuted (s59-t35).
- The day night's round 12 (2026-12-18 13:09) was a dead boot the main session caused. Leave it out of any dead-boot count (s59-t36).
- The 82-minute stall on 2026-12-18 was a hibernation on battery, not load (trail, 17:19 and its correction).
- The proof night's first count read 172 handed out; 85 is right. Caught before it was told (trail, 2026-12-20 20:53).
- The labelled runs on disk were 244 on 2026-12-18, not 208 or 216 (s59-t38, t39). Coverage after s59-t61 was 158 verified of 161 handed out, not 153 to 150.
- The Mac's time zone link changed on 2026-12-20 at 17:36. Ledger and night times written before it are one hour behind those after (s59-t65).
- 2026-12-28: the Mac's cleanup emptied the session's `/private/tmp` scratch folder. No commit, branch or task worktree was lost; the task specs, the reviewers' scratch folders and s59-t79's overlay script are gone (trail).

**Folded elsewhere, and what was left out.** Fifteen decisions, twelve candidate observations and twenty-nine change files carry the settled items; `knowledge/docs/s59-fold-manifest.md` lists every *For the record* item and where it went. Tools and gotchas for `environment.md`, and the *Named, not fixed* items for `plan.md`, are in `knowledge/docs/s59-close-notes.md`. Left out of the record on purpose:

- Everything on the unmerged branches (the reader fix, the narrowed step rule, s59-t79, t80, t81). It is state above, not a decision.
- s59-t7's first candidate (a walkthrough's fixed forms met a record kept in the project's own forms). The conversion is done; it is feedback for Allostatik, not a pattern of this project.
- s59-t62's candidate about the reader's three fixed screen distances. It is a finding about the reader, and the reader fix owns it.
- s59-t65's four measured observations about the app and the reader (the burst cannot count marbles; `read_run` on two marbles; the judge's two "cannot tell" reasons; the red scatter where a marble is taken out). They are findings: the first two are above, the rest are in `knowledge/docs/s59-second-marble.md`.
- The five app-saved tracks the archived state search reads INVALID (s59-t17). The search is closed.
- Friction lines with no pattern behind them.

**Puzzles, s59's own.**

- Why does the app draw the stretch from a launch pad into a CANNON faint in some plays and solid in others (`XTTLUL934M`; `UYKOZ983K9` also holds a cannon)? *Worth chasing*: with the reader's three faults beside raised pads, as one task.
- Does a GOAL_BASIN's side 2 below a pad with another way out play like the 30 played shapes (280 courses)? The camera cannot read it as the courses stand (s59-t69, t70). *Worth chasing* only if the 280 matter.
- Do the two-marble layouts lose a marble elsewhere on the board too? Each was played at one place (s59-t65). *A question for Colby*, with his call on a rule.
- A marble that drops through a level and then misses on the ground, with its ground trail read apart from its stretch on top: no saved run has that (s59-t78). *Worth chasing*: s59-t79's boards, first live run of s60.
- Call 7's replays were played on 2026-12-18 and their judge files read "rule holds" on every test, 11 lines and no failing line (`screenshots/night/20261218-120339/round_02_judge.txt`, `round_03_judge.txt`; read by the fold agent and counted by the lead at the close). No task report says so. *History.*
- Can two marbles from one pad be drawn as one trail and read wrong under the reader fix? Open on paper only (s59-t78). *Worth chasing* with the reader fix's re-review.
- How long does a full `measure_goal_points` run take? Disputed, never measured. *Worth chasing*: one timed run on a quiet Mac before `s59-t80` merges.
