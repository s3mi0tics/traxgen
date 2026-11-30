# s54-t1 — `generate` hands out courses from the route search

**Status:** DONE

**In one paragraph:** `generate --set vertical-starter --board standard-square --search [--count N] [--max-pieces K]` now writes courses grown by the route search, which lives in the library as `traxgen/route_search.py`. Every course is VALID under `check_course` and passes `validate_strict` before anything is written, and the command prints `checker: VALID` beside the claim. Courses come out with the most pieces first, in the same order every run. The default command's bytes are unchanged, and `scripts/search_routes.py` is now a thin caller that finds the same 1,473 / 6,441 / 25,825 routes. Built as a pstack arena: three runners (Opus, Fable, Sonnet) built the same design in separate worktrees, a Fable judge scored them 29 / 28 / 25, and Opus's build became the base, with four grafts.

## Open (written before the work)

- **Goal:** `python -m traxgen generate --set vertical-starter --board standard-square --search` writes courses grown by the route search from the set's own pieces, each one `check_course` VALID and strictly valid before it is written, and the search lives in the library rather than in `scripts/`.
- **How it runs:** Colby asked for it as a pstack playbook with many agents (s54). pstack 0.9.160's *Feature* playbook: trace, architect, then arena (three runners on three model families, each in its own worktree, plus a cross-judge from another family), then I pick a base and graft onto it in this checkout. Then interrogate (adversaries who must prove each finding by running something). The goal was approved by Colby's "you know the goal" message, and the API was left to me.
- **API, decided here (reversible):** `--search` is a new flag. It needs `--board standard-square` and otherwise exits 2. `--count N` defaults to 1, and `--max-pieces K` caps the pieces between pad and goal. Courses come out in a fixed order, the most pieces first, so every run gives the same bytes. Only kinds in the set are used, and no more of each than the set holds. With no `--search`, the command gives exactly the bytes it gives today. Next to the existing `claim:` line, every course also prints `checker:` with `track_graph`'s verdict.
- **Scope:** `traxgen/route_search.py` (new), `traxgen/__main__.py`, `traxgen/layout.py`, `traxgen/ring_board.py`, `scripts/search_routes.py`, `scripts/probe_two_marbles.py`, `scripts/probe_goal_basin.py`, `tests/test_route_search.py` (new), `tests/test_search_routes.py`, `tests/test_main.py`, `tests/test_probe_two_marbles.py`, `tests/test_probe_goal_basin.py`, `tests/test_ring_board.py`.
- **Budget:** about two hours of agent time. No render in this task. The live render is s54-t2.
- **Done check:**
  1. *Step:* move the search into `traxgen/route_search.py`, wire `--search` into `__main__.py`, and make `scripts/search_routes.py` a thin caller of the library.
  2. *True after:*
     - `generate --search` writes N courses, each VALID under `check_course` and passing `validate_strict`.
     - The default `generate` bytes are unchanged.
     - No library module imports `scripts`.
     - `scripts/search_routes.py` still counts the same routes it did at `0e92692`.
  3. *Miss cases:*
     - The CLI writes a course the checker does not call VALID.
     - The search uses a kind the set lacks, or more of a kind than the set holds.
     - The default bytes drift.
     - The library still reaches into `scripts/`.
     - The route count changes silently.
     - Two runs give different bytes.
  4. *Reads:*
     - The suite under `uv run pytest`.
     - `generate` output for the default case and for `--search --count 3`, each rechecked by `check_course` in a separate process.
     - `grep -rn "from scripts" traxgen/`.
     - `scripts.search_routes`'s printed count at `0e92692` and at the close.
  5. *Check:* the suite passes. Every course `--search` writes reads VALID when rechecked. The default sha256 matches the one at `0e92692`. The grep is empty. The route count matches.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** ran pstack 0.9.160's *Feature* playbook as a workflow (`wf_239108bc-0c6`, 7 agents, ~1.7M subagent tokens, 32 min):
  - Two Sonnet tracers mapped the search and the CLI.
  - An Opus architect fixed the data shape and the public API.
  - Three arena runners (Opus, Fable, Sonnet, effort high) each built it in its own worktree.
  - A readonly Fable judge scored them against the architect's six-item rubric and proved its claims by running commands.

  All three builds gave identical bytes, exit codes and route order. Their differences were structure and tests. I read the base end to end, cherry-picked it, and grafted by hand:
  - Fable's one-argument `scripts.search_routes.course_of`. Opus and Sonnet had broken s53's documented rebuild recipe, and a new test now pins it.
  - Fable's `SEARCH_BOARD` constant.
  - Fable's assertion that every middle kind is in `MIDDLE_TRACKS`.
  - Sonnet's `_single` wrapper.
