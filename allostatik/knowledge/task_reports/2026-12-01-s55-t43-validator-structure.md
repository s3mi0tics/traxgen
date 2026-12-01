# s55-t43 — The validator gaps the s55 height research named: a level stands on pillars that use stackers and pillars from the set; transparent levels are counted; a rail to a level piece is drop-limit checked.

**Status:** DONE

**In one paragraph:** the validator now checks the three structure gaps the s55 height research named. (1) RAIL_DROP_LIMIT finds a rail end's tile on the layer its retainer names, or on top of the stacker tower it names. Before, it looked up the world cell, so a DROP on a level over a CATCH was skipped. It now reads 14,602 of 16,286 corpus STRAIGHT rails, up from 11,169. It also catches s55-t37's first-run courses, the ones the app drew as empty boards. (2) Transparent levels (LARGE_LAYER and SMALL_LAYER) are counted against `inventory.transparent_levels`, beside the baseplates in INVENTORY_BUDGET_TILES. (3) A level's pillars are now stacks in INVENTORY_BUDGET_STACKERS. A pillar's lower cell never holds a tile (5,480 of 5,480 in the corpus), so its stackers hold the level up. Its height is the level's height above the pillar's lower surface: a layer, or a stacker tower's top. The structural `pillars` budget already counted the stacker towers (the STACKER_TOWER tree nodes). A format pillar is not one of those pieces, so it adds no structural count. The 13 ruff findings are fixed. Every s55 course from a run that played is still ERROR-free against Colby's set.

## Open (written before the work)

- **Goal:** Validator rules for those gaps, plus the two ruff findings in validator.py and the eleven in tests/test_validator.py. Run in parallel with s55-t39 to t45 after Colby's "use it all" (05:30), each task in its own worktree with a disjoint scope; only the main session writes the ledger and the shared record.
- **Scope:** traxgen/validator.py, tests/test_validator.py.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* The new checks fire on constructed over-budget courses and stay silent on every s55 course and on the corpus where it should be (counts reported).
  3. *Miss cases:* A new ERROR on corpus courses the app plays, unexplained.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the task's worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none, no live run.

## Close

- **What happened:** two corpus probes came first.
  - Pillars: 6,743 in 640 courses. Every one whose lower end is a layer stands on an empty cell (5,480). 1,128 stand on a stacker tower's retainer, 110 on a LIGHT_BASE and 25 on a DOUBLE_BALCONY. Levels have 3 pillars each (2,247 levels), with 1 exception that has 2. No pillar came out with a negative height.
  - Rail ends: 28,028 STRAIGHT rail ends name a layer, and each one lands on a cell whose tree holds exactly one tile. 1,805 name a stacker tower at (0, 0), and that tower always has one child. The rest are balconies and double balconies.
  - Then the three rules. Tower ends read at the tower's child (tower top + child h) are within their limit on 1,071 of 1,075 corpus rails. Read at the tower top instead (14 lower), only 562 of 1,075 would be within it. So the child reading is the one that fits.
- **What changed:** `traxgen/validator.py`:
  - `_node_heights`, `_small` and `_rail_end_heights` resolve an end per retainer;
  - `_check_rail_drop_limit` uses them;
  - `_pillar_stacks` feeds INVENTORY_BUDGET_STACKERS;
  - `_LEVEL_LAYER_KINDS` and the transparent-level sub-check sit in INVENTORY_BUDGET_TILES;
  - the two docstring line-length fixes.

  `tests/test_validator.py`:
  - 13 new test functions (16 cases);
  - the baseplate-only test now filters to baseplate messages, since its four levels are now over Colby's one;
  - the 11 lint fixes: module-level `_ORIGIN` and `_EAST` replace the `HexVector` defaults, tuple unpacking replaces concatenation, one docstring is shortened, and `Inventory` is imported. No behaviour change.
