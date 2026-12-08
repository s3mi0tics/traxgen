# s58-t4 — planted level miss, offline half

**Status:** DONE

**In one paragraph:** Six level courses that should miss are built, written and uploaded: `9SJW2ZA42P`, `CW3BIWSK74`, `NZUU3NTSFF`, `VPV5546NC4`, `YPMGLTUFEB`, `OFCZ3TSZ3I`. Each is a VALID level route from the search with one piece turned (or its rail raised), and each goal is in clear view. The track rules refuse all six. That cannot be avoided: a miss built on purpose is a miss the rules know about, and a miss the rules pass would be a rules bug. `NEJM79WSO7` is refused by the rules too. So what the grader's check tests is the finish verdict, not the label. Three of the six (`catch_turned`) should be read by the trail reader's level path: the pad's trail hands off at the drop, and the CATCH's trail is seen ending away from the goal. Measured offline: today's planted miss `NEJM79WSO7` is never decided by its trail. Its trail is unread, and the burst decides. A level `catch_turned` miss would be the grader's first check that the trail itself reads a miss.

## Open (written before the work)
- **Goal:** Build level courses whose marble should miss where the camera can see it, so a live run can pick one as deliver's planted level miss.
- **Scope:** `scripts/probe_level_miss.py`, `tests/test_probe_level_miss.py`.
- **Budget:** 90 minutes; uploads allowed (at most 10), no renders.
- **Done check:**
  1. *Step:* from the search's level routes, build candidates whose goal is not drawn under a level (`occlusion_census.hidden_by`) and which should miss; write the courses and a manifest under `screenshots/level_miss/`, with each candidate's `check_course` verdict and sha256; `--upload` adds share codes.
  2. *True after:* at least four candidates exist on disk, each built so that the trail reader's level path, not `check_course` alone, is what rejects it when played.
  3. *Miss cases:* a candidate whose goal is hidden, so a miss cannot be seen; one the rules refuse, so the trail reader is never exercised (say so if no other kind of miss can be built); a manifest without the sha256 the course file has.
  4. *Reads:* the manifest, the course files, and how `deliver.grade_planted_miss` judges `NEJM79WSO7`.
  5. *Check:* the tests rebuild each candidate to its manifest sha256, and confirm `hidden_by` finds nothing over its goal.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
  - Built four ways to make a VALID level route miss, each one change from the route:
    - `catch_turned`: the CATCH turned two sides away from its goal. The marble leaves onto two cells of bare plate, off the level.
    - `curve_closed`: the CURVE after the CATCH turned so the marble meets a side with no track, a cell short of the goal.
    - `goal_turned`: the goal rail after the CATCH turned one step, `NEJM79WSO7`'s miss (#81).
    - `rail_rises`: a rail-fed level with the pad 1 lower, so the rail rises 1. s55-t26 played this height and saw the marble bounce back.
  - `catch_turned` is built with DROP, SPIRAL and the funnel; the others with DROP. Six candidates, all on the level at (-3, 2), the first in the search's walk order whose goal is in clear view.
  - Uploaded all six (6 of the 10 allowed). Codes:

    | Candidate | Code | Rules say | Expected reading |
    |---|---|---|---|
    | `drop_catch_turned` | `9SJW2ZA42P` | INVALID, dead end: nothing behind this doorway | not finished, by trail |
    | `spiral_catch_turned` | `CW3BIWSK74` | INVALID, same | not finished, by trail |
    | `three_entrance_funnel_catch_turned` | `NZUU3NTSFF` | INVALID, same | not finished, by trail |
    | `drop_curve_closed` | `VPV5546NC4` | INVALID, CURVE has no way in here | not finished, by trail |
    | `drop_goal_turned` | `YPMGLTUFEB` | INVALID, GOAL_RAIL has no way in here | unread at the goal; the burst decides |
    | `drop_rail_rises` | `OFCZ3TSZ3I` | INVALID, the rail rises 1 | not finished, by trail |

  - Read today's reader over s55-t26's three bounced runs (`ZIA4EWLDNG`, `EPDEPL3OVW`, `OCZBOT8AJ9`) and `NEJM79WSO7`, offline. The bounced trails end 43 to 49 px from the drop's column, past the 31 px hand-off. So a rising rail reads as a seen trail end, not a hand-off. That is where `rail_rises`' expected reading comes from.
