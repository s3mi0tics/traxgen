# s55-t40 — A trail rule that reads a finish on a course with a transparent level (the alternative to #42).

**Status:** DONE

**In one paragraph:** the trail reader now reads a course with a DROP, SPIRAL or funnel over a CATCH, the layout the search builds. The CATCH is a second origin: the pad's trail ends in the drop piece and hands the marble on, and the CATCH's trail, from its exit on the ground, is judged in the goal with the goal-rail direction rule unchanged. On the 8 generated level courses (s55-t32, t37), all 8 now read **finished by trail**, where before all 8 were refused. **0 false finishes**: the three flat-rail courses that bounced back stay unread. So do the 12 other hand-built boards of s55-t26/t28. Their goal sits in the cell beside the drop piece, drawn under it, so a trail on top of the level and one on the ground land on the same pixels. Or their CATCH is fed from beside, and that trail curls. `deliver --levels` now hands out a level course when it finishes by trail, and skips picks the reader would refuse. The PROBOOK12 labelled set reads exactly as before (17/10/2).

## Open (written before the work)

- **Goal:** Offline on every saved level run (s55-t26, t28, t32, t37), labelled by burst plus the bounce frames: teach `trail` to judge drop, spiral and funnel courses, and let deliver hand out level courses judged so. Run in parallel with s55-t39 to t45 after Colby's "use it all" (05:30), each task in its own worktree with a disjoint scope; only the main session writes the ledger and the shared record.
- **Scope:** traxgen/trail.py, tests/test_trail.py, scripts/deliver.py, tests/test_deliver.py.
- **Budget:** 90 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* A rule that reads every saved level run the way the burst and frames do, with 0 false finishes, and the existing dataset unchanged (17/0/10/2).
  3. *Miss cases:* A rule fitted to the labels; the PROBOOK12 dataset regressing; deliver handing out an unread course.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the task's worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none by the agent; the main session declares before its live check.

## Close

- **What happened:** the level frames showed two things (crops in the scratchpad, not kept).
  - On the generated courses, the ground route after the CATCH is visible, sometimes as its own trail (s55-t37's rail-fed courses), sometimes joined to the pad's trail through the drop piece (s55-t32's).
  - On s55-t26/t28's boards, the goal basin is one cell from the drop piece and is drawn 27-28 px from it on screen, under the raised piece. The bounced rail trails end 23-29 px from the basin's screen point while still up on the level. Under any "nearest goal" rule, those bounces read as **false finishes**. That is why the guard below exists.
- **The rule** (`traxgen/trail.py`):
  - `trail_layout` accepts DROP, SPIRAL and the funnel only over a CATCH in the same cell, and a CATCH only under one of them. A CATCH fed from beside is still refused.
  - It refuses a goal drawn within one cell step (STRETCH_PX, from the screen map) of a raised pad, a drop piece, or the screen line between them. Otherwise the reading is the layout's `relays` (the CATCHes) and `drops`.
  - `read`, when there are relays: a trail belongs to the pad nearest one of its two **ends** (within NEAR_PX), else to the CATCH nearest one of its ends, and its end is the other one. "Nearest any pixel" would give a pad-to-goal trail that passes the CATCH to the CATCH and read it backwards (s55-t32 c2). Pad-only courses keep the old ownership code path unchanged.
  - `judge_trail`: a trail ending within HANDOFF_PX (half a cell step) of a drop piece's raised screen point handed on, and is not judged. If a marble was handed on and no trail leaves any CATCH, the reading is None. Otherwise the existing rules apply, the goal-rail direction (D119) included.
- **Confusion tables** (truth by burst and frames; reading = `judge_trail`, refusal = None):

  | level set, 23 runs | finished, read True | finished, None | missed, None | missed, True |
  |---|---|---|---|---|
  | before (t27's refusal) | 0 | 20 | 3 | 0 |
  | after | 8 | 12 | 3 | 0 |

  The 8 read True are all generated: FTYBCZW3HO, NLMMMXSPWR, FEQPDCR5RO, DTSNF9C6FW, J3SD8BBGEF, VH7HQDYHX7, VOLDWBSUF3, VO7GUW9ONK. Their ends were 8.9-38.8 px from the goal.
  - PROBOOK12 set (s54-t7): {(finished, True): 17, (missed, False): 10, (missed, None): 2}, unchanged.
  - Sample of generated level routes `trail_layout` accepts: 81 of 90 adjacent ones, 162 of 200 rail-fed ones. The rest have the goal drawn under the raised route.
- **What changed:**
  - `traxgen/trail.py`: DROPS, HANDOFF_PX, `TrailLayout.relays` and `.drops`, `read(..., relays)`, `_segment_px`, `trail_layout`'s level rules, and `judge_trail`'s hand-off.
  - `scripts/deliver.py`: `trail_readable`, which `candidates`' pick check calls. The `--levels` help and the docstring now say a level course is handed out on a trail finish.
  - `tests/test_trail.py`: 5 synthetic level tests, plus `test_the_level_runs_read_right` (the table above; skips without data).
  - `tests/test_deliver.py`: level candidates are trail-readable; s55-t37's four saved runs judge as delivered (skips without data).
- **Evidence:** `task_check`: s55-t40: in scope -- 5 files changed since open commit 249efc9, all declared. Full suite: 1608 passed, 1 deselected, 409 s (with the data present). `tests/test_trail.py` and `tests/test_deliver.py` passed 51 of 51 with the data present: the worktree had a temporary symlink to the main checkout's `screenshots/`, removed before commit.
- **Decisions made inside the task:**
  - Every constant is derived, none fitted to labels. HANDOFF_PX is half the shortest cell step, and the hidden-goal distance is one cell step, both from the screen map.
  - A CATCH not under a drop piece stays refused: catch_side3's trail curls and would read as a false miss.
  - Pad-only courses keep the old ownership code, so the measured set cannot move.
  - A pad trail that stops short of the drop piece reads not finished: on top of the level the trail is in plain view, as the bounce frames show.
- **For the record:**
  - `plan.md` #42: superseded by a trail rule. Level courses in the generated layout read by trail, 8 of 8 finished, 0 false. `deliver --levels` can hand them out with no burst decision.
  - D117/D121 amendment candidate: the trail reader takes a drop piece over a CATCH as a hand-off (s55-t40). It refuses a goal drawn within one cell step of the raised route.
  - The `What is true now` bullet "the trail reader cannot follow a drop, spiral, funnel or catch" is out of date: only a CATCH fed from beside, and a goal under the raised route, stay unread.
- **Friction:**
  - The worktree has no `screenshots/`. Data tests skip there, so passing them needed a temporary symlink. A note in the task brief would save the next worker the detour.
  - The shared scratchpad is shared across parallel agents: another task overwrote my `patch.py` mid-task. Prefix scratch files with the task id.
- **Next:** a live `deliver --levels --count 2` run, so the rule meets a run it was not built from. Its declared outcome: every handed-out code finished by trail, and the burst agrees.
