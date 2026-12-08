# s58-t35 — the README's status paragraph, brought up to s58

**Status:** DONE

**In one paragraph:** The README's Status section now says what traxgen does tonight. `scripts.deliver` hands out share codes under D134's three labels, and the section says what each label means and what the play button does not mean (#57). `scripts.night` runs rounds unattended under D132's stop rules, and the first night's numbers are stated with their task reports. The old "Not yet" list named the spiral, drop, catch, funnel and cannon, which s55 measured, so it now names what is still missing. Quick start gained the `deliver`, `night` and `night_report` commands. The attribution header and the License and Acknowledgements tail are byte-identical to before.

## Open (written before the work)
- **Goal:** The README's Status section says what traxgen does today: a palette in, labelled share codes out (D134), every piece in the PRO Vertical Starter-Set measured, and a night runner that runs the loop unattended (triggered review: a milestone completed).
- **Scope:** `README.md`.
- **Budget:** 30 minutes, no renders.
- **Done check:**
  1. *Step:* rewrite the Status section and add the night runner's command to Quick start, from `plan.md`'s current state and tonight's task reports.
  2. *True after:* every claim in the section is true at this commit and names its evidence or command; murmelbahn credit and the no-endorsement wording stay (`.cursorrules` attribution).
  3. *Miss cases:* a claim copied from an older paragraph that has since been superseded; "certified valid" used for the play button alone (#57); attribution dropped.
  4. *Reads:* `README.md`, `allostatik/plan.md` (Current state), `.cursorrules`, the s58 task reports.
  5. *Check:* each sentence in the new section is checked against its source, listed in the report.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I read the sources first: D122, D127, D132, D133 and D134, `plan.md`'s current state, and the s58 reports t1, t2, t19, t23, t25, t27 and t28. I also read the code the section describes: `deliver.py`'s output and grader, `night.py`'s docstring, `night_coverage.py`'s definition of a placement, and `trail.FinishLabel`. Then I rewrote Status in five short subsections and added three commands to Quick start. Each sentence was checked against its source (table below). Four sentences were corrected on that pass, listed under Decisions.
- **What changed:** `README.md`: the Status section, Quick start (three commands and an emulator note), and two lines of Project layout. Lines 1 to 7 and everything from `## License` down are unchanged.
- **Sentence by sentence, the new Status section:**

  | Sentence (shortened) | Source |
  |---|---|
  | traxgen runs its user story end to end. | D122, D134; s58-t1, t19 (live rounds) |
  | You name the pieces; it hands back share codes for courses using only those pieces. | vision.md user story; `deliver --pieces` (`--help`) |
  | You type a code into the app; the course loads there to build. | vision.md user story |
  | Decision ids are listed in the index, which points at rows of `decisions.md`. | `grep -c D134`: 0 in `decisions.md`, 2 in the index |
  | Task ids name reports in `task_reports/`. | `ls allostatik/knowledge/task_reports/` |
  | `deliver` runs one round, searching for courses `check_course` can follow. | D122, D127; `deliver.py` docstring |
  | It uploads each course and plays it in the app on an emulator. | `deliver.py` `play_and_judge`, `play_in_one_boot` |
  | It reads where the trail ends and gives one of three labels. | D134; `trail.FinishLabel` |
  | Verified: the trail is seen to end in the goal. | D134; `FinishLabel.VERIFIED` comment |
  | Unverified valid: checker passes, button active, camera cannot see; goal under a piece or trail unread. | D134 |
  | Rejected: anything else, a seen miss and a pale button included. | D134 |
  | The play button checks only placement and never counts as a finish. | plan.md "What is true now" (s40, #57); D134 |
  | Verified first, then unverified valid, marked; never a rejected course. | D134; `deliver.py` lines 586 to 605 |
  | An unverified-valid code rests on the rules alone; a wrong rule could let a miss through. | D134 rationale ("the price") |
  | Each boot starts with a grader check: control hash, planted miss rejected; a failure hands out nothing. | D115; s55-t73; `deliver.py` `grade_control`, "delivered nothing" (line 599) |
  | A share-link load waits for the dialog and a still course, not a fixed sleep. | s58-t28 (`wait_for_screen`, `wait_for_stable_frame`); `probe_finish_frames.load_by_link` calls `load_course` |
  | The control then loaded first try and hashed to its reference. | s58-t28 (attempt 1 of 2, md5 `6a0e12a3...`) |
  | `night` runs `deliver` rounds back to back until a set time. | s58-t2; `night --help` (`--until`) |
  | It stops early on D132's rules: cap 750, swap 5 GB (`--swap-limit-gb`), three dead boots, grader alarm, missed twice. | D132; s58-t2; s58-t27; `night.py` docstring |
  | It rewrites `night.json` after every round. | `night.py` docstring; s58-t2 mutation evidence |
  | `night_report` turns that record into a one-screen summary. | s58-t25; `night_report --help` |
  | Two live rounds on 2026-12-07 handed out 20 codes, all verified. | s58-t1 (8), s58-t19 (12); s58-t25's real run (20, 20 verified) |
  | A check by eye found all 20 in their goal. | s58-t23 (0 disagreements) |
  | In 3 of 20 the goal sits under a level; the see-through ball stops where the goal rail lies. | s58-t23 |
  | `night_coverage` then printed `coverage: MET`. | s58-t19 Evidence |
  | So the handed-out courses held all 95 placements the search can make within default limits. | s58-t1 (95 placements); `night_coverage.py` docstring ("wanted") |
  | A placement is one fact: rotation, a rail meeting it, or raised. | `night_coverage.py` docstring |
  | The runner then stopped itself on the swap rule. | s58-t19 (exit 3, 5.87 GB) |
  | Checker knows launch pad, curve, X-intersection, switches (one marble per switch), three-way, goal rail, goal basin. | D096, D097, D099, D103, D104, D113, D124, D127 |
  | Pieces stand on stackers; straight rails within 5, 7 or 8 small stackers; past that no rail. | D123 |
  | The cannon sends the marble up a rail. | D126 |
  | A drop, spiral or funnel on a level drops the marble into a catch. | D125 |
  | The trail reader knows which way a goal rail catches and finds raised pads. | D119, D121 |
  | The burst is recorded beside each label and never decides it. | D134 |
  | Not yet: Bernoulli rails. | `inventory.py` lists them; `grep -i bernoulli` finds nothing in `track_graph.py` or `route_search.py` |
  | Not yet: a switch two marbles can reach (`UNMEASURED`). | D104; plan.md item 2 (s48) |
  | Not yet: a search off the standard square. | `generate --help` (`--search` needs `--board standard-square`) |
  | Not yet: race and perpetual, Phase 3. | vision.md; D133 |
  | Perpetual is parked; one generated loop cycled 70 s. | D133; s55-t57 |
  | Phase 1 closed 2026-09-07. | plan.md, Phase 1 definition of done |
  | Current state in `plan.md`; `docs/PLAN.md` archived. | CLAUDE.md; plan.md cross-references |

- **Evidence:**
  - `s58-t35: in scope -- 2 files changed since open commit 271751e, all declared`
  - `git diff 271751e -- README.md` starts at line 7's context and leaves `## License` onward untouched: the attribution lines are byte-identical.
  - `uv run python -m scripts.deliver --count 3 --candidates 6 --pieces STARTER=1,GOAL_BASIN=1,CURVE=6,SWITCH_LEFT=2 --rails --max-rails 2 --dry-run` printed 6 picks (c1 to c6), so the Quick start's `deliver` line parses and searches.
  - `uv run python -m scripts.night --until 06:30 --dry-run --seed 1` printed 36 rounds and the `caffeinate -di` command, so the runner's flags are as the README states. `--plan FILE` was not run, since FILE is a placeholder.
  - `night --help`, `deliver --help`, `night_report --help` and `generate --help` each list the flags the README names.
- **Decisions made inside the task:**
  - The `deliver` command moved from Status to Quick start, so each command appears once. Status names the scripts and Quick start holds the command lines.
  - Corrected on the sentence pass: "decisions are rows in `decisions.md`" became a pointer to the index, because D-ids appear only there. "Each course load waits" became "loading by share link", because the typed route's `after_load` is still a fixed sleep (s58-t28). "Boards other than the standard square" became "a search on" them, because `generate` without `--search` takes a single plate. "Both switches (one marble)" became "for one marble per switch" (D104).
  - "Every piece in the set" (plan.md's wording for s55) was not used. The set's Bernoulli rails have no rule, so they are listed under "Not yet".
  - Results from the night still running (s58-t33, block B) are left out. Its report is OPEN.
  - Project layout: `docs/PLAN.md`'s comment said "roadmap + design decisions", which contradicts its archived status. I corrected it and added an `allostatik/` line. Both are in `README.md`.
  - Quick start says the emulator needs GraviTrax app 2.8, because preflight refuses any other version (D075).
- **For the record:**
  - plan.md's triggered review "When a milestone completes, refresh the README's status paragraph" is discharged for s58.
  - plan.md says "Every piece in the PRO Vertical Starter-Set now has a rule measured in the app (D123-D126)". The set's 8 Bernoulli rails (`inventory.PRO_VERTICAL_STARTER_SET`) have none, so the sentence should say "every tile" or name the Bernoulli rails as open.
  - `deliver --help` still says `--levels` courses are "handed out only when finished by trail (s55-t40)". Under D134 they can also go out as unverified valid. That help string is stale.
- **Friction:** none.
- **Next:** none from this task. The README's numbers date from 2026-12-07, so block B's results can be added at the s58 close if they change the story.
