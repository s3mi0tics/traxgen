# s54-t1 — `generate` hands out courses from the route search

**Status:** OPEN

**In one paragraph:** _written at close_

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
