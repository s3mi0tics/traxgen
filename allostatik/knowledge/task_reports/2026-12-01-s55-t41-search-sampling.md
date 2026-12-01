# s55-t41 — The route search picks candidates by sampling while walking, not listing everything.

**Status:** DONE

**In one paragraph:** `route_search.sample_routes` picks `n` VALID routes spread over launch pads by walking only the pads it visits, never listing every candidate. Eight two-rail picks at depth 2 took 9.6 s (s55-t36's `deliver.candidates`: 121 s), all 8 strictly valid, on 8 different pads; depth 3 with one rail took 22.1 s, 8 pads. `_candidates` is now a chain over `_starts`, one start per launch pad then per level centre, in the same order, so every pinned output is unchanged. `deliver` is not wired yet: the main session does that.

## Open (written before the work)

- **Goal:** A sampling API in `route_search` that picks n routes spread over launch pads without materialising and sorting every candidate. Run in parallel with s55-t39 to t45 after Colby's "use it all" (05:30), each task in its own worktree with a disjoint scope; only the main session writes the ledger and the shared record.
- **Scope:** traxgen/route_search.py, tests/test_route_search.py.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* Picks for two-rail depth 2 in under 30 s (s55-t36: 121 s); every pick VALID; every pinned output unchanged.
  3. *Miss cases:* A slower path; picks that are all on one pad.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the task's worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none, no live run.

## Close

- **What changed:** `traxgen/route_search.py` (`_starts` cuts `_candidates` by launch pad and level centre without walking anything; `_candidates` chains them; new public `sample_routes`), `tests/test_route_search.py` (6 tests).
- **The API, and the call for `deliver`:**
  ```python
  sample_routes(inventory, *, plate_offsets, max_middle, n, rails=False, max_rails=1,
                min_rails=0, levels=False, accept=lambda r: True) -> list[Route]
  ```
  In `scripts/deliver.py`'s `candidates`, replace the `_candidates(...)` plus `spread(...)` pair with:
  ```python
  routes = sample_routes(
      inventory, plate_offsets=STANDARD_SQUARE, max_middle=max_middle, n=n,
      rails=rails, max_rails=max_rails, min_rails=max(min_rails, 1 if rail_only else 0),
      levels=levels,
      accept=lambda r: readable(r)
      and (not using or bool({k for k, _, _ in r.tiles} & using))
      and (not rail_only or bool(r.rails))
      and (not climb_only or any(drop < 0 for _, _, drop in r.rails)),
  )
  ```
  The rest of `candidates` (course_of, validate_strict, serialize) stays. `readable` is already implied by the search (`usable` excludes toolbar cells), kept for safety.
- **How it picks:** starts are listed (one per usable pad, then one per level centre). Pick `i` comes from start `i * len(starts) // n`, or the next untaken start that has a pick. A start's pick is its first route by `order_key` that `accept` passes and `_is_valid` calls VALID, so the deepest it reaches and the fewest rails. A first pass takes only starts reaching `max_middle`; a second fills from shallower ones. It returns fewer than `n` when not enough starts have a pick, rather than raising.
- **Evidence:** `task_check`: "s55-t41: in scope -- 3 files changed since open commit 249efc9, all declared". Full suite: 1553 passed, 53 skipped, 1 deselected in 292.90s. ruff clean on both files. Timings on this Mac: `n=8, max_middle=2, rails, max_rails=2, min_rails=1` 9.6 s, 8 picks, 8 pads, all `validate_strict`; `n=8, max_middle=3, rails, max_rails=1` 22.1 s, 8 picks, 8 pads, all depth 3; `n=8, max_middle=2, rails, levels` 1.2 s, 8 pads, 4 level routes.
- **Decisions made inside the task:** one pick per start, a start being a launch pad (all its ports and rails) or a level centre, so picks are always on different starts. Spacing is over starts, not routes, so level centres (listed after pads) get their share when `levels` is on. Shallower picks only fill a shortfall. Fewer than `n` is returned, not raised, matching `deliver.spread`'s behaviour.
- **For the record:** plan.md's s55 order step (4), "sample candidates while walking rather than listing them all", is built in the library (s55-t41); wiring it into `deliver` is the main session's. A two-rail depth-2 pick of 8 drops from about 2 minutes to about 10 s, which environment.md's s55 tools line should say once wired.
- **Friction:** none in the routine. The worktree started 78 commits behind, as the brief warned; resetting the branch to 249efc9 fixed it.
- **Next:** wire `sample_routes` into `deliver.candidates` (main session), then re-time `deliver`.
