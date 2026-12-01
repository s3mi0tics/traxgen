# s55-t1 — the goal-rail direction rule in `traxgen/trail.py`

**Status:** DONE

**In one paragraph:** `trail.judge_trail` now knows which way each goal rail catches. A trail end in a rail's cell counts as a finish only when the trail's last stretch (one cell's screen step, 62.5 px, taken from the screen map) points the catching direction. Otherwise that end is unread, and the burst decides, labelled as a guess. On s54-t7's 29 labelled runs, through `judge_trail` itself: no false finishes. `NEJM79WSO7` now reads unread (heading SE against catch E). 13 finishing runs read finished. The finishes not read as finished are `95LZ9N3ISO` (unread, so the burst decides) and `TKLKNFJGT3` (the old neighbour-claim false miss). The 12 PROBOOK12-family runs are still unreadable (#37).

## Open (written before the work)

- **Goal:** build the rule Colby approved at the s55 open (s54-t7 option 1). A trail end inside a GOAL_RAIL's cell counts as a finish only when the trail's final stretch points the way the rail catches. When it points another way, that end is "unread by trail", and the burst decides, labelled as a guess.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `scripts/read_trail_ends.py`, `tests/test_read_trail_ends.py`.
- **Budget:** one hour, with no renders. The live check is s55-t2.
- **Done check:**
  1. *Step:* add a heading to each trail end, give the layout each rail's catching direction, and have `judge_trail` return "unread" when an in-goal rail end disagrees.
  2. *True after:* on `screenshots/trail_cases/s54t7_dataset.json`, through `trail.judge_trail` itself, `NEJM79WSO7` reads unread, never finished, and finishes are lost only on the pads s54-t7 named (`95LZ9N3ISO` (-5,2) and `TKLKNFJGT3` (-2,0)). The suite is green.
  3. *Miss cases:* the rule lives in a script rather than in `trail.py`; the rule is tested only on synthetic frames; a direction disagreement reads as a miss rather than as unread; the stretch length is fitted to the miss.
  4. *Reads:* the dataset JSON (labels predate this task), the frames on disk, and the pytest output.
  5. *Check:* a test drives `judge_trail` over every dataset entry whose frames exist and asserts the false-finish count is 0 and the lost finishes are the named pads, skipping when the frames are absent. The task's evidence prints the counts.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I ported Fable's ENTRY rule from `s54-rule-fable` into `trail.py` with one change: a disagreement means unread (None), not a miss. `TrailEnd` gained `heading`, and `TrailLayout` gained `catches` (each GOAL_RAIL cell's catching direction, `(rotation + 5) % 6`). Both have defaults, so existing constructors still work.
- **What changed:** `traxgen/trail.py`, `tests/test_trail.py`.
- **Evidence:**
  - `task_check`: in scope, 2 files changed since `f896a4b`, all declared.
  - Full suite: 1368 passed. `tests/test_trail.py`: 22 passed after lint.
  - Mutation: with `if against:` disabled, 6 tests fail (5 turned-rail rotations and the dataset test).
  - Dataset run, per entry (verdict, reason):
    - NEJM79WSO7: None, "1 of 1 trails reach a goal rail against its catching direction", heading 5 vs catch 0.
    - 95LZ9N3ISO: None, the same reason (pad -5,2).
    - TKLKNFJGT3: False (old false miss).
    - 8B3RSYR8XW: False, which is right.
    - All other finishes: True.
- **Decisions made inside the task:**
  - A miss elsewhere still decides before an unread rail, because that trail's reading is not in doubt.
  - `read_trail_ends` is left on the distance rule: its manifests carry no rotations.
- **For the record:**
  - `decisions.md`: amend D117 with the rule (Colby picked s54-t7 option 1 at the s55 open).
  - `plan.md`: #36 is answered and built, and the *What is true now* bullet about the trail check's false finish is superseded.
- **Friction:** none.
- **Next:** s55-t2, the live check: s54-t6's five stress cases plus new negative cases (a goal rail turned to every rotation), played by `probe_finish_frames`.
