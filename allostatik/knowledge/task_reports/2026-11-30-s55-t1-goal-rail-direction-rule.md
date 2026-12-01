# s55-t1 — the goal-rail direction rule in `traxgen/trail.py`

**Status:** OPEN

**In one paragraph:** _written at close_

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
