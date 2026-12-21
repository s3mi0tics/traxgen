# s59-t65 — the two-marble boards played: what they showed (reading and a note, no checker change)

**Status:** DONE

**In one paragraph:** The 24 plays of s59-t59's 12 two-marble boards were read three ways: the judge's lines, every run's frames by eye, and a pixel count per trail colour. Every board lost a marble, in both runs. On the six held boards the far marble reached the goal, and the near marble stopped at the lever and never got through. On the six backward boards the two marbles met head-on past the switch, and neither reached the goal. No run put both marbles in the goal, and no board's two runs ended differently. The 12 boards hold every layout among the 750, so if a layout plays the same wherever it sits on the board, all 750 are misses and none is a finish. The note now says so, with two candidate rules set out for Colby and none decided.

## Open (written before the work)

- **Goal:** Read the night's plays of s59-t59's 12 two-marble boards (night record 20261220-031251, 24 plays, all loaded) against the outcomes that plan declared, look at the frames wherever the judge says cannot tell or the two runs differ, and write what the boards showed into the note: which of the three predicted behaviours (held, passed, backward) the app showed on each board, what that says about the 750 undecided courses, and what is still unknown.
- **Scope:** `allostatik/knowledge/docs/s59-second-marble.md`
- **Budget:** one agent, no live run, no uploads; about 90 minutes
- **Done check:**
  1. *Step:* read round_01_judge.txt, round_02_judge.txt and each board's frames; add a section "What the boards showed (played 2026-12-20)" to the note
  2. *True after:* the note has a table of all 12 boards (code, what was declared, what each of the 2 runs read, by eye where the judge could not tell); it says per group whether the app did what the state search predicted; it says how many of the 750 courses the result speaks to and which way; every claim is labelled measured, inferred or guess
  3. *Miss cases:* a cannot-tell reading counted as a result; a board judged from the burst alone; a claim about all 750 resting on boards of one hand (left or right switch) or one goal kind; the two runs of a board reported as agreeing without both being read; a rule proposed and written as if decided
  4. *Reads:* screenshots/night/20261220-031251/night.json and round_0*_judge.txt and round_0*_probe.json; the boards' frames under screenshots/; scripts/probe_second_marble.py for what each board is; the plan scripts/night_plans/s59-second-marble.json for the declared outcomes
  5. *Check:* the table's rows are 12 and its runs 24, each naming the judge line it came from; every by-eye reading names its frame file; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run: the plays happened on 2026-12-20 under the outcomes declared in scripts/night_plans/s59-second-marble.json

## Close

- **What happened:**
  - **The frames.** `night.json` lists each run's folder: `screenshots/finish_frames/<code>/run_1` and `run_2`. Each run's `frames.json` equals the night's own record of it (`round_01_probe.json`, `round_02_probe.json`), 24 of 24, so the frames on disk are the night's. Every run's play button read active, and none recorded an error.
  - **The judge.** It read 16 of the 24 runs and said "cannot tell" on 8. Held: 8 runs read near marble outside, far marble in the goal, and 4 cannot tell. Backward: 8 runs read both outside, and 4 cannot tell.
  - **By eye.** All 24 runs were looked at as enlarged crops of their frames, the first frames and the last frame of each, and more frames where something moved late.
  - **Held half, 6 boards, 12 runs.** The near marble stands against the lever in `after_00.png` while the far marble is still one piece short of the switch. The far marble sits in the goal by `after_02.png`. The near marble never gets through. On `7A24BZEBQ7` run 1 the lever is tilted in `after_01.png` as the far marble passes, the near marble moves further in and comes back, and the app removes it with a red scatter in `after_09.png`. The same removal shows in `after_18.png` of `PKXDWBR8O7` run 1 and `XDCRT4KEWP` run 1.
  - **Backward half, 6 boards, 12 runs.** The near marble passes the switch and leaves by the stem. It meets the far marble head-on, at the second curve on the two `_04` boards and on the flat rail on the other four. Neither gets past. The app removes both. The far marble never reaches the switch.
  - **The count.** Held: in the last frame the far marble's colour has 329 to 767 px within 45 px of the goal's point, and the near marble's colour has none, on all 12 runs. Backward: no trail-coloured pixel comes within 45 px of the goal's point in any frame of any run, and the nearest is 69 px.
  - **The 8 runs the judge could not tell** have two causes, both in the judge. On `PKXDWBR8O7` and `P3V3PFB7OJ` the lever ends lying over the far trail and cuts it, and the judge follows only the larger piece. On `K6LRC5IOFO` run 2, `VGB4GX2NIP` both runs and `ZNXHXQ78JY` run 1, both trails end where the marbles met, and the judge gives both marbles to one side of the pad.
  - **The 750 by shape.** The walk s59-t59 saved was grouped by shape. Each of the 12 shapes holds one layout, with the pad on 59 to 65 different cells. Each board has its shape's one layout. So the boards cover every switch hand, goal kind and pair of pad sides among the 750, and they do not cover where the layout sits.
  - **The note.** One new section, *What the boards showed (played 2026-12-20)*, and one pointer line under the first paragraph. 185 lines added, none removed.
