# s58-t46 — which build palettes can the search serve?

**Status:** DONE

**In one paragraph:** The search serves almost any palette that has a launch pad and a goal. Every one of 100 palettes drawn the night runner's way reached the 200-route cap. The only empty palettes are ones missing a launch pad or a goal, and a palette of just a pad and a goal is served only by a bare pad-beside-goal course.

## Open (written before the work)
- **Goal:** The user story's input is "pieces I want to build with", not the whole set. Survey many random sub-palettes of the PRO Vertical Starter-Set offline and report which ones the search can build VALID routes from, how many, and what the empty ones lack.
- **Scope:** `scripts/palette_survey.py`, `tests/test_palette_survey.py`.
- **Budget:** 90 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* draw palettes the way `scripts/night.py`'s random palette does (and a few hand-picked small ones), run the search at deliver's depth on each, count VALID routes, and group the empty palettes by what they lack.
  2. *True after:* a table of palettes with route counts, the share that yield nothing, and the smallest palettes that still yield a course.
  3. *Miss cases:* palettes drawn differently from the night runner's; a palette called empty because the search timed out; counts without the depth they were searched at.
  4. *Reads:* `scripts/night.py` (`random_palette`), `traxgen/route_search.py`, `scripts/deliver.py`'s defaults.
  5. *Check:* the script reprints the table from a seed; its test pins two palettes' counts.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I built a survey that runs the search on a palette and counts VALID routes up to a cap. Setting: standard square, depth 3 middle pieces (deliver's default), plain search (no rails, no levels), cap 200 per palette, seed 0, 100 palettes per draw. Full routes are not counted past 200, so "200+" means 200 or more.
  - Night-runner draw (`random_palette`, always a pad, a goal and 1 to 4 middle kinds): 100 of 100 hit the cap. 0 empty. Every one also has 200+ routes that use a middle piece.
  - Coin-flip draw (each kind in or out, so a person can leave out the pad or the goal): 63 of 100 empty. 50 lack a launch pad, 13 lack a goal piece, 0 are unexplained. 37 hit the cap. 2 of the served ones only get a bare pad-beside-goal course.
  - Hand-picked: pad + goal + any one of curve, cross, threeway, switch or cannon gives 200+ routes using that piece. Pad + goal alone gives 200+ routes but none uses a middle piece. A palette with no goal, or no pad, gives 0.
  - Smallest palettes that serve a course with a middle piece: pad, one goal, one middle kind (for example `STARTER=1,GOAL_RAIL=1,CURVE=1`).
- **What changed:** `scripts/palette_survey.py` (new) and `tests/test_palette_survey.py` (new, 6 tests; two pin counts: pad + goal gives 20 at cap 20 with 0 middle routes, pad + curves with no goal gives 0).
- **Evidence:** `uv run python -m scripts.palette_survey --seed 0 --palettes 100 --cap 200` reprints the table. `uv run pytest tests/test_palette_survey.py -n 0 -q`: 6 passed. Ruff clean. task_check: `s58-t46: in scope -- 3 files changed since open commit 9c1d333, all declared`
- **Decisions made inside the task:** The cap is 200 because an exhaustive count of a rich palette ran past three minutes and was stopped. A palette is called empty only when the walk finished with none, never from the cap. I added a second, coin-flip draw because the night runner's draw cannot make an empty palette, so on its own it could not show what an empty one lacks. I also count routes that use a middle piece, because a bare pad-beside-goal course counts as VALID and would hide a palette whose pieces the search cannot use.
- **For the record:** Palette is not a limit on the night: the night's random palette never fails the search, so a failed round there will not be the palette's fault. A user who leaves out the pad or the goal gets nothing; deliver says so only by finding no route. Rails (`--rails`) and levels were not surveyed.
- **Friction:** None beyond the cap: exact counts are too slow to be worth it.
- **Next:** If wanted, survey with `--rails` and report how often deliver should warn "no launch pad" or "no goal" up front instead of searching.
