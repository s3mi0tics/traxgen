# s58-t6 — #44 residue: a proposal, with numbers

**Status:** DONE

**In one paragraph:** The proposal is in `allostatik/knowledge/docs/hidden-goal-miss-proposal.md`. On the 142 labelled runs, a rule for goals under a level changes one label: `E6YBPSFZ9B`, from rejected to verified. Its earlier frames see the trail come into the goal at frame 1 and stop. No labelled miss is handed out under any rule, and the 5 misses caught only by the rules stay 5. The two new rules ("cannot tell", and "earlier frames only") tie on disk. They differ on new courses: about 1 in 10 of the level courses deliver reads has a goal under a level. My pick is "earlier frames only": a seen miss under a level is overruled only when earlier frames see the marble arrive and the rules call the course VALID. Moving `hidden_by` into the library is not needed. The level plate alone, about 20 lines, finds the same goals wherever the reader reads the course.

## Open (written before the work)
- **Goal:** Give Colby the evidence for #44's leftover call: should a goal drawn under a level turn a last-frame miss into "cannot tell"?
- **Scope:** `allostatik/knowledge/docs/hidden-goal-miss-proposal.md`, `scripts/eval_hidden_miss.py`, `tests/test_eval_hidden_miss.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* score the rule over s57-t21's labelled runs offline, without changing `trail.py` or `deliver.py` (the grader is Colby's gate, D132).
  2. *True after:* the proposal says which labels the rule changes, whether any labelled miss would be handed out, what happens to `E6YBPSFZ9B`, and what moving `hidden_by` into the library would take; it ends with options and a recommended pick.
  3. *Miss cases:* a count with no command behind it; runs the scorer skipped left out of the totals; the grader changed on main.
  4. *Reads:* the labelled set s57-t21 used, `scripts/occlusion_census.py`, `traxgen/trail.py`.
  5. *Check:* `scripts/eval_hidden_miss.py` reprints every number in the proposal, and its test pins the counts on the labelled set.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - `scripts/eval_hidden_miss.py` scores three rules as wrappers over `trail.read_run`, labelled by `trail.label_run` as `deliver.judge` does. *today* is D134. *cannot-tell*: on a course with a goal under a level (`occlusion_census.hidden_by` says "level"), a seen miss becomes "cannot tell"; earlier frames may verify it, else the rules decide. *earlier-only*: on such a course, earlier frames may overturn a seen miss to verified; else the miss stands.
  - The runs are `score_trail_maps.labelled_runs()` (142), with `E6YBPSFZ9B` relabelled finished, as s57-t21 did. The play button comes from each run's frames.json. `--all` scored all 142; none was skipped.
  - Calibration: today's row is 124/2/1 for finishes and 0/0/15 for misses, with the same 5 rules-only misses as s57-t21. So the wrapper reads runs the way s57-t21 did.
  - 18 runs have a goal under a level. The reader refuses 13 of them (the height boards), so their last frame is already "cannot tell". Of the 5 it reads, 4 read finished and `E6YBPSFZ9B` reads a seen miss.
  - Both new rules: 125/2/0 and 0/0/15. One label changes, `E6YBPSFZ9B` rejected -> verified. Its earlier frames: the trail grows outside the goal in frame 0, then 120 of 132 new pixels inside the goal circle in frame 1, then never again. I looked at the crops: the trail runs into the circle in frame 1 and stops.
  - Search, every 25th route at deliver's depth (`--search 25`, 400 s): 186,179 checked, 181,996 VALID, 181,705 read by the reader. 272 of those (0.15%) have a goal under a level, all level routes: 272 of 2,665 readable level routes.
  - Only the level plate matters. Every goal under a level that the reader does not already refuse is caught by the plate cells alone (half a step), not by pieces on the level. `plate_hidden` agrees with the census on 5 of 5 runs and 272 of 272 routes, with 0 extra.
- **What changed:** `scripts/eval_hidden_miss.py` (new), `tests/test_eval_hidden_miss.py` (new, 22 tests), `allostatik/knowledge/docs/hidden-goal-miss-proposal.md` (new). `trail.py` and `deliver.py` are untouched.
- **Evidence:**
  - `uv run python -m scripts.eval_hidden_miss --all`: the table above, `cannot-tell changes 1 label(s): E6YBPSFZ9B rejected -> verified`, same for earlier-only.
  - `uv run python -m scripts.eval_hidden_miss --search 25`: `VALID 181996; read by the trail reader 181705; of those, a goal under a level 272 (0.15%)`; `plate_hidden finds the same goals on 272 of 272; flags 0 readable routes level_hidden does not`.
  - `uv run pytest tests/test_eval_hidden_miss.py -n 0 -q`: `22 passed in 14.87s`.
  - Full suite, `uv run pytest -q -n 3`: `1940 passed in 237.29s`; junit `errors="0" failures="0" skipped="0" tests="1940"`.
  - `ruff check` clean on both new files.
  - `s58-t6: in scope -- 4 files changed since open commit 127e39d, all declared`
- **Decisions made inside the task:**
  - Scored two rules, not one. The question as asked ("cannot tell") and a narrower one ("earlier frames only"). They tie on disk, and the search shows where they part.
  - The rules touch only a seen miss. A reading of finished or "cannot tell" is never changed, so no other label can move.
  - Earlier frames are asked on a seen miss under a level even where a trail end sits in the goal circle. `read_run`'s at-goal guard skips them only for goals in clear view, and these are not.
  - The play button came from frames.json, not assumed active.
  - Search sampled at stride 25, not walked whole (t20's full walk took 32 minutes).
- **For the record:**
  - `plan.md` #44: s58-t6 measured Colby's call. On 142 labelled runs a hidden-goal rule changes one label, `E6YBPSFZ9B` rejected -> verified (earlier frames see it arrive at frame 1); no miss handed out; rules-only misses stay 5. About 1 in 10 of the level courses deliver reads has a goal under a level plate (272 of 2,665, search sample). Options and Claude's pick (earlier frames only) in `knowledge/docs/hidden-goal-miss-proposal.md`. Moving `hidden_by` into the library is not needed: the level plate alone, about 20 lines, finds the same goals where the reader reads the course.
  - `plan.md` sequenced work, on Colby's yes: the `read_run` change in the proposal, with `E6YBPSFZ9B` as its test.
  - `observations.md` candidate: two rules that tie on every labelled run can still differ a lot on the courses the loop will play. Score a proposed rule on the search too, not only on the labelled runs.
  - `environment.md`, s58 tools: `uv run python -m scripts.eval_hidden_miss [--all] [--search STRIDE]`; `--all` about 15 minutes, `--search 25` about 7 minutes more.
- **Friction:**
  - Output to a file was block-buffered, so a background run showed nothing until it ended.
  - My first per-run table printed the reading after earlier frames as "today reads". It looked like the height boards read finished from the last frame. I split it into a last-frame column before quoting it.
- **Next:** Colby's call on the three options. On yes to 2 or 3, one task makes the `read_run` change in `trail.py` with the tests the proposal names.