- **What changed:** `allostatik/knowledge/docs/s59-second-marble.md` and this report. No code, no test, no upload, no play.
- **Evidence:**
  - `s59-t65: in scope -- 2 files changed since open commit 1f23557, all declared` (`uv run python -m scripts.task_check s59-t65`, run after this report was written).
  - The done check, as a scratch script against the note: `12 rows, 24 runs with a judge line; 0 problems`. It checks that each run's cell names a judge line, that the line is that board's run and says what the cell says, and that every frame file a row names exists. Five wrong copies of the note fail it: a wrong line, a wrong reading, a missing frame, a dropped row, a run with no line.
  - `git diff --stat` on the note: 185 insertions, no deletion.
  - The burst: `finished` on all 12 held runs and `not_finished` on all 12 backward runs (`finish` in each `frames.json`).
  - The shapes: `750 rows; 0 with no shape read; 12 shapes; sum 750`, each shape `1 layout(s) relative to the pad`, each board `has the shape's one layout`. `--census --rows` on the same saved walk prints the note's totals again.
  - No suite run. No code changed.
- **Decisions made inside the task:**
  - All 24 runs were read by eye, not only the 8 the judge could not tell, because the done check's miss cases include two runs reported as agreeing without both being read.
  - A third reading was added, a pixel count per trail colour near the goal, with the judge's own colour test and the trail reader's own in-goal distance. It keeps a by-eye reading from being the only evidence on the 8 runs the judge could not tell.
  - The tools stayed in the session scratch folder, because the task's scope is the note.
  - One pointer line was added under the note's first paragraph, because an earlier section still says "Nothing has been played". No earlier line was changed.
  - The per-shape counts were read from the walk s59-t59 saved (`/private/tmp/claude-501/s/526551741206/scratchpad/t59/walk_by_script.json`), not from a new 12-minute walk.
  - Judge lines are named by file line number (`H2`, `B2`), because the judge files carry no line ids.
  - The standard trail reader's reading of four held runs as finished was named in the note and here, and not fixed.
- **For the record:**
  - **Where things stand (log.md).** The 12 second-marble boards were played on 2026-12-20, twice each. All 12 lose a marble: on the held half the near marble (the far marble reaches the goal), on the backward half both. No run finished with both marbles, and no board's two runs differed. The 12 boards hold every layout among the 750. Each layout was played at one place on the board. The 750 are still UNMEASURED in the checker. The note is `allostatik/knowledge/docs/s59-second-marble.md`, section *What the boards showed*.
  - **A call for Colby, not a decision.** Whether to build a rule that reads the 750 INVALID. Two candidates are in the note with what speaks for and against each. A rule would add no course that can be handed out: `route_search._is_valid` keeps only VALID courses.
  - **An observation, measured.** The app's finish burst fired on all 12 held runs, where one marble of two was lost. The burst cannot count marbles.
  - **An observation, measured.** `traxgen.trail.read_run` reads the four runs of `PKXDWBR8O7` and `P3V3PFB7OJ` as finished, "1 of 1 trails end in a goal", with one marble of two lost. It does not tell marbles apart by colour. The checker refuses these courses, and `read_run`'s docstring says a seen finish is also put to the rules since s59-t53, so this matters only for a two-marble course that the rules pass and the app plays another way. I did not check whether the record already holds this.
  - **An observation, measured.** `probe_second_marble --judge` says "cannot tell" for two reasons that are not about the app: a lever lying over a trail cuts it and only the larger piece is followed, and two trails that end at one meeting place are both given to one side of the pad.
  - **An observation about the trail (by eye, 3 held runs and all 12 backward runs).** The app draws a red scatter, in some frames with a red hexagon, where it takes a marble out of a run. The marble is gone in the next frame. `environment.md` knows the red hexagon (#30) as a miss signal.
  - **Environment.** A probe round's frames are in `screenshots/finish_frames/<code>/run_N`, and `night.json` lists them per round under `frames`.
  - **A broken window, outside this task.** The Mac's time zone link, `/etc/localtime`, is dated 2026-12-20 17:36 and points at `America/Denver`. The night's own times (`night.json`, the folder name `20261220-031251`) are one hour behind the times the same files show now. So the Mac's zone changed after the night. (the link's date is measured, the cause is inferred) Ledger and night times are local times with no zone, so lines written before and after that change are an hour apart.
- **Friction:**
  - The brief said the worktree's shell refuses compound commands and heredocs. They ran here, as s59-t59's report also found. Small patches went through heredocs.
  - The first version of the scratch timeline tool guessed which trail colour is the near marble, from the young trail's distance to each first piece. The guess was wrong on most boards. The guess was removed and the colour was set by eye per board. No figure in the note used the guess.
  - The saved walk of the 750 lives only in the session scratch folder. A restart of the Mac loses it, and walking again takes 12 minutes.
  - The task routine's text was clear. Nothing in it was unclear, missing or wrong for a read-and-write task.
- **Scratch tools** (not committed, in `/private/tmp/claude-501/s/526551741206/scratchpad/t65/`):
  - `sheet.py`, `batch.py`, `batch2.py`: enlarged crops of a run's frames, laid side by side, with each frame's file name and time. The images are in `sheets/`.
  - `runs.py`: one line per run from the night's probe records, compared with each `frames.json`.
  - `timeline.py`, output `timeline.txt`: per frame, the pixels of each trail colour, near the goal and near the switch.
  - `figures.py`: every figure the note cites, printed from the files.
  - `whyuntold.py`: the judge's own steps on a run's last frame.
  - `shapes.py`: the 750 by shape, from the saved walk.
  - `standard_reader.py`: `traxgen.trail.read_run` on all 24 runs.
  - `check_note.py`: the done check against the note.
- **Next:** Colby's call on a rule, from the note. Three small tasks are open if he wants them: a probe round for the same layouts elsewhere on the board (4 uploads, 8 plays, about 7 minutes), a judge fix tested on these saved frames with no play, and a test of `read_run` on two marbles whose trails touch.
