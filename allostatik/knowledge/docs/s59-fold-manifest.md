# s59 close: where each *For the record* item went

Written at the s59 close (2026-12-28) by a fold agent and checked by the lead. `D:`, `O:`, `C:` and `LOG:` name a decision, observation, change file or the log entry `log/s59-outcomes.md`. The lines for `environment.md` and `plan.md` are in `s59-close-notes.md`.


Written by the fold agent, 2026-12-28. Nothing here is committed. Source: `for_the_record.md` (the lead's extraction), plus the six branch reports and s59-t41's own section, which the extraction lacked.

**Where things went, in short names:**

- `D:` a decision file in `allostatik/decisions/` (name without `.md`)
- `O:` an observation file in `allostatik/observations/`
- `C:` a change file in `allostatik/changes/`
- `LOG:` a section of `allostatik/log/s59-outcomes.md`
- `ENV-n`, `PLAN-n`: a line in this file's two appendices, for the files only the lead edits
- `left out:` not folded, with the reason

## The seven reports with no section in the extraction

- **s59-t41**: main's copy does have a *For the record* section (line 68 of the report). The extraction missed it. Folded below.
- **s59-t63, t64, t67, t68, t70, t71**: main's copy says `open`. Each finished report is on its own branch (`git show s59-tNN:<path>`), and each has a *For the record* section. Read and folded below as state, not as decisions.
- Also: main's copies of **s59-t77 to t81** say `open` too. The extraction took their sections from the branches.

## Every item, by task

### t1
- Swap stop replaced by Colby's rule; `--swap-limit-gb` gone; s58 `night.json` resumes -> D:s59-three-dead-boots-start-a-swap-wait; C:s59-d132-amended
- Call 2 done, `s58-t20` merged; handed-out level miss is an alarm, unplayed one a dead boot -> D:s59-each-dead-boot-records-its-cause
- A dead boot covers a deliver boot whose grader passed and no candidate played -> D:s59-three-dead-boots-start-a-swap-wait
- README line 57 stale -> left out: fixed by s59-t15 (its report says so)
- Question for Colby, dead boots not from memory -> D:s59-three-dead-boots-start-a-swap-wait (settled by s59-t11's guard and Colby's "for question 3 keep it.")
- Friction (`test_deliver.py` 157 s) -> left out: friction, no pattern. Next (merge) -> done

### t2
- Why round 3 placed no rail, round 6 replayed; rail rank; per-round seed; a plan may not set `--seed` -> C:s59-d130-amended
- Seeded tie-break draws GOAL_RAIL or GOAL_BASIN; 16 of 30 picks in the basin -> C:s59-d130-amended (the rule; the 16 of 30 stays in the report)
- Proposal: `not played` label -> D:s59-a-course-that-never-played-is-not-played (Colby's "yeds", built in s59-t26)
- Friction (load 121, swap 16.4 of 17.4 GB; `while kill -0` moved to background) -> C:s59-023-fired (host load); ENV-12
- Next: `night_report` could flag a code handed out by two rounds -> left out: built in s59-t28

### t3
- D134 amendment, calls 3 and 5 -> D:s59-a-hidden-goal-goes-in-a-bucket; C:s59-d134-amended
- D134 amendment, s58-t45: growth in a drop piece's column is never arrival -> D:s59-a-hidden-goal-goes-in-a-bucket
- `plan.md` #44 answered; `E6YBPSFZ9B` in the bucket; Colby's idea -> D:s59-a-hidden-goal-goes-in-a-bucket; PLAN-1
- `plan.md` #47: CATCH r4 courses go out unverified valid, `~` -> D:s59-a-hidden-goal-goes-in-a-bucket; PLAN-1
- Named: `night.json` `handed_out` without the mark -> left out: fixed by s59-t13
- Named: sidecar keeps no mark -> left out: fixed by s59-t27
- Named: `occlusion_census` own `LEVEL_RADIUS` -> left out: fixed by s59-t27
- Named: `eval_hidden_miss`'s two wrapper rules change nothing -> PLAN-2
- Friction (worktree has no `screenshots/`; Bash starts in main checkout; `git archive` export) -> ENV-5, ENV-6

### t4
- D124 gains a line -> C:s59-d124-amended
- D125 gains a line -> C:s59-d125-amended
- Call 6's row, baseplate half; pillar half waits -> D:s59-the-checker-reads-app-saved-baseplates-and-pillar-tops
- 0 of 674 then 1 of 674 (`QCRMPL7P75`) -> same decision
- Broken window: `tower_census` copies the checker's refusals; gap rule -> left out: gap fixed by s59-t15; the copy is in O:s59-half-of-one-rule-lived-in-each-module; the leftover imports -> PLAN-2
- Friction: `labelled_runs` reads the working directory -> left out: fixed by s59-t76 for a linked `screenshots/`; the no-folder case -> PLAN-2. Merge notes missed an import -> C:s59-104-applied. Memory -> C:s59-023-fired
- Next: pillar render -> done (s59-t29). Replay both boards -> played 2026-12-18, see *Could not place* 1

### t5
- D104, new wording -> D:s59-the-switch-guard-blocks-only-a-shared-switch; C:s59-d104-amended
- `plan.md` #27: state search stays on its branch until a generated course needs it -> same decision (since closed, Colby's "sure"); PLAN-1
- 1,346 marked VALID courses can be handed out; records do not store the mark -> same decision (stored since s59-t13)
- Broken windows: `AT_LAUNCH`, `probe_two_marbles`, `route_search` docstring -> left out: fixed by s59-t15
- Broken window: `_Walk._enter` loop before second-visit -> left out: `s58-t56`, merged in s59-t51, makes a circle through a switch UNMEASURED (in the decision). Not re-checked on main for this exact path: see *Needs Colby or the lead* 9
- Friction (`uv run --directory`; swap 15.9 of 16.4) -> ENV-5
- Next: deliver stores the mark -> done (s59-t13). A live two-marble board -> played as s59-t59's boards, LOG:Where the project stands

### t6
- Thirteen picks are proposals for Colby -> D:s59-a-closed-branch-becomes-an-archive-tag (his answers)
- Four reports had their close half only on a branch; copy `s58-t60`'s first -> D:s59-a-closed-branch-becomes-an-archive-tag (s59-t52 brought the closed reports to main)
- The `switch_state._prepare` fix lives only on `s58-t60` and `s58-t66` -> left out: the state search is closed; both are archive tags
- D119 still reads right (26, 0, 0, 2, 12) -> C:s59-d119-held
- Friction (`git show --output` wrote an empty file; `board()` 180 s) -> ENV-13
- Next: play `9JFXHJKODZ` -> LOG:Parked for s60

### t7
- Candidate: a walkthrough's fixed forms met the project's own forms -> left out: LOG:Folded elsewhere says why
- Candidate: three scripts hard-code old record names, tests use fixtures -> O:s59-git-rename-detection-hid-a-deletion
- `env -C <dir> <command>`; v0.5.0 is commit `2de58247f93f` -> ENV-5
- `plan.md` order step (2): nine calls, three scripts, lanes add 21,602 bytes -> D:s59-the-record-is-one-file-per-entry (done); PLAN-1 (lanes)
- Friction -> ENV-5. Next -> done

### t8
- Call 6's board `VL4BDE5IV2` and control `4AZJZQAS4C` -> D:s59-the-checker-reads-app-saved-baseplates-and-pillar-tops
- `scripts/night_plans/s59.json` -> ENV-1
- Under `--repeat` probe rounds repeat every cycle -> ENV-1
- The night runs from the main checkout (judges read `screenshots/`) -> ENV-2
- Friction -> left out: known gotcha

### t9
- No record item. Friction none. Next -> done by s59-t25. Its evidence -> C:s59-070-held

### t10
- Script fix for the conversion done -> D:s59-the-record-is-one-file-per-entry
- Candidate: git's rename detection hid a deletion -> O:s59-git-rename-detection-hid-a-deletion
- Step 8 edits: Part 2 names the old files; read-back pass describes `close_check` in old terms -> LOG:Parked for s60; PLAN-3
- `env -C <dir> <worktree>/.venv/bin/python -I <path>` -> ENV-5
- Friction (one heredoc; `-m` imports the other checkout; throwaway clone) -> ENV-5

### t11
- s59-t1's question settled: the second-wait guard -> D:s59-three-dead-boots-start-a-swap-wait
- Exit 4 for a plan run once ending on three dead boots -> same decision
- Window and cap checked before a wait -> same decision
- A deliver round's estimate counts three grader plays, about 13 minutes -> ENV-1
- Stop reason "dead boots" -> same decision
- Next: a night ending on the window or cap right after three dead boots still exits 0 -> ENV-1

### t12, t14, t19, t22, t23, t24, t49, t51, t52, t53, t57, t72
- No record items in these reports (friction "None", next "none" or a merge) -> LOG:Task reports, one line each. What t51, t52 and t53 did is in D:s59-the-switch-guard-blocks-only-a-shared-switch, D:s59-a-closed-branch-becomes-an-archive-tag and D:s59-verified-needs-the-rules-to-agree. t19's and t24's fixes take two lines off `plan.md` -> PLAN-1

### t13
- Call 8's row gains: the mark is stored and printed -> D:s59-the-switch-guard-blocks-only-a-shared-switch
- D134 amendment gains: `night.json` carries `goal_hidden` -> D:s59-a-hidden-goal-goes-in-a-bucket
- Named: sidecar keeps no marks -> left out: fixed by s59-t27
- Named: the reviewer's scripts put their own `tree` first on `sys.path` -> left out: scratch scripts, since emptied
- Friction, Next (9 affected test files not run) -> left out: later full-suite runs passed (trail 01:48, 03:59)

### t15
- Two `plan.md` *Named, not fixed* lines can come off -> PLAN-1
- s59-t1's, s59-t4's, s59-t5's notes done -> noted at t1, t4, t5 above
- Named: `tests/test_deliver.py` docstring -> PLAN-2
- Friction (an Edit named the main checkout by mistake, refused) -> left out: no harm, no pattern

### t16
- s58-t48's trigger has fired (15 of 4,668) -> O:s59-an-unmeasured-step-counted-as-a-join; D:s59-the-switch-guard-blocks-only-a-shared-switch
- Top unknown: a raised launch pad beside a lower piece (65 of 80) -> D:s59-a-raised-pad-beside-a-lower-piece
- Ten codes pinned in `plan_unknowns.py`; `s60-unknowns.json` -> ENV-1
- A second CATCH unknown -> left out: s59-t18 found it does not hold. LOG:Corrections
- Broken window: `rail_cells` loops forever -> left out: fixed by s59-t18
- Reading risk on step-down -> LOG:Where the project stands (reader faults beside a raised pad)
- Friction (sample takes about 270 s) -> ENV-1
- Next boards -> LOG:Parked for s60

### t17
- D104 wording "if Colby merges" -> left out: not merged; the search was closed on Colby's "sure" (D:s59-the-switch-guard-blocks-only-a-shared-switch)
- `plan.md` #27 -> PLAN-1
- Trigger read again (13 of 15 have no shared switch) -> O:s59-an-unmeasured-step-counted-as-a-join
- Five app-saved tracks read INVALID by the search -> left out: LOG:Folded elsewhere says why
- Companion edit to `test_audit_checker_corpus.py` -> left out: only needed by a merge that did not happen
- Broken windows (`switch_guard_census`; `_accepts` across an unmeasured step; deliver stores no "search decided" mark; two stale docstrings) -> `_accepts`: O:s59-an-unmeasured-step-counted-as-a-join; the docstrings: fixed by s59-t15; the other two: left out, they describe the archived search
- Friction (brief's two wrong counts) -> O:s59-briefs-carried-stale-figures
- Next (a play of `WMWNWAVAKC`) -> left out: the search is closed

### t18
- The second CATCH unknown does not hold (5 of 409, all tower courses) -> LOG:Corrections
- `rail_cells` raises -> left out: a fix, in the report
- Next (5 tower codes if a tower model is built) -> left out: stays in the report

### t20, t21
- Plan item 16, campaigns on `by_link=True` done -> C:s59-d094-amended; PLAN-1
- D094 says campaigns keep the typed route; none does -> C:s59-d094-amended
- Inferred: the link pattern has run live through deliver -> left out: inference, stays in the report
- Stale text in `run_sweep_queue.py` and `android.py` -> left out: fixed by s59-t22
- Still typed: `probe_finish_frames` without `--link` -> C:s59-d094-amended
- Friction (scope missed the test that drives the script) -> C:s59-069-fired
- Next: first live sweep on links -> PLAN-1

### t25
- Plan order step 4 done; `s58-t63` merged -> PLAN-1; LOG:What happened
- #70: swap near 0 went through first time -> C:s59-070-held
- A second device attached, `26021FDF6001SE`, never driven; D101 held -> left out as a change file (to save the start's bytes); ENV-9

### t26
- Rows before the merge say `rejected` with a reason -> D:s59-a-course-that-never-played-is-not-played
- Broken window: `eval_hidden_miss` `Table.row` type -> left out: typed as it returns by s59-t76; the unprinted fourth count -> PLAN-2
- Friction (open half named `RunLabel`) -> O:s59-briefs-carried-stale-figures

### t27
- Sidecar `finish` carries both marks; `SIDECAR_VERSION` stays 1 -> D:s59-a-hidden-goal-goes-in-a-bucket; ENV-3
- Broken window: `trail.py` comment "keeps its own copy" -> PLAN-2 (not re-checked on main)
- Next: print the marks on `render_course`'s `label:` line -> PLAN-2

### t28
- `night_report` prints `REPEAT:` -> ENV-3
- Friction (done check named the wrong night) -> O:s59-briefs-carried-stale-figures

### t29
- Call 6's second half -> D:s59-the-checker-reads-app-saved-baseplates-and-pillar-tops
- The audit's ladder loses its rung -> same decision

### t30
- D134 amendment, 6b -> D:s59-a-hidden-goal-goes-in-a-bucket (Colby's "buckket")
- Named: a clear-view seen finish verified without the rules -> left out: fixed by s59-t53, D:s59-verified-needs-the-rules-to-agree
- Friction (`--all` took about 5 minutes, not 15) -> ENV-3

### t31
- #70 should not be read as the cause without more readings (5.76, 7.28 against 5.55 to 6.86) -> O:s59-most-dead-boots-began-with-the-app-closing; C:s59-070-held
- New candidate: GraviTrax closes itself (21 of 21; 11 of 17; 4 recovered) -> O:s59-most-dead-boots-began-with-the-app-closing
- Plan item 20: a `cause` field needs the evidence file to name its boot -> left out: built in s59-t33

### t32
- s59-t16's step-down shape mislabelled -> LOG:Corrections
- The day night's step-down result (`UZZS7P4JUP`, `G8N55XYU7J`) -> D:s59-a-raised-pad-beside-a-lower-piece
- rail-over, catch-rail, bernoulli_right finished -> LOG:Where the project stands
- bernoulli_left `53BGHGUWAD` disagrees with itself -> left out: explained and fixed by s59-t39 (D:s59-a-basin-is-read-where-it-is-drawn)
- `s59-followup.json` -> ENV-1
- Friction ("a CATCH 7 lower" is 6; shared scratchpad) -> O:s59-briefs-carried-stale-figures

### t33
- Morning item 4's mechanism -> D:s59-each-dead-boot-records-its-cause
- Tonight's night: 4 A1 and 1 D3 -> left out: superseded by s59-t35's count
- Old records keep only a code's last try -> ENV-4
- `scripts.boot_cause`; evidence files carry `boot_started:` and `error_*:` -> ENV-3
- `night.json` rounds carry `cause` and `evidence` -> D:s59-each-dead-boot-records-its-cause; ENV-3
- Friction (heredocs ran) -> C:s59-028-fired

### t34
- The call: merge for a case with no recorded instance -> D:s59-a-course-that-never-played-is-not-played (the lead's call)
- The reviewer's rows are pale-button refusals -> same decision
- Broken window: `grade_planted_miss` passes a planted miss whose play never started -> left out: fixed by s59-t37 (D:s59-each-dead-boot-records-its-cause)
- Stale `_label` docstring -> left out: fixed by s59-t76
- `tests/test_render_finish.py:452` -> PLAN-2 (not re-checked)
- `eval_hidden_miss` fourth count -> PLAN-2
- Friction (done check from the reviewer's reading; chime not played) -> O:s59-briefs-carried-stale-figures

### t35
- The A1 guess is refuted; the trigger is the overlay (23/23, 29/29) -> O:s59-most-dead-boots-began-with-the-app-closing; D:s59-the-harness-waits-for-the-post-boot-settle; LOG:Corrections
- `environment.md` gotcha: the emulator runs its own adb commands after boot -> ENV-8
- A1 in 4 of the night's first 5 boots -> left out: detail, stays in the report
- Plan: run the probe; a harness task on FIX HOLDS -> done (trail 13:44; s59-t48)
- Friction (evidence folder grew 135 to 140) -> C:s59-105-fired

### t36
- Round 12 is a dead boot the main session caused -> LOG:Corrections; O:s59-most-dead-boots-began-with-the-app-closing; ENV-10
- Named: the s30 mutation spec's pgrep line -> left out: fixed by s59-t49

### t37
- Refines morning item 4 -> D:s59-each-dead-boot-records-its-cause
- Observation: a done check with two clauses one sequence could not meet -> O:s59-briefs-carried-stale-figures
- Observation: the brief said the branch lacked s59-t34 -> O:s59-briefs-carried-stale-figures
- Plan item 20 -> PLAN-1
- Next (a), (b), (c) for a reviewer -> left out: the second review ran (trail 13:46); its low findings went to s59-t40

### t38
- The step rule, on Colby's yes -> D:s59-a-raised-pad-beside-a-lower-piece
- `plan.md` item 2 (70,904; 56,036; 14,868) -> same decision; PLAN-1
- The s58-t48 trigger -> O:s59-an-unmeasured-step-counted-as-a-join
- Candidate: an UNMEASURED step counted as a connection -> O:s59-an-unmeasured-step-counted-as-a-join
- Labelled runs are 244, not 208 -> LOG:Corrections
- Friction (scope declared before `affected_tests`; `python <path>` imports the editable install; load 118) -> C:s59-069-fired; ENV-5

### t39
- A basin's trail end is measured where it is drawn -> D:s59-a-basin-is-read-where-it-is-drawn; C:s59-d117-amended
- Named (a), (b), (c) -> left out: (a) and (b) fixed by s59-t46, (c) by s59-t41
- Candidate: a goal point off by a fixed amount -> C:s59-098-fired
- Friction ("216 labelled runs"; editable install) -> O:s59-briefs-carried-stale-figures; ENV-5

### t40
- Refines s59-t37 -> D:s59-each-dead-boot-records-its-cause
- Observation: half of one rule in each module -> O:s59-half-of-one-rule-lived-in-each-module
- Plan item 20 -> PLAN-1
- Next: s59-t1's other rule tests only `no run`; the `unjudged` level miss -> LOG:Waiting on Colby 10

### t41 (from the report, not the extraction)
- Every reader places a basin through `piece_point`; 900 of 36,948 -> D:s59-a-basin-is-read-where-it-is-drawn
- Named (a), (b), (c) -> left out: (a) and (b) fixed by s59-t46, (c) by s59-t74
- Candidate: a scope list written from a different source than the goal -> C:s59-069-fired
- Friction (257 runs then 265) -> C:s59-105-fired

### t42, t43, t44, t45
- The step rule's reach, planned then played: 14 boards, then 22 -> D:s59-a-raised-pad-beside-a-lower-piece
- Merge-order notes (`Case.reads` set from the play) -> left out: done in s59-t43 and t45
- `plan.md` item 2: every pad-step shape in the 80-course sample is played -> same decision; LOG:Corrections (the sample, not the search)
- The branch to fast-forward is `s59-t45` -> done
- The trail decided at 4 and at 2 sparkles -> C:s59-d117-held
- `s59-generalize.json`, `s59-remaining-steps.json` -> ENV-1
- Friction (silent break git merged without conflict; done check's "16 cases"; "three conflicts") -> C:s59-104-applied; O:s59-briefs-carried-stale-figures

### t46
- s59-t41's (a) and (b) done; (c) stands -> left out: (c) fixed by s59-t74
- New named: `height_pieces --judge` reads with pads and goals only -> left out: fixed by s59-t74
- Amending s59-t41's row: every reader of a basin goes through `piece_point` -> D:s59-a-basin-is-read-where-it-is-drawn
- Friction (`measure_goal_points` did not finish; load 90) -> LOG:Corrections (run time disputed)

### t47
- The count for call 14 (0 hand-outs; 8 labelled; 20 probe-board runs) -> D:s59-verified-needs-the-rules-to-agree
- Named: a pad with no trail does not count against the run (`QUQF9P52HG`) -> PLAN-2
- Named: `OGIVHBFRK7` run 1, 4 trail ends where the eye sees 6 -> PLAN-2
- Five s58 hand-outs stored as verified -> D:s59-label-corrections-are-a-committed-file; LOG:Corrections (three were hand-outs)
- Friction (no index from a share code to its course bytes; scan scripts in scratch) -> O:s59-scratch-held-the-counting-scripts; PLAN-2

### t48
- Every `session()` waits for the settle -> D:s59-the-harness-waits-for-the-post-boot-settle
- The settle outcome is printed only -> same decision; PLAN-2
- s59-t35's gotcha still stands -> ENV-8

### t50
- A new D132 stop rule -> D:s59-the-night-stops-on-battery-power; C:s59-d132-amended
- `power_source`, `battery_pct`; exit codes -> same decision; ENV-3

### t54
- Two of the five were never handed out -> D:s59-label-corrections-are-a-committed-file; LOG:Corrections; LOG:Waiting on Colby 8
- `MZUAK96LU6` shows only with `--also` -> ENV-3
- `night_coverage` does not apply corrections -> left out: fixed by s59-t61

### t55
- `plan.md` #44, twins measured offline (25 of 25; 1,883) -> LOG:Where the project stands
- 73,896 level routes, about 18% hide their goal -> left out: stays in the note (`s59-hidden-goal-twins.md`)
- `XTXHVSYP2F`, `ASIDD278PF` -> left out: detail, stays in the note
- New unknowns the boards measure -> left out: the plays are read in s59-t62
- `scripts.probe_twins` -> ENV-3
- Named: the judge reads the newest run under `finish_frames/<code>` -> ENV-11
- Named: no control is a level fed by a rail -> LOG:Waiting on Colby 3 (controls owed)
- Named: deliver could turn a hidden-goal candidate -> LOG:Waiting on Colby 11
- Friction (task took 35 minutes of a 3-hour budget) -> left out: no pattern

### t56
- The proof night: 25 rounds, 85 handed out, 0 dead boots -> LOG:What happened; PLAN-1
- s58-t68's first two defects do not show -> C:s59-d130-amended; PLAN-1
- Candidate: ordinary rounds are a poor test of a rule changing 1 course in 83 -> C:s59-108-fired
- The reader splits one trail at a drop piece (4 of 40) -> LOG:Where the project stands
- `delivered: true` and the `delivered` list -> O:s59-delivered-has-two-meanings
- Coverage: 11 of 95 missing -> LOG:Where the project stands
- Friction (counting scripts had nowhere to live) -> O:s59-scratch-held-the-counting-scripts

### t58
- The readiness note; two builds before lanes -> PLAN-1; LOG:Waiting on Colby 12
- A decision to write on lanes day (D136's reason) -> left out: not settled until lanes day; PLAN-1
- `uv run --directory`; `.git/info/exclude` lines; the pinned-folder launch -> ENV-2, ENV-5
- Candidate: a Part 2 routine writes an upstream file -> O:s59-a-part-2-routine-writes-an-upstream-file
- Named: `workflow.md:64`; main 140 ahead -> O:s59-a-part-2-routine-writes-an-upstream-file; LOG:Waiting on Colby 1
- Friction (brief said the launch is in `environment.md`) -> O:s59-briefs-carried-stale-figures; ENV-2

### t59
- The correction ("decides all 15"; 750) -> O:s59-a-thin-samples-zero-read-as-none; D:s59-the-switch-guard-blocks-only-a-shared-switch; LOG:Corrections
- D104, no change (378 INVALID, 0 VALID, 372 open) -> D:s59-the-switch-guard-blocks-only-a-shared-switch
- Boards uploaded, plan written -> played, s59-t65
- `scripts.probe_second_marble`; trail colours; a pad's top hides a trail's start -> ENV-3, ENV-7
- Candidate: a thin sample's zero -> O:s59-a-thin-samples-zero-read-as-none
- Broken windows (probe over 1,000 lines; `read_run` cannot say which marble; ranking prints 0 with no sample size) -> PLAN-2
- Friction (heredocs ran; usage limit) -> C:s59-028-fired; C:s59-103-fired

### t60
- 737 changed in 32 shapes; 36 uploaded -> D:s59-a-raised-pad-beside-a-lower-piece (the plays' result)
- 10 of 32 shapes never played on a board; `s60-unknowns.md`'s claim holds for its sample only -> O:s59-a-thin-samples-zero-read-as-none; LOG:Corrections
- The 36 codes -> left out: they are in the report and `screenshots/step_sample/manifest.json`
- `scripts.probe_step_sample` -> ENV-3
- Named (manifest on this Mac only; needs commit `0cff52d`; newest-run judge; scratch `changed.json`) -> O:s59-scratch-held-the-counting-scripts; ENV-11

### t61
- Left alone: a correction keyed on code and stored label; battery percent never consulted -> D:s59-label-corrections-are-a-committed-file; D:s59-the-night-stops-on-battery-power
- Coverage 158 of 161; three placements covered only by goal-hidden courses -> LOG:Waiting on Colby 9; LOG:Corrections
- `read_run` keeps a seen finish under a level as no verdict -> see *Needs Colby or the lead* 5
- README "three labels" -> left out: fixed by s59-t75
- Two copies of the goal-hidden rule -> left out: fixed by s59-t75; O:s59-half-of-one-rule-lived-in-each-module
- 65 affected test files not run -> left out: later full-suite runs passed (trail, 2026-12-21 07:41: 3038 passed)
- Friction ("153 to 150") -> O:s59-briefs-carried-stale-figures

### t62
- The twins plan played (46 of 46; 5 of 5, 6 of 7, 13 of 13, 10 of 12) -> LOG:What happened; LOG:Where the project stands
- Twins verify nothing as the reader stands -> LOG:Where the project stands
- Do not reject `VJ4CM76ARU` or `TV7WBR7QUI` on the judge's line -> ENV-11
- Candidate: three fixed screen distances -> left out: LOG:Folded elsewhere says why
- Named: "deliver handed out the same build twice" -> LOG:Corrections (wrong)
- Named: the note's older sections say nothing has been played -> left out: kept as written, with a dated pointer
- The proposal is Colby's -> LOG:Waiting on Colby 11
- Friction (scripts could not be committed) -> O:s59-scratch-held-the-counting-scripts

### t63 (branch `s59-t63`)
- The reader fix, not merged -> LOG:Where the project stands; LOG:Waiting on Colby 3
- 773 runs, seven readings move -> LOG (the later figure, 860 runs, from s59-t78)
- The reader has rejected good level courses (0.3 and 0.4 px) -> LOG:Where the project stands
- A labelled miss from a deliver row is not a known miss -> C:s59-040-fired
- Stale labels if it merges; corrections on Colby's word -> LOG:Waiting on Colby 3
- Named: `UYKOZ983K9`'s cannon -> LOG:Puzzles
- Named: a pad drawn over its CATCH -> left out: s59-t78's first guard answers it, unmerged
- Controls owed -> LOG:Waiting on Colby 3
- Candidate: a done check naming a labelled list as ground truth -> C:s59-040-fired

### t64 (branch `s59-t64`)
- The corrected rule, on Colby's yes -> left out as a decision (unmerged); D:s59-a-raised-pad-beside-a-lower-piece says where it waits; LOG:Waiting on Colby 2
- `plan.md` item 2 counts (14,868; 4,636,525; 17,194; 750) -> LOG (the later counts, from s59-t70)
- The reader asks about a hidden goal only with a drop piece -> LOG:Where the project stands
- Three turned boards -> done, s59-t66
- Candidate: a board whose one unknown is the pad's only connection -> C:s59-026-fired
- 9 and 13, not 8 and 14 -> LOG:Corrections; O:s59-briefs-carried-stale-figures
- Named (`probe_step_sample` docstring; the plan's `declared` texts; six labelled runs; `label_run` docstring) -> PLAN-2; O:s59-a-probe-found-its-subject-through-the-rule
- Colby's choice, three options -> LOG:Waiting on Colby 2

### t65
- All 12 boards lose a marble; the 750 stay UNMEASURED -> LOG:Where the project stands
- A call for Colby: a rule that reads the 750 INVALID -> LOG:Waiting on Colby 5
- The burst fired on all 12 held runs -> LOG:Folded elsewhere (stays in the note)
- `read_run` reads four two-marble runs as finished -> LOG:Where the project stands
- The judge's two "cannot tell" reasons -> left out: LOG:Folded elsewhere says why
- The red scatter where a marble is taken out -> ENV-7
- A probe round's frames are under `finish_frames/<code>/run_N` -> ENV-3
- The Mac's time zone link changed -> LOG:Corrections; ENV-14; C:s59-023-fired
- Friction (heredocs ran; the saved walk lives in scratch) -> C:s59-028-fired; O:s59-scratch-held-the-counting-scripts
- Scratch tools list -> left out: the folder was emptied on 2026-12-28 (LOG:Corrections)
- Next (three small tasks) -> LOG:Waiting on Colby 5

### t66
- The three courses finish; nothing the rule calls valid was seen to miss in clear view -> D:s59-a-raised-pad-beside-a-lower-piece
- 35 of 36 read the same on a second play -> LOG:What happened (the plays); stays in the report
- A third reader fault (`XTTLUL934M`) -> LOG:Where the project stands
- The faint stretch into a CANNON -> LOG:Puzzles
- `probe_step_turned --judge second` -> ENV-3
- Friction ("a third play decides") -> O:s59-briefs-carried-stale-figures
- Next: one task for the reader's three faults -> LOG:Puzzles

### t67 (branch `s59-t67`)
- The narrowed rule, on Colby's yes -> left out as a decision (unmerged); LOG:Waiting on Colby 2
- Counts against main -> LOG (s59-t70's later counts)
- **A finding about main:** a closed side below a pad reads no connection at any fall and height; 1,338 of 2,344 two-rail sample courses are outside the played closed shapes and read VALID; the rails round can hand those out -> see *Needs Colby or the lead* 2
- **Reviewer's finding 6, on main:** a pad 6 above a CATCH, its only neighbour, reads VALID; measured from a raised CURVE, not a pad -> see *Needs Colby or the lead* 2
- Second plays -> s59-t66
- s59-t64's note corrected (one-rail search only) -> LOG:Corrections (with the 5,564 line)
- Candidate: tests that pin only the played points -> C:s59-087-fired
- Boards that would let the rule widen -> left out: stays in the branch's note
- Named (`probe_step_sample` docstring; `--played` takes about 5 minutes) -> PLAN-2

### t68 (branch `s59-t68`)
- The guard, not merged -> LOG:Where the project stands (s59-t78 replaced its 62.5 px limit)
- 773 runs, the same seven -> LOG (s59-t78's 860)
- The reader does not count marbles -> LOG:Where the project stands; LOG:Waiting on Colby 6
- Owed: a two-port level board -> LOG:Waiting on Colby 3
- A lead: the app draws each marble's trail in its own colour -> ENV-7
- s59-t63's question stands -> LOG:Waiting on Colby 3
- Candidates (known misses proved nothing; a fresh reviewer with drawn pictures) -> O:s59-a-check-on-a-rule-needs-cases-that-reach-it; C:s59-055-fired

### t69
- 30 of 32 open-side shapes played; no marble down the step -> D:s59-a-raised-pad-beside-a-lower-piece
- GOAL_BASIN side 2 unplayed -> LOG:Corrections (s59-t70's wording); LOG:Puzzles
- 6,832, not 5,564; now 280 -> LOG:Corrections; O:s59-delivered-has-two-meanings
- The judge's step count reads a few pixels (7 and 9 against 20) -> PLAN-2
- `scripts/probe_step_sides.py` -> ENV-3

### t70 (branch `s59-t70`)
- The rule with the side in the shape -> left out as a decision (unmerged); LOG:Where the project stands (14,588 and 280)
- s59-t69's line should read -> LOG:Corrections
- 5,564 and 6,832 are both right -> LOG:Corrections
- A task must declare `probe_step_sides.py` with the merge -> left out: done on the branch by s59-t71
- Candidate: "played" needs its kind named -> O:s59-delivered-has-two-meanings
- Named (`plan_unknowns.Shape`; `PLANS` note; `audit_checker_corpus --generated` not run) -> left out: branch-only, stays in its report

### t71 (branch `s59-t71`)
- The probe works under the narrowed rule; merges with `s59-t70` -> LOG:Parked for s60 (`s59-t77` holds it)
- s59-t69's way of reading a join reads no connection under the narrowed walk -> O:s59-a-probe-found-its-subject-through-the-rule
- Candidate: a probe that finds its subject through the rule -> O:s59-a-probe-found-its-subject-through-the-rule
- Named: `--upload` rewrites its manifest -> LOG:Waiting on Colby 14 (s59-t73 fixed the turned probe's)
- Friction (`task_check` cannot tell this task's edits from a carried branch's) -> PLAN-2

### t73
- `probe_step_sides --upload` has the same defect -> LOG:Waiting on Colby 14
- `XTTLUL934M` stands under (d): missed, missed, finished; the call is Colby's -> LOG:Where the project stands (the third reader fault); LOG:Puzzles
- The plan file still says "a third play decides", pinned -> left out: a record of what was declared
- 2 mypy errors, older -> PLAN-2
- Not covered: an upload that succeeds while the run dies before `save` -> PLAN-2
- Friction (`affected_tests --run` starts a worker per core) -> ENV-6

### t74
- s59-t46's two items done -> noted at t46
- New named: `height_pieces --judge` gives no verdict on its 13 level boards; two `catch_*` verdicts are not findings -> ENV-11; LOG:Waiting on Colby 14
- New named: `use_map` reloads `traxgen.trail`; `collect` leaves `IN_GOAL_PX` at infinity -> LOG:Parked for s60 (s59-t80, unmerged)
- New named: `read_run`'s docstring count is stale (5, 3, 2 today) -> PLAN-2
- `finish_record`'s `results.json` shape -> ENV-3
- When s59-t68 merges, two judge lines change a trail's name -> left out: about unmerged work, stays in the report

### t75
- The two meanings of `delivered` -> O:s59-delivered-has-two-meanings; ENV-4
- `night_report` prints `REPEAT: the same tiles and rails under N codes` -> ENV-3
- Correction to s59-t62 -> LOG:Corrections
- One build under two codes; fourteen builds qualified under two or more -> LOG:Corrections (s59-t81's fuller count)
- Named: the cause (titles; nothing stops a replayed route) -> LOG:Where the project stands (s59-t81)
- Named: `night_report` reads one night -> PLAN-2
- Named: a row does not hold where a level stands (1,548 of 5,904) -> PLAN-2
- Named: two correction entries for codes never handed out -> LOG:Waiting on Colby 8
- Candidate: a report that reads a live folder -> C:s59-105-fired
- Friction (`git diff main` lists other tasks' files once main moves) -> ENV-6

### t76
- `SETTLE_SECONDS` is gone from code; `environment.md` names it twice, `plan.md` item 16's title once -> ENV-15; PLAN-3
- Comments and two tests still name it -> PLAN-2
- Part (e) does not cover a checkout with no `screenshots/` -> PLAN-2
- `load_course` cannot raise `OracleFrameError`; its closing check is dead -> PLAN-2
- `eval_hidden_miss.print_runs` drops a `not played` count -> PLAN-2
- One older mypy error -> PLAN-2
- Other paths still read from the working directory; `occlusion_census` short by 9 from another folder -> PLAN-2
- `labelled_runs()` takes an optional `root` -> ENV-3
- Friction ("the specs' own test" opens no spec) -> C:s59-063-fired

### t77
- Stopped unfinished; the step rule is not merged -> LOG:Parked for s60; D:s59-a-raised-pad-beside-a-lower-piece

### t78 (branch `s59-t78`)
- The two rules with three guards, not merged -> LOG:Where the project stands
- No saved reading moved: 860 runs, seven from main's -> LOG:Where the project stands
- Correction to s59-t68's record -> LOG:Corrections
- Named: `PVILXO5GEU` stored verified on one trail, not handed out -> LOG:Where the project stands; LOG:Corrections
- Named, older: a marble stopping inside the 31.2 px band reads cannot tell, then unverified valid -> see *Needs Colby or the lead* 6
- Named: `android._read_trail` does not mark a goal under a level as hidden -> see *Needs Colby or the lead* 6
- Open: a marble that stays up within 50 px while a patch from the CATCH reaches a goal reads finished (drawn only) -> left out: branch-only, stays in its report
- Correction: `9SJW2ZA42P` drops its marble -> LOG:Corrections
- Owed: a played ground miss; s59-t79's boards -> LOG:Parked for s60; LOG:Puzzles
- The 62.5 px limit sat on a cluster of real ends -> O:s59-a-check-on-a-rule-needs-cases-that-reach-it
- Mutation review: 12 of 17 survivors now fail a test -> left out: branch-only, stays in its report
- Four candidates -> O:s59-a-check-on-a-rule-needs-cases-that-reach-it
- Friction (a stopped mutant pass left a wrong version in `trail.py`, caught by `git diff`; scripts in scratch) -> O:s59-scratch-held-the-counting-scripts; ENV-6

### t79
- No played control yet; boards uploaded -> LOG:Parked for s60

### t80
- Unmerged and unverified; run time disputed -> LOG:Parked for s60; LOG:Corrections

### t81 (branch `s59-t81`)
- deliver's picks depend on the records under its root -> left out as a decision (unmerged); LOG:Where the project stands
- Leaving out one pick can change later picks; the stderr count -> left out: branch-only, stays in its report
- 10 of 230 hand-outs repeated a build -> LOG:Corrections; LOG:Where the project stands
- README and `environment.md` do not say a build goes out once -> left out: true only after a merge
- A broken earlier record stops a plain run -> LOG:Waiting on Colby 4
- Friction (load 240 to 340; usage limit) -> C:s59-023-fired; C:s59-103-fired

## Needs Colby or the lead

Items I did not write as decisions because I could not show they are settled, and findings about **main** that sit only in branch reports.

1. **Call 7's replays.** Colby's "yes" came with "each board replayed once". The rules merged first (trail 03:40, "morning item 11"). No morning answer and no task report records the replay. I read `screenshots/night/20261218-120339/round_02_judge.txt` and `round_03_judge.txt`: every test of `RODC9VKI8M`, `VNDQ7FUKNG`, `8O8UQ8QA4R` and `984PBD5KZV` reads "rule holds", and each code's `run_1/frames.json` is dated 2026-12-18 12:08 to 12:12. I put that in the two amendment files, marked as read at the close. Please confirm or strike it.
2. **Two findings about main in s59-t67's branch report.** (a) Main reads a closed side below a pad as no connection at any fall and height; 1,338 of 2,344 two-rail sample courses are outside the played closed shapes, read VALID, and "the night's rails round can hand those out". (b) Main reads a pad 6 above a CATCH, its only neighbour, as VALID, measured from a raised CURVE, not a pad. Neither is in the decision's text beyond "generalized to every lower piece and height". They may deserve a line in `plan.md` or a stop on rails rounds until the step rule is decided.
3. **The mandate of 2026-12-19** ("Go ahead and do anything that's reversible"; pushes and new rules for what counts as verified stay Colby's). The trail calls it "widened for the night". I did not write it as a standing decision.
4. **"No CPU-heavy workers while the emulator runs"** (trail 17:19, restored after the stall). The lead's working rule, and the stall's real cause was the battery. Not written as a decision. If it is standing procedure it belongs in Part 2's Working notes, which is not mine to edit.
5. **s59-t61's question:** `read_run` keeps a seen finish under a level as no verdict; since s59-t53 `label_run` asks the rules, so could such a finish verify on a VALID course? Colby's "buckket" (6b) answers it as things stand. Not listed as open in the log draft's numbered list beyond this note; add it if you read it as still open.
6. **Two named defects on main from s59-t78's report**, older than the branches: a marble that stops inside the 31.2 px band without dropping reads unverified valid on a VALID course (drawn only); `android._read_trail` does not mark a goal under a level's plate as hidden, so the `finish` a render reports differs from `read_run`'s (read from the code, not run). I put both in PLAN-2.
7. **The start's headroom.** With these drafts the index is 34,566 bytes and the start 176,691 of 177,913: 1,222 bytes left. Any growth in `environment.md` at this close will pass the ratchet. Either trim, or record a new figure with Colby's yes. Cheapest trims if wanted: drop `C:s59-083-applied`, `C:s59-044-applied`, `C:s59-d119-held` (about 60 bytes of index each), or `O:s59-half-of-one-rule-lived-in-each-module` and `O:s59-a-probe-found-its-subject-through-the-rule` (about 150 each).
8. **Numbering.** You asked for decisions numbered on from d137 and observations from 110. The folders' READMEs say a new entry's name starts with its session, and the index sorts and cites by that name, so I named them `s59-...` and gave them no number. Say if you want numbers in the text as well.
9. **s59-t5's fourth broken window** (`_Walk._enter` checks for a loop before the second-visit check). I took `s58-t56`'s merge to answer it. I did not check that exact path on main.
10. **A d101 `held` change file** (the serial pin kept the harness off the USB phone `26021FDF6001SE`, s59-t25) is a fair event that I left out to save bytes.

## Could not place

1. The call-7 replay reading has no report to cite (item 1 above).
2. Friction about the pstack playbook wanting a todo list beside the work (s59-t74): no home; it is about a plugin, not this project.

## Reports that contradict each other

- **Hand-outs.** s59-t47 and s59-t62 count by the row flag; s59-t54, t56 and t75 count by the list. The list is right (LOG:Corrections).
- **Repeats.** s59-t75: one build under two codes. s59-t81: 10 of 230 hand-outs repeat a build. Both right; t75 saw only the new-code kind.
- **`9SJW2ZA42P`.** s59-t68's note and a reviewer: its marble never drops. s59-t79's builder and s59-t78: it drops, then stops on the ground. The second is measured (39 and 41 runs).
- **The two-marble hole.** s59-t68: older than the fix, and the rules stand in front. s59-t78: half of it is s59-t63's, and the rules do not stand in front of a two-port pad.
- **Sides no play has held.** s59-t67: 5,564. s59-t69: 6,832. s59-t70: both right for two meanings.
- **GOAL_BASIN side 2.** s59-t69: unplayed. s59-t70: refused twice below a pad standing alone, unplayed below a pad with another way out.
- **Step boards.** A brief and s59-t64's open half: 8 refused, 14 finished. s59-t45 and t64: 9 and 13.
- **Labelled runs.** Briefs: 208 and 216. `labelled_runs()`: 244 (s59-t38, t39), then 260 (s59-t41), then 488 with `score_trail_maps` reading from the root (s59-t76). These are different days and, for the last, a different reader of the folder; I did not reconcile 260 and 488.
- **Runs scanned for the reader fix.** s59-t63 and t68: 773. Their reviewer: 839. s59-t78: 860. Different days.
- **The step rule's reach.** s59-t45: every pad-step shape in the sample is played (80 of 80). s59-t60: 10 of 32 shapes in the every-97th sample were never played on a board.
- **`measure_goal_points`.** The lead: never finishes. s59-t46: "did not finish" inside its budget. s59-t80's builder: about 13 CPU minutes, inferred. Disputed, not measured.
- **Agent shells.** Briefs and `environment.md`: compound commands and heredocs are refused. s59-t33, t37, t44, t58, t59, t60, t65: they ran. s59-t7: `cd` chains were refused.
- **Trail times.** The trail's last rows are out of clock order (06:40, 06:58, 07:19, 07:35, 08:27, 08:16 after 08:52), and the zone changed on 2026-12-20. Dates in my files come from the row's own words where it names a day.
