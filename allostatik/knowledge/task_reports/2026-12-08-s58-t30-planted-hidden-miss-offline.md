# s58-t30 — planted misses with a hidden goal, offline half

**Status:** DONE

**In one paragraph:** Eight level courses whose marble should stop near a hidden goal are built and uploaded. Each is one tile turned from a hidden-goal finish played on 2026-12-07. In all eight the goal sits under the drop piece, where the reader always asks earlier frames. The track rules refuse all eight, so D134 labels each one rejected whatever the frames say. The live run will show whether earlier frames on their own say "verified" for a marble that is not in the goal. An offline test already shows they can. On this layout the drop piece is drawn inside the goal's circle. On `XM353ZDJNJ`'s own run, cut short after frame 5, earlier frames say verified. At frame 5 the marble has left the funnel's bowl and is not yet at the goal. So growth inside the circle is not proof of arrival here.

## Open (written before the work)

- **Goal:** Build level courses whose goal is drawn under the level and whose marble stops short of it, to test whether D134's earlier-frames upgrade can be fooled into "verified" by a hidden marble vanishing (s58-t23's finding).
- **Scope:** `scripts/probe_hidden_miss.py`, `tests/test_probe_hidden_miss.py`.
- **Budget:** 90 minutes; uploads allowed (at most 8), no renders.
- **Done check:**
  1. *Step:* from the search's level routes whose goal is hidden (`occlusion_census.hidden_by` or `eval_hidden_miss.plate_hidden`), build variants where the marble should stop near the goal but not in it (a goal turned against its catch, a goal moved one cell, a catch turned), record each variant's `check_course` verdict and what earlier frames would have to show to verify it, and upload with `--upload`.
  2. *True after:* at least three candidates on disk with codes, each with a declared expectation: the label it must get (rejected, or at worst unverified if the rules pass it) and why a "verified" would be a grader error.
  3. *Miss cases:* a candidate whose goal is in view (that tests nothing new); a candidate the rules refuse while the point is the earlier-frames path (say so if no other is buildable, as s58-t4 found); codes not recorded.
  4. *Reads:* s58-t4's and s58-t23's reports, `scripts/probe_level_miss.py`, `traxgen/trail.py`'s earlier-frames reading, `scripts/eval_hidden_miss.py`.
  5. *Check:* the tests rebuild each candidate to its sha256 and confirm its goal is hidden.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
  - Started from the three hidden-goal finishes s58-t23 checked by eye: `MZUAK96LU6` (pad on the level, funnel), `TV7WBR7QUI` (rail onto the spiral), `XM353ZDJNJ` (rail onto the funnel). All three drop into a CATCH at (-3,4), and the marble rolls east onto a goal rail at (-3,5), under the drop piece. Each rebuilds byte for byte to the course that was played.
  - Measured where things are drawn, against the 45 px goal circle:
    - The drop piece is drawn 24.4 px from the goal's point, inside the circle.
    - The edge between the CATCH's cell and the goal's cell is 31.2 px away, also inside.
    - The CATCH itself is 62.5 px away, outside.
  - Looked at `YPMGLTUFEB` (s58-t4's turned goal after a CATCH, in view). The marble ran along the turned rail and stopped at its tip, 59 px from the goal's point. That is where the "none" guesses below come from.
  - Built and uploaded eight candidates (8 of the 8 allowed):

    | Candidate | Code | How it misses | Rules say | Earlier frames alone, expected | D134 label |
    |---|---|---|---|---|---|
    | `funnel_goal_turned1` | `BR46LF8XNH` | goal rail turned 1 step | INVALID: GOAL_RAIL has no way in here | none: rail tip 51.3 px out | rejected |
    | `funnel_goal_turned2` | `5VR2ZADSDI` | turned 2 | same | none, narrowly: tip 46.0 px | rejected |
    | `funnel_goal_turned3` | `HUW2I4F9IP` | turned 3: its stopped end faces the CATCH | same | **verified (fooled)**: stops at the cell edge, 31.2 px | rejected |
    | `funnel_goal_turned4` | `4BH3IXVLCZ` | turned 4 | same | none: tip 51.3 px | rejected |
    | `funnel_goal_turned5` | `E9G63B6MMR` | turned 5 | same | none, narrowly: tip 46.0 px | rejected |
    | `funnel_catch_away` | `GPTHXOB38Q` | CATCH lets the marble out south-east onto bare plate (control) | INVALID: nothing behind this doorway | none: ends 102.6-184.6 px out | rejected |
    | `rail_funnel_catch_under_level` | `4236W9JDFQ` | CATCH lets the marble out west, under the level | same | none if the trail under the level counts; verified if it is too faint | rejected |
    | `spiral_catch_under_level` | `4WPEOE5C2H` | same, on the spiral | same | none either way (see the cut test) | rejected |

  - Every candidate misses, so a "verified" from earlier frames alone is always that reading fooled. The rules are what keep the label rejected.
  - Ran the cut test (`--cut`, offline). It reads earlier frames on each base's own run, as if the marble had vanished after each frame:
    - `XM353ZDJNJ`: none up to frame 4, **verified from frame 5**.
    - `MZUAK96LU6`: none up to frame 5, verified from frame 6.
    - `TV7WBR7QUI`: none at frame 1, verified from frame 2.
  - Checked `XM353ZDJNJ` frames 4 to 7 by eye, with frame-to-frame differences. Frame 4: the marble is in the funnel's bowl. Frame 5: it has gone down the funnel's hole; nothing at the goal. Frame 6: the see-through marble appears at the goal rail's place. So frame 5's "verified" is the funnel's own growth, not arrival.
- **What changed:**
  - `scripts/probe_hidden_miss.py` (new): builds the candidates and writes `screenshots/hidden_miss/<name>.course` and `candidates.json`. `--upload` uploads new ones, at most 8, and keeps codes by sha256. `--judge` reads each candidate's newest saved run: earlier frames alone, the last growth, and the D134 label. `--cut` runs the cut test.
  - `tests/test_probe_hidden_miss.py` (new): 12 tests.
- **Evidence:**
  - `task_check`: `s58-t30: in scope -- 3 files changed since open commit 9760647, all declared`
  - `uv run pytest tests/test_probe_hidden_miss.py -n 0 -q`: 12 passed in 8.92s. ruff is clean on both files.
  - The tests rebuild each base to the sha256 that was played, and each candidate to the sha256 that was uploaded. They confirm the reader calls each goal hidden, the level hides it, and the rules refuse each course. They also check that D134 rejects each one even when earlier frames say finished. Two tests use saved runs: the judge on `MZUAK96LU6` (verified, flagged FAILS as a planted miss), and the cut test on `XM353ZDJNJ` and `TV7WBR7QUI`.
  - `--judge` before any run: 8 of 8 "no saved run".
- **Decisions made inside the task:**
  - Built from played finishes, not the first route in walk order. Then the only difference from a course seen to finish is the one turned tile.
  - Dropped "goal moved one cell". East of the goal, (-3,6) is off the board. Moved sideways, the goal is no longer hidden from the reader on the funnel base, and the marble would roll off the board edge. That is not a near miss.
  - Goal turns on one base only. The marble leaves the same CATCH either way, so the drop piece does not change where it stops.
  - The under-level change on the rail-fed funnel and the spiral. The funnel's cut reads verified as the marble drops; the spiral's does not. The control only on the pad-on-level funnel. On the rail-fed bases, its two cells hold the rail and the pad.
  - Added `--cut`. It answers the premise offline tonight, from runs already on disk.
  - The "none" for the under-level funnel is a guess. E6YBPSFZ9B's trail under a level counted except where it crossed the level's frame. If this one does not count, the cut test says it reads verified.
- **For the record:**
  - **The rules refuse every hidden-goal miss built here**, as s58-t4 found for level misses in view. So D134 labels all eight rejected. The live run tests earlier frames on their own.
  - **On the (-3,4)/(-3,5) layout, growth inside the goal's circle does not mean arrival.** The drop piece is drawn 24.4 px from the goal's point, and the circle is 45 px. `XM353ZDJNJ`'s run, cut after frame 5, reads verified while the marble is in the drop (by eye). It reaches the goal's place at frame 6.
  - **What that risks.** A marble that drops into the CATCH and then leaves unseen would be read verified by earlier frames. Today the rules block that only on courses they refuse. If a rule were wrong and passed such a course, D134 would hand it out as **verified**, not as unverified valid.
  - A possible fix, for Colby's gate (D132, `trail.py`): do not let earlier frames verify when the drop piece is drawn inside the goal's circle, or ignore growth near the drop piece's column. Not built, since this task does not touch `trail.py`.
  - Tool: `uv run python -m scripts.probe_hidden_miss [--upload | --judge | --cut]`.
- **Friction:** none. The first build put the under-level change on the pad-on-level funnel. The cut test moved it to the rail-fed funnel before any upload. I deleted that one stale course file from `screenshots/hidden_miss/`.
- **Next:** the live half.
  - Play all eight in one boot: `uv run python -m scripts.probe_finish_frames --link BR46LF8XNH 5VR2ZADSDI HUW2I4F9IP 4BH3IXVLCZ E9G63B6MMR GPTHXOB38Q 4236W9JDFQ 4WPEOE5C2H`
  - Judge them: `uv run python -m scripts.probe_hidden_miss --judge`
  - Outcomes to declare before the run: all eight labelled rejected, and none "FAILS as a planted miss". No burst says finished. Earlier frames alone as in the table's "expected" column.
  - If any reads verified alone, Colby's call: the `trail.py` change above.