- **What changed:** `traxgen/route_search.py` (new), `traxgen/__main__.py`, `traxgen/layout.py` (`WorldTile` and `world_placements`, which moved from `scripts/probe_two_marbles.placements`, now deleted), `scripts/search_routes.py`, `scripts/probe_two_marbles.py`, `scripts/probe_goal_basin.py`, `tests/test_route_search.py` (new), `tests/test_search_routes.py`, `tests/test_main.py`, `tests/test_probe_two_marbles.py`, `tests/test_probe_goal_basin.py`.
- **Evidence:**
  - `s54-t1: in scope -- 11 files changed since open commit 3d071f2, all declared`.
  - Suite: 1331 passed, 1 deselected, with 2 failures from my own graft typo, fixed. The affected files then passed 38/38. Ruff is clean on every changed file.
  - Default generate: sha256 `1ede9be9e5a843b1...`, unchanged.
  - `--search --count 3`: `s-1..s-3.course`, 355 B each, `48d867ff4505` / `3a41de9d47a3` / `cd61bdf3aac0`. Each reads VALID and passes `validate_strict` when re-parsed in a fresh process.
  - `grep -rnE "^\s*(from|import) scripts" traxgen/` is empty.
  - `scripts.search_routes` finds 1473 / 6441 / 25825 routes at `--max-middle` 1 / 2 / 3, matching `0e92692`.
  - Every runner reports the route order is unchanged: the pre-move digest matches at depths 0 to 5.
- **Decisions made inside the task:**
  - The API in *Open* above (mine, reversible).
  - The architect's `order_key` sorts by pad, then tiles. So the first few courses share a pad and a first curve, and N courses are a deterministic neighbourhood, not a varied spread.
  - Candidates are sorted unchecked and checked lazily. That's legal because filtering a sorted list keeps its order. It takes about 2 s for depth 3.
  - The inventory cap is enforced during the walk, and it removes no route for vertical-starter up to depth 5.
  - The Opus base's `test_layout.py` cases and its new `tests/test_package_boundary.py` (a regex guard that `traxgen/` never imports `scripts`) were outside this task's declared scope. They go to s54-t2, not into a widened t1.
- **For the record:**
  - `plan.md`: order step (1) is done for the command. *What is true now*: `generate --search` hands out checker-VALID courses.
  - `environment.md` *s54 tools*: the command line, and that `scripts.search_routes.course_of(route)` still works.
  - `decisions.md`: the `--search` API (the flag needs the standard square; count and max-pieces; most pieces first; nothing is written unless every course passes).
  - `observations.md` candidate: three builds run from one fixed spec came out identical in behaviour and differed only in structure. The arena's value here was the judge running the s53 recipe, which caught a regression two of the three builds shared. No test held that recipe.
- **Friction:** the workflow's `isolation: "worktree"` put the worktrees inside the repo (`.claude/worktrees/`), where `task_check` counts them as changed files. I removed them once their branches were committed.
- **Next:** s54-t2 adds the two out-of-scope test files. s54-t3 runs interrogate on this diff. Then the live render.
