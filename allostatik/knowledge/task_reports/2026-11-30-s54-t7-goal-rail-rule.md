# s54-t7 — which goal-rail rule tells a finish from a marble stopped at the rail's foot

**Status:** DONE

**In one paragraph:** rules that know which way a goal rail points fix s54-t6's false finish, and no constant was fitted to the miss. Over a labelled set of 29 runs and 40 pads (28 finished, 12 missed) built from every saved run on disk:
- Today's distance rule: 25 finishes read correctly, 1 missed, 1 false finish, 1 miss caught.
- Fable's entry-direction rule and Opus's rail-axis rule: 24 correct, 2 missed, 0 false finishes, 2 caught. Fable's has no fitted constant. Opus's fits one screen lift, on finishes only.
- Both new rules lose the same finish. On `95LZ9N3ISO` pad (-5,2), a green trail climbing a green ladder vanishes into it, so the extracted end sits at the ladder's foot, exactly where a miss stops. Pixels alone can't separate those two.
- Sonnet's pixel-footprint rule is worse: 23 correct, 3 missed, 1 false finish, 1 caught.
- A route-plus-distance variant, which asks whether the course's own route reaches the goal from its catching side, scores best: 25 correct, 1 missed, 0 false finishes, 2 caught. But it uses the checker's prediction to judge the app's result.

The negative side is thin: only 2 misses can be read. The other 10 misses, and a second stopped-at-the-foot case (`W8IEN7MG92`), sit on PROBOOK12, whose raised launch pad the reader can't find. The choice is Colby's (s54-t6's question).

## Open (written before the work)

- **Goal:** evidence for Colby's answer to s54-t6's question. Offline, on every labelled run saved on disk, test goal-rail rules that use the rail's direction and see whether any of them separates finishes from s54-t6's stopped-at-the-foot miss without breaking a known finish. No change to `traxgen/trail.py`.
- **Scope:** none in this checkout. Prototypes live on their own branches, and the dataset and results live in the session scratchpad.
- **Budget:** one workflow: a dataset builder, three prototype runners (Opus, Fable, Sonnet), and one verifier per prototype.
- **Done check:**
  1. *Step:* build a labelled set (frames dir, course bytes, and a per-pad truth with its source); run each rule on it; rerun each rule's evaluation independently.
  2. *True after:* for each rule, a confusion table over the labelled pads, with the misses `NEJM79WSO7` (two runs) and `WLTPUBTGFJ`'s pad (-6,4) among them.
  3. *Miss cases:*
     - A rule fitted to the s54 miss alone, which therefore can't be wrong on it.
     - Labels taken from the rule under test rather than from the burst, the frames or the record.
     - An evaluation nobody reran.
  4. *Reads:* the dataset JSON with a source per label; each runner's script and printed table; each verifier's rerun.
  5. *Check:* every rule's table is reproduced by its verifier, and the report states for each rule how many labelled finishes it breaks and how many misses it catches.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** workflow `wf_19936409-5ca`: 7 agents, ~2.0M subagent tokens, 32 min.
  - An Opus dataset builder labelled every saved run on disk from the record, the burst on one-route courses, and its own reads of the last frame. No label came from `trail.py`. It rebuilt every course with matching sha256s.
  - Three runners (Opus, Fable, Sonnet) each wrote one evaluation script on its own branch, with `trail.py` untouched.
  - Sonnet verifiers reran each one.
- **What changed:** nothing in this checkout. The evaluation scripts are on branches `s54-rule-opus` (`c655e72`), `s54-rule-fable` (`8db6366`) and `s54-rule-sonnet` (`3f76113`). The dataset is copied to `screenshots/trail_cases/s54t7_dataset.json` (gitignored; 62,850 B).
- **Evidence:**
  - All three verifiers reproduced the printed confusion counts exactly. Every rule was checked that it does not fit on the miss, takes its labels from the dataset, and leaves `git diff 171e1ff -- traxgen/` empty.
  - Two verifiers flagged that `WLTPUBTGFJ` (`one_misses`) is not in the set. That's true: `render_course` keeps no frames, so the run can't be re-read. The done check named it, and it is unmet for that pad.
  - The Sonnet verifier found that its own runner's docstring claim ("agrees with the existing distance rule everywhere") is false on two pads.
  - Confusion tables, with finished as the positive class:

    | rule | finishes read right | finishes missed | false finishes | misses caught | unreadable |
    |---|---|---|---|---|---|
    | today (distance from cell centre) | 25 | 1 | 1 (`NEJM79WSO7`) | 1 | 12 |
    | Fable: the final stretch's direction matches the rail's catching direction | 24 | 2 | 0 | 2 | 12 |
    | Opus: the end lies on the rail's axis (one fitted lift) | 24 | 2 | 0 | 2 | 12 |
    | Sonnet: the end is past the rail's green footprint | 23 | 3 | 1 | 1 | 12 |
    | Fable's variant: the route reaches the goal from its catching side, plus distance | 25 | 1 | 0 | 2 | 12 |

  - Shared false misses:
    - `TKLKNFJGT3` pad (-2,0), where one pad claims a neighbour's trail (s52-t4). It isn't a goal-rule problem, and today's rule gets it wrong too.
    - `95LZ9N3ISO` pad (-5,2): the trail is lost green-on-green on the ladder.
- **Decisions made inside the task:** none taken into code.
- **Options for Colby, with my pick:**
  1. **Recommended:** Fable's direction rule, with one change. An end inside the goal cell whose final stretch disagrees with the rail's catching direction is "unread by trail" rather than a miss, so the burst decides it, labelled a guess.
     - `NEJM79WSO7`: no burst, so not finished, which is right.
     - `95LZ9N3ISO` (-5,2) is the burst's call, a board-wide reading on a two-pad board.
     - No fitted constant. It keeps the trail independent of the checker.
  2. The route-plus-distance variant: the best score, but the trail could then never confirm a finish the checker calls invalid. Item 2's whole method is that the app disposes what the model proposes (vision.md), and #49 names this trap.
  3. Until a rule lands: on GOAL_RAIL, a trail finish needs the burst to agree. Cheap, but it brings back the burst's colour misses (D116).
- **For the record:**
  - `decisions.md`: amend D117 with Colby's choice.
  - `plan.md`:
    - a new item: the reader can't find a raised launch pad (stacker towers, PROBOOK12: 11 runs unreadable);
    - `render_course` keeps no frames after play (item 16);
    - the negative set needs more misses before any rule is called calibrated.
  - `observations.md`: the dataset builder's first move was to find a second negative case on disk (`W8IEN7MG92`) that nobody had connected to the trail reader. The record held the counterexample the whole time.
- **Friction:** a schema field that asks for a commit hash doesn't stop a reply in prose (s54-t3's Haiku). The verifiers caught the dataset gap only because the done check named the pad.
- **Next:** the session close, at Colby's word. The first job after it is Colby's choice among the options above.
