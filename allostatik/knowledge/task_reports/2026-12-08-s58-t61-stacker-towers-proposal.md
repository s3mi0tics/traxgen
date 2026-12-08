# s58-t61 — stacker towers in the checker: what it would take

**Status:** DONE

**In one paragraph:** Towers alone make no corpus track checkable. 260 of 625 tracks hold towers, and every one is also held back by something else, usually six or more things. Only 2 need just one other rule ("a rail and a piece on one side"). The tower model itself is cheap and mostly measured. The corpus pins a tower at 14 small stackers from both sides, by D128's method, and the validator already reads rail ends at towers. What is left is one board from Colby's kinds. The proposal is `allostatik/knowledge/docs/stacker-towers-in-the-checker.md`. Its pick: build that board and towers into the checker as generator work, so the search can use Colby's 12 towers, and do not expect corpus coverage from it.

## Open (written before the work)
- **Goal:** s58-t10 found the checker cannot read 674 app-saved courses, and the largest single refusal is tiles on stacker-tower cells (152 courses), then a level above occupied baseplate cells (142) and balconies (115). Work out what measuring and modelling stacker towers would take, so Colby can decide whether the next measured pieces should be the corpus's, beyond his own set (#35, vision's "Beyond the starter set").
- **Scope:** `allostatik/knowledge/docs/stacker-towers-in-the-checker.md`, `scripts/tower_census.py`, `tests/test_tower_census.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* count, over the corpus, how towers are used (heights, what stands on top, how often a route passes over one), say which rules the checker would need and which of them are already measured (D123, D128), and propose the cheapest board that would measure the rest.
  2. *True after:* the doc names how many more corpus courses would become checkable per rule added, and what each rule needs measured.
  3. *Miss cases:* a count with no command behind it; a rule assumed rather than measured; courses blocked by two refusals counted as unblocked by one.
  4. *Reads:* s58-t10's report and `scripts/audit_checker_corpus.py`, the corpus, `traxgen/track_graph.py`, `traxgen/heights.py`.
  5. *Check:* `scripts/tower_census.py` reprints every count in the doc; its test pins one fixture.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **How towers are used.** 298 of 674 app-saved courses hold towers: 7,196 of them (5,743 closed, 1,453 opened) in 4,572 runs. 2,180 runs carry nothing (they hold walls), 2,011 carry a track piece, and 378 a double balcony. 73% of the pieces on top are kinds in Colby's set; CURVE is 1,050. 1,416 of 1,939 pieces on layer-rooted runs have a rail end at their tower.
  - **Every reason, not just the first.** The census lists every whole-course reason the checker would give, with towers modelled. On all 674 courses it agrees with `check_course` on whether the walk is reached: 0 disagree. 49 courses have no STARTER and no goal (towers and walls only), so 625 are tracks.
  - **Towers alone let in 0 tracks.** Towers plus one other reason: 2 (6ZFQ83RUN3, K22J65OK7J, both "a rail and a piece on one side"). Towers plus two to five others: 17. Six or more: 241.
  - **Rules in order** (s58-t42's two measured rules, then towers, then greedy): 9 tracks reach the walk today, 17 after THREEWAY rails, still 17 after towers, 63 after twelve rules. Picked by tracks alone, towers come tenth and let in 4.
  - **The biggest reasons are modelling.** A rail and a piece on one side: 406 tracks. Two tiles in one cell: 278. Towers: 260. Of 5,048 rail ends with a piece beside them, 3,371 sit higher than the piece, so the rail passes over it.
  - **Under every what-if** (towers, small levels as large, unruled pieces stop, THREEWAY rails, rail beats the piece beside it), 4 tower tracks reach the walk. All 4 stop at "pieces side by side at different heights". None reads INVALID.
  - **Tower height.** Over 616 STRAIGHT rails whose ends stand on different numbers of towers: at 14, 1 rail is past its limit (ANR3TFLSJG, #39's outlier); at 13, 11; at 15, 35. At 14, 26 rails sit exactly at the limit with the towered end higher, and 2 with it lower (LP9A5TZ83B, P8DI6A9YE4). So 14 is pinned from both sides.
- **What changed:**
  - `scripts/tower_census.py`: the census. It prints every count in the doc. `collapse_towers` is the tower model, written as a change to the course, so the real checker walks it. `blockers` lists every whole-course reason. `rules_in_order` adds rules greedily. `tower_window` reads the tower's height from rails. `what_if_walk` patches two checker names at runtime for a what-if only; `track_graph.py` is unchanged.
  - `tests/test_tower_census.py`: 9 tests. The fixture is corpus course 6ZFQ83RUN3, inline and pinned by sha256: its six runs, the model keeping every piece where `heights.py` puts it, rail ends moved off towers, both reasons found, the what-if walk's stop. Also synthetic tests of the window and the ordering, and the corpus agreement (skips without the corpus).
  - `allostatik/knowledge/docs/stacker-towers-in-the-checker.md`: the proposal, with the board and the options.
- **Evidence:**
  - `task_check`: `s58-t61: in scope -- 4 files changed since open commit f120b4f, all declared`.
  - `uv run pytest tests/test_tower_census.py -n 0 -q`: 9 passed in 1.42 s.
  - `uv run ruff check scripts/tower_census.py tests/test_tower_census.py`: all checks passed.
  - `uv run python -m scripts.tower_census`: every figure above and in the doc, on 2026-12-08. The past-limit and at-limit rails were named by a scratch run of the same `rail_heights`.
- **Decisions made inside the task:**
  - Counted on s58-t16's reading (baseplates at -0.2, pillar tops), written into the census as course changes, since s58-t16 is not merged.
  - Started the order from s58-t42's two rules, since both were measured live tonight (s58-t29).
  - Left out the 49 courses with no STARTER and no goal: they are tower-and-wall builds, not tracks. 6 of the 8 "towers plus one reason" courses were these.
  - Split "not one STARTER" into "no STARTER (another launcher)" and "several STARTERs": they are different rules.
  - Treated the switch's two-marble guard as inside the walk, since it fires at the launch. Without that, 3 courses disagreed.
  - A tower run with nothing on top becomes an empty cell. That is a modelling choice, named as unmeasured in the doc.
- **For the record:**
  - **Towers alone make no corpus track checkable** (0 of 625; 2 need one other rule). Measuring towers buys generator reach, not corpus coverage.
  - **A tower is 14 small stackers, pinned from both sides by the corpus** (616 rails; 1 past at 14, 11 at 13, 35 at 15; 26 and 2 at the limit). Candidate amendment to D128's family, or a note on `heights.TOWER_SMALL`, which docs/refs/tree-node-height-semantics.md still calls an assumption.
  - **The largest whole-course reason in the corpus is "a rail and a piece on one side"** (406 tracks). The checker ignores height there; 3,371 of 5,048 such rail ends pass above the piece.
  - **The proposed board** (doc, "The cheapest board"): two rings, closed and opened tower, a STARTER on 22, long rails at their limit into and out of a CURVE on a tower, into a GOAL_BASIN. Optional third ring: a rail over a lower piece.
  - **Corpus accounting:** 49 of 674 app-saved courses have no STARTER and no goal (38 of them with towers).
  - **Decision for Colby:** options A to D in the doc; pick B as generator work.
- **Friction:** The worktree refuses heredocs and `cd`, so scratch scripts ran with a `PYTHONPATH=` prefix from the scratchpad. A `sed -i` edit changed the script under the Edit tool, which then wanted a fresh read.
- **Next:** (1) Colby's call on the doc's options. (2) If B: a task that builds the board (`scripts/tower_board.py`, two or three rings, upload) and plays it, outcomes declared as in the doc. (3) Then towers in `track_graph.py` on a branch, with `collapse_towers`'s fixture as its test and the search allowed to place towers.