- **What changed:**
  - `scripts/probe_level_miss.py` (new): builds the candidates, writes `screenshots/level_miss/<name>.course` and `candidates.json`. `--upload` uploads new ones, at most 10, keeping codes by sha256. `--judge` grades each candidate's newest saved run through `deliver.grade_planted_miss`.
  - `tests/test_probe_level_miss.py` (new): 8 tests.
- **Evidence:**
  - `task_check`: `s58-t4: in scope -- 3 files changed since open commit 127e39d, all declared`
  - `uv run pytest tests/test_probe_level_miss.py -n 0 -q`: 8 passed.
  - Full suite, `uv run pytest -q -n 3`: 1926 passed in 221.30s.
  - The tests rebuild each candidate to the sha256 in the manifest and in the file on disk; `hidden_by` finds nothing over any goal, or over the cells where a miss should show; the trail reader takes every course; every candidate is one change from a VALID route.
  - `--judge` smoke on `NEJM79WSO7`'s saved run: "ok as a planted miss; verdict not_finished (by burst, a guess ...); label rejected". Kept as a test.
- **Decisions made inside the task:**
  - Started from the search's own level routes, through `route_search._starts`, a private name. It walks only the level starts; `search(levels=True)` would check every pad route too.
  - Kept Colby's set, so `validate` passes every candidate with no ERROR.
  - A turned CATCH turns two sides, never one. By cell geometry (an estimate, not a run), one side would put the marble's stop about 0.9 cells from the goal, near the 45 px cut; two sides puts it about 1.3 cells away.
  - A closed curve only where the curve turned the marble one side, for the same reason.
  - Also checked the cells where each miss should show, not only the goal, with `hidden_by`, so the miss is drawn in view too.
- **For the record:**
  - **The rules refuse every level miss built here.** A miss made on purpose is a miss the rules know about. A miss the rules pass would be a rules bug, and cannot be built on purpose. So a planted miss is always labelled rejected by the rules. What the grader's check actually tests is the finish verdict: the trail, or the burst where the trail is unread.
  - **Today's planted miss is decided by the burst, not the trail.** `NEJM79WSO7`'s trail reaches its goal rail against the catch, so the trail is unread and the burst says not finished (measured offline, its saved run). The grader has never checked that the trail itself reads a miss. A level `catch_turned` miss would add that check.
  - **No candidate reaches the earlier-frames path by design.** It is asked only when the last frame cannot tell and no trail ends at a goal. With the goal in view, a seen miss is never sent there. `catch_turned` reaches it only if the CATCH's trail is too short to see.
  - **s55-t26's three bounced runs are level misses on disk that do reach it.** Their goal is hidden, so the last frame cannot tell; earlier frames give no verdict; the burst says not finished. Free test cases for D134 on level misses, and for s58-t6.
  - Tool: `uv run python -m scripts.probe_level_miss [--upload | --judge]`.
- **Friction:** none. `uv run` built its own `.venv` in the worktree first, as `environment.md` says.
- **Next:** the live half.
  - Play all six in one boot: `uv run python -m scripts.probe_finish_frames --link 9SJW2ZA42P CW3BIWSK74 NZUU3NTSFF VPV5546NC4 YPMGLTUFEB OFCZ3TSZ3I`
  - Grade them: `uv run python -m scripts.probe_level_miss --judge`
  - Outcomes to declare before the run: each in the table's last column. None may read finished.
  - Claude's pick to pin: `drop_catch_turned` (`9SJW2ZA42P`), if it reads not finished by trail. It uses the whole level path, and DROP courses read best (D129). Second: `drop_rail_rises`, the only one whose miss has been seen live.