- **Evidence:**
  - `task_check`: `s55-t43: in scope -- 2 files changed since open commit 249efc9, all declared`; after the report: `s55-t43: in scope -- 3 files changed since open commit 249efc9, all declared`.
  - `tests/test_validator.py`: 175 passed. Ruff: clean on both files.
  - Full suite: 1563 passed, 53 skipped, 1 deselected in 277.58s (the 53 skips are gitignored screenshots absent from this worktree).
  - Corpus, 640 parsed (168 fail to parse). Old is 249efc9; new is this commit:
    - **RAIL_DROP_LIMIT**, unlimited inventory: old 10 rails in 8 courses; new 15 rails in 13 courses. The 5 new courses are 47KFF928KZ, 9WRI8DVS4T, ANR3TFLSJG and UEPHSNS3GT (each a tower end) and MAJFWZGBRU (a level to baseplate rail, 4 cells, 4 to 13). They belong with #39's outliers: about 0.3% of tower-end rails and 0.6% of level-to-baseplate rails. STRAIGHT rails with both ends read: 11,169 before, 14,602 now, of 16,286.
    - **Transparent levels** over budget: against PRO Vertical (1), 359 courses; against Core (2), 280. Every corpus course with more than one level fires. These are app-saved courses built from more than these sets, so ERROR is right for a budget rule: the course needs pieces the set does not have.
    - **INVENTORY_BUDGET_STACKERS** with pillar stacks: against PRO Vertical, 489 to 535 courses; against Core, 399 to 466. Against an unlimited inventory, none.
    - Against an unlimited inventory, nothing else changed: 279 to 281 courses with any violation, and both new ones are RAIL_DROP_LIMIT.
  - s55 courses: 64 from `screenshots/deliver/*/c*.course` and 17 from `height_pieces/*.course`, all validated against PRO_VERTICAL_STARTER_SET. 77 have no ERROR, the same as before. The 4 that now fire are `deliver/20261201-035316/c1` to `c4`, s55-t37's first run. Their rail's level end named the baseplate, and the app drew all four as empty boards. They now read pad 7 or 8 against the CATCH at 0, which is past the limit. The fixed run, `20261201-035839`, is clean. Every level course in that set uses 1 level and 3 pillars of 6 (18 stacker units).
- **Decisions made inside the task:**
  - Transparent levels sit in INVENTORY_BUDGET_TILES next to the baseplates, not in STRUCTURAL. Both are top-level `Inventory` counts, and StructuralInventory is the PRO structural pieces.
  - LARGE_LAYER and SMALL_LAYER share the one count, because the inventory has one field. LARGE_GHOST_LAYER is not counted: no corpus course has one.
  - Pillar stacks join the existing stacker rule rather than getting a new rule. Stackers are one pool, so two rules would count them twice.
  - These ends stay unread, so their rails are skipped: a pillar or rail end on a LIGHT_BASE, a DOUBLE_BALCONY or a single balcony (heights not modelled), and a layer cell holding more than one tile.
  - No new ERROR rule for which pillar kind holds a level: the corpus only says what a pillar stands on, and every case reads consistently as stackers.
- **For the record:**
  - `plan.md`, #39: the RAIL_DROP_LIMIT outliers grow from 8 to 13 courses. 4 are tower ends and 1 is a level to baseplate rail. The cheap test is unchanged.
  - `plan.md`, #43: the validator now catches the second cause s55-t37 hit, a rail end naming the wrong layer, as a RAIL_DROP_LIMIT ERROR. That works only when the wrong tile's height breaks the limit; it is not a general check.
  - `decisions.md` candidate: a level pillar is a stack of stackers from its lower surface (a layer cell, empty in all 5,480 corpus cases, or a stacker tower's top) up to the level. It counts against the stacker budget. Transparent levels count against `Inventory.transparent_levels`.
  - Open: does a SMALL_LAYER take from the same `transparent_levels` count as a LARGE_LAYER? Neither of Colby's sets has a small level. Also open: the heights of a LIGHT_BASE and a DOUBLE_BALCONY when a pillar stands on them.
  - Broken window: `heights.tile_heights` reports world cells, so it cannot say which layer a tile is on. `validator._node_heights` repeats its arithmetic, keyed by node. A node-keyed form in `heights.py` would remove the copy, but that file was out of this task's scope.
- **Friction:** this worktree's sandbox refuses a shell command that combines a version-control call with anything else, or feeds a script that names it. So every such call ran on its own, and this section was written from a file in the scratchpad.
- **Next:** merge, then the session close folds this report in.
