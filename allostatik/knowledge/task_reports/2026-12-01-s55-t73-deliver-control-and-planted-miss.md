# s55-t73 — The grader integrity gap s55-t44 named: deliver renders no control and plants no miss.

**Status:** DONE

**In one paragraph:** `scripts.deliver` now checks its own grader in every boot. Before the candidates, the same `play_all` plan loads the control `KN6F459ZR3` and plays the planted miss `NEJM79WSO7` (s54-t6's `miss`, a goal rail turned one step). The control's `rendered.png` must hash to `android.CONTROLS` through `check_control` (D115), and the planted miss must have played and must not be judged finished, by trail or by burst. If either fails, no code is handed out: deliver.json says `grader: failed: <why>`, each row that would have been delivered says `withheld`, and the exit is 5. `--no-controls` skips both checks and writes `grader: skipped`. Not yet run live: no render was spent here.

## Open (written before the work)

- **Goal:** Each deliver boot first plays the control `KN6F459ZR3` (D115 hash) and one planted miss (a turned goal rail), and the run fails loudly if either reads wrong. Fifth wave, hard deadline 07:25.
- **Scope:** scripts/deliver.py, tests/test_deliver.py.
- **Budget:** 30 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* as the goal, with the full suite green.
  3. *Miss cases:* a claim without evidence; anything fitted to the cases it explains.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the worktree, and the suite after merge.
- **Outcomes declared before any live run:** none.

## Close

- **What happened:** Added `play_and_judge` (with `run` kept as its no-grader form, so the
  existing tests stand), `planted_miss`, `grade_control`, `grade_planted_miss`, exit
  code 5 and `--no-controls`. The planted miss is rebuilt from its five tiles through
  `probe_trail_cases.course_from` and pinned by sha256 `d3e4f892...`, the sha in
  `screenshots/trail_cases/cases.json` for `miss` (code NEJM79WSO7). Rebuilding it
  through the probe's search took 45 s; from the tiles, 0.2 s.
- **What changed:** `scripts/deliver.py`, `tests/test_deliver.py`, this report.
- **Evidence:** test_deliver 23 passed, 1 skipped (the level-run test, no frames on this
  machine); full suite and task_check lines in the commit's caller report.
  New tests: control hash wrong -> nothing delivered, exit 5; planted miss read finished
  -> nothing delivered; planted miss never played -> nothing delivered; both pass ->
  normal delivery; grader plays first in the same plan; `--no-controls` never plays them;
  planted miss rebuilds to the pinned sha and the checker calls it INVALID.
- **Decisions made inside the task:**
  - Exit 5 for a grader failure: 2 is argparse, 3 is a shortfall, and 4 is
    `render_course`'s wrong-control exit, kept distinct so a log reader can tell them apart.
  - A planted miss that never played, or whose judging raised, fails the grader: no run
    is no check.
  - An UNJUDGED planted miss passes (it is not "finished"), as the brief says; only a
    finished verdict, or a delivery, fails it.
  - The candidates are still judged when the grader fails, so their verdicts are on
    disk for a later look; none is delivered.
  - The grader's record goes into deliver.json (`grader`, `control`, `planted_miss`);
    played.json keeps its list shape, since it is written before judging and other
    readers skip it by name.
  - The control is played (load and watch) like any course, since `play_in_one_boot`
    plays everything; the hash is of `rendered.png`, written by `load_by_link` through
    `load_course`, the same file `render_course` hashes.
- **For the record:** deliver's grader is self-checking per boot (closes the gap
  `unattended-loop-proposal.md` step 3 names); exit 5 means the grader failed and nothing
  was delivered. Its first live run is the proof still owed.
- **Friction:** none in the routine. The worktree sandbox refused a heredoc-plus-run
  compound command; writing the edit script to the scratchpad first worked.
- **Next:** one live `deliver` run to see the control hash and planted miss pass on a real
  boot. Possible follow-up: stop the boot early when the control fails, instead of
  playing every candidate first.
