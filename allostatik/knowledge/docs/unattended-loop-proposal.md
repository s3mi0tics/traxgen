# The unattended loop: a proposal for Colby's five decisions

*s55-t44, 2026-12-01. Plan item 20. This is a proposal. Every decision below is Colby's. Nothing here is locked until a `decisions.md` row says so.*

## Why now

Plan item 20 was written in s40, before the loop existed in any form. It asked five questions and set one condition: the grader has to be honest first.

s55 changed what we know. Claude Code ran on the Mac overnight, from the evening of 2026-11-30 until 04:15. It ran 38 tasks with nobody watching. It booted the emulator 21 times. It built `scripts/deliver.py`, which does the loop's inner half in one command: palette in, search, upload, play in one boot, judge by trail, share codes out.

So this proposal does not start from a blank page. It starts from one night that worked, and asks what to keep, what to change, and what to decide before running it on purpose.

## What one round is

A **round** is one `deliver` run inside one task.

1. Pick a palette and settings (pieces, rails, levels, how many candidates).
2. `deliver` searches, uploads and plays the candidates in one boot.
3. It judges each by where the trail ends.
4. It hands out only the codes that finished by trail.
5. The task report records the declared outcome, the manifest path and the result.

A round takes about 4 to 7 minutes of wall clock. That is the spread of the eight s55 `deliver` folders, measured from file times on disk. Picking 8 two-rail candidates takes about 2 minutes of that (121 s, s55-t36).

**What s55's rounds produced.** Nine `deliver` manifests on disk, 52 candidates:

- 46 finished by trail and were eligible to hand out.
- 1 did not read by trail (`XW2JAT3SDX`, s55-t7; later shown to finish, #38).
- 1 had no run (a load that failed both tries).
- 4 were level courses the trail cannot read (s55-t37's fixed run). The burst said all 4 finished. None was handed out, because D117 says only the trail decides. That is #42.

And one run, s55-t37's first, played an empty board. The construction was wrong. A guard caught it (placement inactive), and t38 fixed the checker (#43).

## The grader, each round

The grader is the part that must not lie, because nobody is watching it.

**What it is today.** `deliver`'s rule: a code is handed out only if its trail ends in the goal, read with its own course file. The burst is a second opinion, printed beside it, never a decider.

**How good it is.** s55-t31 checked every s55 live run with a course file on disk: 70 runs. Where trail and burst both gave a verdict, they agreed 45 times out of 45. s55-t35 then found the one disagreement: a real finish whose burst came in one sparkle under the threshold. So the trail is the stronger check, and the burst can miss.

**What the loop adds on top.** Three things, each one cheap:

1. **A declared outcome per round.** Written before the run: "at least 6 of 8 finish by trail." Every s55 deliver run did this. Two declared outcomes failed in s55 and both taught something (s55-t2, s55-t26).
2. **The declared outcome is about the product's verdict, not a part of it** (#88). s55-t2 declared the trail reader's verdict and it matched. But `decide_finish`, the thing that actually hands out codes, turned two cases into false finishes. Declare what `deliver` prints.
3. **A control at the start of each boot, and a planted miss in each round.**
   - The control: `KN6F459ZR3` must render to its known hash (D115). If it doesn't, the boot is bad, and nothing in it counts.
   - The planted miss: one course built to fail, such as a goal rail turned one step (#81). If `deliver` would hand it out, the grader is broken. Stop.

   s55 did not do either of these on every round. It is the one real gap between what ran and what an unattended loop needs.

## What the loop optimises for

Once the grader is honest, the loop needs something to aim at. Otherwise it will hand out the same safe shape forever.

Candidates, in the order I'd rank them:

1. **The edges of a rule, before the search leans on it** (#87). s55-t15 found the app draws no rail into a goal rail. s55-t37 found two construction bugs on its first live run. Both came from spending one board on an untested extension. This is where a round learns the most per minute.
2. **Variety in what gets handed out.** The user story says "one or more" courses from a palette. A round should prefer courses unlike the ones already delivered: other launch pads, other pieces, other heights. `deliver` already spreads picks across pads (s55-t7).
3. **Other palettes.** Every s55 round drew from Colby's set, and all but one used the whole set. The user story's palette is "pieces I want to build with." A loop can draw palettes at random from the set and check that each one still yields codes.
4. **Bigger courses.** s55 ran 2 to 3 middle pieces. More pieces means more chances for physics to disagree with the checker. That is a finding when it happens.

Unmeasured pieces are not on this list. s55 measured every piece in Colby's set (log, s55). The next unmeasured pieces are outside the set, which is #35 and Colby's call.

## How a round is logged

Use what s55 already used. No new machinery.

- **One round is one task.** `TASK-OPEN` with its scope, before the first edit. Report in `knowledge/task_reports/`. `TASK-CLOSED` with its status.
- **The report holds the declared outcome, the manifest path, the codes handed out, and anything surprising.** s55-t35's report is a good model: about 25 lines.
- **Data stays on disk, not in the report.** `deliver.json`, the course files and the frames live under `screenshots/deliver/<stamp>/`. That folder is gitignored, so it isn't backed up.
- **Only the session close writes the shared record.** This rule held all night in s55. It is what makes a 38-task night readable in the morning.

One gap: s55's `deliver` runs inside a task have scope "none", because their output is gitignored. If those folders matter long term, one decision is whether to commit the manifests (small JSON) somewhere. Not urgent.

## The five decisions

### 1. Where the thinking runs

**Options.**

- **(a) Claude Code on the Mac, one long session.** This is what s55 did. It has adb, the emulator and the uploader in reach. Renders are a background command, not a handoff (environment.md, s41). *Cost:* the agent runs with the Mac's access. Its limits are the task routine's scope check and the rule against pushing. One long session also carries a growing conversation. s55's total token use was not measured, so that cost is unknown.
- **(b) The container on the Mac, renders through the door.** Built and proven in s39 (D090, D091). The agent can't touch the Mac outside the repo. *Cost:* the door takes a share code and returns a render. It does not upload, and it does not judge by trail with a course file. `deliver` would have to be split in two across the door. That is real work, and the door was built before trail judging existed.
- **(c) Scheduled cloud sessions.** *Cost:* a cloud session cannot reach Ravensburger to upload or run the emulator (environment.md, s40). It can only plan and read. Every round would need the Mac anyway.

**Recommended: (a), with the guards s55 proved, plus the two missing ones.**
Why: it is the only option that has run a real night. (b) is safer in principle, but it would rebuild `deliver` to answer a risk that s55 did not show. (c) cannot do the work.
What it costs Colby: trust in the agent on his Mac, held by the task routine and a short gate list (decision 3). If he'd rather not give that trust, (b) is the answer, and the door needs a `deliver` mode first.

### 2. How courses get uploaded

**Options.**

- **(a) `deliver` uploads directly from the Mac** (`traxgen.uploader.upload_course_with_retry`), as in s55. *Cost:* every candidate becomes a public share code on Ravensburger's server, whether it finishes or not. s55 uploaded at least the 70 courses s55-t31 counted, plus ring and rail boards. We don't know if they rate-limit or mind.
- **(b) Upload only through a separate Mac-side step that Colby runs.** The loop writes course files; Colby uploads a batch in the morning. *Cost:* the loop can't judge anything until he does. That defeats an overnight loop.
- **(c) Upload directly, with a cap per night.** As (a), with a hard number.

**Recommended: (c).** Direct upload is what makes the loop a loop. A cap is cheap insurance against a bug that uploads thousands. I'd set it at about 150 a night: twice what s55 used.
What it costs: if the cap is hit, the night ends early. That is the right failure.

### 3. Which gates stay Colby's

The task routine already lists four reasons to stop and ask (`workflow.md`, *Task routine*). s55 stopped on the second one at 04:15: every item left on the queue needed his call (#42).

**Options.**

- **(a) The s40 list:** harness changes, locking decisions, pushes, anything needing his hands.
- **(b) A narrower list:** decisions, pushes, his hands, and **changes to the grader**. Other harness code is free inside a task.
- **(c) A wider list:** (a) plus every new piece rule.

**Recommended: (b).** s55 changed harness code all night (`deliver`, the search, the checker), each change held by a declared outcome. That worked, and gating it would have stopped the night at t5. But two s55 failures were in the grader itself: the board-wide burst finishing an unread trail (s55-t2, #88), and a judge that skipped the layout guard (s55-t26, #86). Both were caught, but only because a declared outcome happened to cover them. A loop that edits its own grader can mark its own homework.

So the gate list I'd propose:

1. **The grader.** Anything that decides what gets handed out: `trail.py`'s verdicts, `decide_finish`, `judge_finish`, and `deliver`'s hand-out rule. (#42 is exactly this kind of change.)
2. **Locked decisions.** Writing or amending a `decisions.md` row.
3. **Pushes.**
4. **His hands:** a Mac restart, quitting apps to free memory, an app update, a sign-in.

What it costs: grader improvements wait for the morning. Given how rarely the grader changes, that is a small cost.

### 4. A finish line the loop cannot meet by copying corpus courses

The worry in s40 was a loop that "wins" by replaying real courses from the 640-course corpus. That risk is smaller now. `route_search` builds routes from measured piece rules and never reads the corpus. But "copying" has a cousin: handing out the same safe shape over and over.

**Options.**

- **(a) A count.** "N codes finished by trail." *Cost:* easy to meet with near-copies.
- **(b) Coverage.** Every piece in the palette appears in at least one handed-out course, at each rotation the search can place, with and without rails and height. *Cost:* needs a coverage table, a small script over the `deliver.json` files.
- **(c) Random palettes.** Draw K palettes from Colby's set. Each must yield at least one code finished by trail. *Cost:* some palettes may have no valid course at all, and the loop must tell that apart from failure (the search finds zero routes, before any render).

**Recommended: (b) and (c) together, with (a) only as a floor.**
A night "finishes" when every piece in the set has been in a handed-out course in every placement the search knows, and K random palettes have each produced a code. Corpus copies can't meet this, because the corpus wasn't built from these rules or palettes. Near-copies can't either, because coverage needs variety. I'd start K at 10.
What it costs: writing the coverage script, maybe one task. It also turns "is the night done?" into a question with a printed answer, which the stop rules need.

### 5. Budget and stop rules

**Options.**

- **(a) A time window only.** s55 ran to a set deadline (08:00) and stopped earlier on its own. *Cost:* doesn't catch a loop that burns resources or keeps failing.
- **(b) A time window plus resource caps and fail-stops.** *Cost:* a few lines of checks between rounds.
- **(c) A token budget.** *Cost:* s55's token use wasn't measured, so there is nothing to set it against yet.

**Recommended: (b).** The rules I'd propose, each from something that happened:

- **Window:** start and end times set at the open. The close must start in time to finish before Colby wakes (s55 called its own end at 04:15 for this reason).
- **Uploads:** at most 150 a night (decision 2).
- **Boots:** stop after **two dead boots in a row**. A retry inside the boot fixes the app's start, not the boot itself (#80). s55 had 1 dead boot in 21 (#21); two in a row means the Mac or phone is the problem.
- **Memory:** check `sysctl vm.swapusage` before each boot. Over 5 GB swap: stop and ask. s55-t7 used that line, and #70 shows what a starving Mac does.
- **Grader alarms, stop at once:** the control render fails its hash; a planted miss would be handed out; a round falls short of its declared outcome twice running.
- **Finish line met** (decision 4): stop and close.
- **Queue empty of things the loop may do alone:** stop and close. This is what actually ended s55.

Token budget: measure one night first, then decide.

## Failure modes, and what catches each

| What goes wrong | Seen in | What catches it |
|---|---|---|
| A boot where the app never starts (`monkey` launch timed out 6 of 6, load 9.45) | #21, s55-t8 | Retry inside the boot; two dead boots in a row stops the night (#80) |
| The build tutorial or a loading screen instead of a course | #21, s55-t17, s55-t26 | `load_course` refuses it (D102); retry |
| The Mac out of memory, so every boot fails | #70, s53 (#80) | Swap check before each boot |
| A burst-only course: levels, drops, catches, which the trail can't read | #42, s55-t37 (4 of 4 withheld) | `deliver` withholds them. Correct, but it means levels never get handed out until Colby decides #42 |
| A construction bug that plays an empty board | #43, #87, s55-t37 | Placement inactive is a failed run, not a miss. The loop should stop that shape, not retry it |
| A false finish from the product, not the part | #88, s55-t2 | Declare `deliver`'s verdict; plant a miss each round |
| A judge that skips its own guard | #86, s55-t26 | Grader changes are gated (decision 3) |
| A change that passes its own tests and breaks others | #85, s55-t8, s55-t18 | Full suite before any task that changes a library's output closes |
| A commit that runs after a failed scope check | #84, s54-t3 | `task_check` and commit in one `&&` chain |
| Agent worktrees under `.claude/worktrees/` counted as changed files | environment.md, s54 | Remove them once their branches are committed |
| A display sleep throttling the emulator | environment.md, 2026-08-10 | Run under `caffeinate -di` |
| An app update | D108, preflight | Auto-update is off; preflight refuses 2.8.1 |
| An orphaned child process eating memory for days | #70 (an 11-day `pytest`) | The close checks for stray `python` and `qemu` processes |

## What I'd do first, if Colby says yes

1. Decide #42, because it decides whether levels can ever leave the loop.
2. Add the per-boot control and the per-round planted miss to `deliver`. One task.
3. Write the coverage script for decision 4. One task.
4. Run one night under these rules, and measure its token use. That gives decision 5 its missing number.

## Sources

- `allostatik/log.md`, the s55 entry.
- Task reports s55-t2, t7, t8, t15, t17, t26, t31, t33, t35, t36, t37 in `knowledge/task_reports/`.
- `screenshots/deliver/` (9 manifests, 52 rows; counted 2026-12-01).
- `scripts/deliver.py`; `scripts/render_door.py`.
- `workflow.md` Part 2, *Task routine*.
- `observations.md` #21, #70, #80, #81, #83 to #88.
- `plan.md` item 20, #38, #42; `knowledge/environment.md`.
