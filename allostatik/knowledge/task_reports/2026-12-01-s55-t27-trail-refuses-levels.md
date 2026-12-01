# s55-t27 — the trail reader refuses a piece that drops the marble out of sight

**Status:** DONE

**In one paragraph:** `trail_layout` now refuses a course holding a DROP, SPIRAL or THREE_ENTRANCE_FUNNEL; CATCH was already refused. These are the pieces whose marble drops out of sight, under a level or into a catch (s55-t26). The burst then answers, labelled a guess. **The open's plan was wrong in one part:** refusing every transparent level broke PROBOOK12's labelled runs, which have a level and read correctly (s55-t4). So the level stays readable, and the CANNON does too, since its trails agreed with the burst. The full suite is green: 1545.

## Open (written before the work)

- **Goal:** `trail_layout` raises TrailUnreadableError for a course with any layer above the baseplates (a transparent level: the marble runs under it, s55-t26) and for SPIRAL, DROP, THREE_ENTRANCE_FUNNEL and CANNON. The burst then answers, labelled a guess. CATCH is already refused.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`.
- **Budget:** 20 minutes.
- **Done check:**
  1. *Step:* the two refusals.
  2. *True after:*
     - every s55-t26 course whose trail misled is refused;
     - every course judged earlier tonight (deliver, the rail boards, probe_rails, trail cases) is still read;
     - the full suite is green.
  3. *Miss cases:* refusing rails or stackers, which are measured and readable (s55-t10, t11).
  4. *Reads:* the height_pieces courses and the dataset.
  5. *Check:* tests over the s55-t26 courses and the s54-t7 dataset.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What changed:** `traxgen/trail.py` (`UNREAD_ENDS` adds SPIRAL, DROP, THREE_ENTRANCE_FUNNEL), `tests/test_trail.py` (2 tests).
- **Evidence:**
  - `task_check`: in scope.
  - Full suite: 1545 passed, 312 s.
  - The level-refusal draft failed `test_the_labelled_runs_read_right`, which is why it was dropped.
- **Decisions made inside the task:** refuse by piece, not by level. A level alone is measured readable.
- **For the record:** D117: the trail reader refuses courses with DROP, SPIRAL, the funnel or CATCH.
- **Friction:** the done check named "refusing rails or stackers" as a miss case and not "refusing levels", though PROBOOK12 has one. The dataset test caught it.
- **Next:** #41's cheap test, if time allows before the close.
