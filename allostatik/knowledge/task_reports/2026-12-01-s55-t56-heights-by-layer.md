# s55-t56 — One home for tile heights: `heights.py` gives each tile's height keyed by layer, and the validator stops copying its arithmetic (s55-t43's note).

**Status:** DONE

**In one paragraph:** tile heights have one home again. `heights.node_heights` yields each tile tree node with its layer, its cell and its height in small stackers, and `tile_heights` is now a thin view over it (kind, world cell, height), same tiles in the same order. The validator's copy, `_node_heights`, is gone: `_pillar_stacks` and `_rail_end_heights` call `node_heights`, and a pillar's lower surface uses the new `heights.layer_base`. Nothing the validator says changed. Over the 640 corpus courses that parse, every s55-t43 count is the same before and after: RAIL_DROP_LIMIT 15 rails in 13 courses (unlimited inventory), transparent levels over budget in 359 courses (PRO Vertical) and 280 (Core), the stacker budget in 535 (PRO Vertical) and 466 (Core), 281 courses with any violation against an unlimited inventory. A sha256 over every course's heights, rail-end heights, pillar stacks and full violation lists for all three inventories is identical too.

## Open (written before the work)

- **Goal:** A layer-keyed heights function in `heights.py`; `validator._node_heights` uses it. Third wave of parallel work after Colby's "use it all".
- **Scope:** traxgen/heights.py, tests/test_heights.py, traxgen/validator.py, tests/test_validator.py.
- **Budget:** 40 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* No behaviour change: every validator test and every corpus count from s55-t43 unchanged.
  3. *Miss cases:* a claim without evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.

## Close

- **What happened:** recorded the corpus counts and a fingerprint with a scratch script before touching code, moved the arithmetic, then re-ran the same script: identical output, fingerprint `0beb062aaf09...` both times.
- **What changed:** `traxgen/heights.py` (new `NodeHeight`, `node_heights`, `layer_base`; `tile_heights` wraps `node_heights`; the baseplate test is now `plates.BASEPLATE_LAYER_KINDS` instead of `layer_kind.name.startswith("BASE")`, the same two kinds); `traxgen/validator.py` (`_node_heights` removed, its two callers use `node_heights`; `_SMALL_STACKER_Y` points at `heights.SMALL_HEIGHT`); `tests/test_heights.py` (four tests: the two views agree on GDZJZA3J3T, each node keeps its layer, a tower's child stands 14 above it, the validator keeps no copy). `tests/test_validator.py` unchanged.
- **Evidence:**
  - Corpus, before and after (640 parsed, 168 parse failures): unl RAIL_DROP_LIMIT 15 violations / 13 courses; pro and core RAIL_DROP_LIMIT 15 / 13; pro transparent-level courses 359, core 280; pro INVENTORY_BUDGET_STACKERS 535 courses (952 violations), core 466 (817); unl any-violation courses 281. Fingerprint `0beb062aaf09cc6593b3b4b2209e5ce6f3f72226af22dce02f04ff8bf047dde5` both runs.
  - ruff on the four files: all checks passed.
  - Suite: `1605 passed, 57 skipped, 1 deselected in 305.85s`
  - `s55-t56: in scope -- 4 files changed since open commit 4c9a7a4, all declared` (before the commit)
- **Decisions made inside the task:**
  - `node_heights` yields a frozen dataclass rather than a 4-tuple, with `kind` and `world_cell` properties, so `tile_heights` is three fields of it.
  - `_small` stays in the validator for a pillar's upper layer: `layer_base` would read a baseplate upper end as 0 where `_small` reads -0.2 as -1, and this task changes no behaviour.
- **For the record:** `plan.md` or nothing: s55-t43's duplicated height arithmetic is retired; `heights.node_heights` is the one home, keyed by layer.
- **Friction:** `scripts/probe_corpus_rails.py` still carries its own reading of heights (`current`), pinned to `traxgen.heights` by a test; out of this task's scope, named here as the remaining copy.
- **Next:** none from this task.
