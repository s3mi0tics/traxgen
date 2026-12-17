# s59-t16 — the next unknowns: rank what the checker cannot yet judge, and plan the boards that would measure it

**Status:** DONE

**In one paragraph:** `scripts/plan_unknowns.py` ranks what the checker calls unmeasured, over a 1-in-997 sample of the search's courses at deliver's widest depth and over the app-saved tracks. The top unknown is a launch pad raised beside a lower piece: 65 of the 80 unmeasured courses in the sample, about 64,805 of 4,654,469. Four boards measure five of the top nine unknowns. They hold ten courses, all from Colby's set and all uploaded (10 of 12). Each test reads unmeasured on exactly its one rule and valid with that rule lifted. `scripts/night_plans/s60-unknowns.json` plays them in four probe rounds, about 18 minutes. `allostatik/knowledge/docs/s60-unknowns.md` explains them in plain words. One finding is for Colby: the second-marble switch refusal now fires on about 1 in 311 search courses with rails and the level on, which is the trigger s58-t48's state search was waiting for.

## Open (written before the work)

- **Goal:** Rank the reasons the checker answers UNMEASURED, over the app-saved corpus and over what the search could build with Colby's set, and for the top few write the measurement each needs (a board, its declared outcome, and how a night would play it), so the next night measures the unknowns that unlock the most valid boards.
- **Scope:** `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/night_plans/`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 120 minutes, no renders; at most 12 uploads, only for boards a plan round names; tests at `-n 1`.
- **Done check:**
  1. *Step:* a script that counts each UNMEASURED reason (corpus: `scripts.audit_checker_corpus`'s data; search: a sample of the walks `route_search` would make if the rule were known, where it can say), ranks them by courses unlocked, and for the top three to five names the smallest board that would measure the rule; build and upload those boards with existing probe helpers where they fit; write `scripts/night_plans/s60-unknowns.json` and a plain-words doc for Colby.
  2. *True after:* the doc lists the ranked unknowns with counts the script prints; each planned board passes `check_course` up to the one unmeasured rule and `validate_strict` against Colby's set; the plan's dry run prints every round.
  3. *Miss cases:* counts copied from older reports; a board whose miss could be blamed on more than one unknown; a rule decided by the planner instead of measured; a plan round with no declared outcome.
  4. *Reads:* `scripts.audit_checker_corpus` output, `traxgen/track_graph.py`'s UNMEASURED reasons, `vision.md`, the s58-t10 and s59-t4 reports.
  5. *Check:* `scripts.plan_unknowns` prints the ranking quoted in the doc, its test passes, and `night --dry-run --plan scripts/night_plans/s60-unknowns.json` prints every round.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **The ranking.** `uv run python -m scripts.plan_unknowns` counts each unknown in two pools.
    - The search: deliver's widest depth (3 middle pieces, one rail, levels, the standard square) is 4,654,469 courses. Every 997th was checked: 4,668. VALID 4,574, INVALID 14, UNMEASURED 80.
    - The corpus: 625 app-saved tracks, 49 of them built only from kinds in Colby's set.
    - It sorts by the search count, then Colby-kind tracks, then all tracks. The top nine, as `search (estimate) / Colby / all`:
      1. pieces side by side at two heights: 65 (64,805) / 8 / 8. Board step-down.
      2. a second marble at a switch: 15 (14,955) / 6 / 6. No board.
      3. a rail and a piece on one side: 0 / 16 / 406. Board rail-over.
      4. towers: 0 / 12 / 260. No board.
      5. rails at CATCH: 0 / 10 / 168. Board catch-rail.
      6. rail ends on a balcony or light base: 0 / 9 / 126. No board.
      7. BERNOULLI_SMALL_LEFT rails: 0 / 9 / 114. Board bernoulli.
      8. balconies: 0 / 9 / 108. No board.
      9. BERNOULLI_SMALL_RIGHT rails: 0 / 7 / 116. Board bernoulli.
    - Every unmeasured step in the search sample has a STARTER as its high piece. Commonest: STARTER 2 beside GOAL_BASIN 0 (13), STARTER 5 beside CURVE 0 (11), STARTER 2 beside CURVE 0 (10).
  - **The boards.** Four boards, ten courses, each one course from Colby's set. Each test reads UNMEASURED with exactly its reason, and VALID with that one rule lifted. Each control reads VALID. All ten pass `validate_strict` against `PRO_VERTICAL_STARTER_SET`, and the trail reader reads each with its goal in view. All ten were uploaded (10 of the 12 allowed):
    - step-down: `step2` UZZS7P4JUP and `step5` G8N55XYU7J (a pad 2 or 5 up, a GOAL_BASIN at 0 beside it); control `step0` PKASEE5GTD (the pad at 0).
    - rail-over: `rail_over_curve` ZO4GOXNRB9 (a pad 4 up, a 3-cell rail falling 4 into a basin, a CURVE at 0 under its first cell, its closed side to the pad); control `rail_clear` 3RZDMBJI54 (no CURVE).
    - catch-rail: `catch_rail` IWG9UZCJCF (the measured level at its NW corner, with a DROP 7 above a CATCH; a flat 2-cell rail out of the CATCH into a basin); control `catch_beside` WJEF6IGLCO (the basin beside the CATCH).
    - bernoulli: `bernoulli_left` 53BGHGUWAD and `bernoulli_right` R4TEGL8DMT (a pad 6 up, a turned 2-cell rail of that kind falling 6 into a basin); control `straight5` KSI4JZPSIC (a STRAIGHT rail falling 5, its measured limit).
  - **The plan.** `scripts/night_plans/s60-unknowns.json`: one probe round per board, tests first, then the control, `runs` 1, judged by `scripts.plan_unknowns --judge <board>`, declared outcome per round. The dry run prints all four, about 18 minutes, 0 uploads.
  - **The doc.** `allostatik/knowledge/docs/s60-unknowns.md`: the ranking, each board, what each outcome teaches, what gets no board and why.
- **What changed:** `scripts/plan_unknowns.py` (new), `tests/test_plan_unknowns.py` (new, 21 tests), `scripts/night_plans/s60-unknowns.json` (new), `allostatik/knowledge/docs/s60-unknowns.md` (new), this report.
- **Evidence:**
  - `task_check`: `s59-t16: in scope -- 5 files changed since open commit a16a952, all declared`.
  - `uv run pytest -n 1 -q tests/test_plan_unknowns.py`: 21 passed.
  - Two mutants, both killed: the rank key reordered (Colby tracks first) fails the rank test; a lift that passes everything fails the one-rule-only test.
  - `ruff check` on both Python files: all checks passed.
  - `uv run python -m scripts.plan_unknowns`: the ranking above, run twice on 2026-12-17 with the same counts (about 270 s each, most of it walking the 4.65 million candidates).
  - `uv run python -m scripts.night --plan scripts/night_plans/s60-unknowns.json --until 06:30 --dry-run`: `4 round(s) fit by estimate ... up to 0 of 750 uploads`.
  - The audit re-run (`scripts.audit_checker_corpus`): 674 app-saved courses, "as is" 1 / 0 / 673, as s59-t4 reported.
- **Decisions made inside the task:**
  - The ranking sorts by the search count first. Those are the courses deliver would hand out once the rule is known. The corpus counts come second and third.
  - One vocabulary for both pools. Whole-course reasons take `tower_census.blockers`' labels (every reason, not only the first, towers modelled). Walk reasons take a short label without cells or heights. The planner imports the census rather than copying the checker's refusals again.
  - An unknown counts as buildable from Colby's set when a course of his kinds holds it. That is read from the data, not listed by hand.
  - Each test and its control are separate courses. His set has one STARTER, so a board holding both would fail `validate_strict`.
  - "Isolates one unknown" is a check, not a claim. The test reads UNMEASURED with its exact reason. It reads VALID with that one check patched out. Every other board's patch leaves it UNMEASURED.
  - Board shapes follow the commonest forms. The step-down shape is the search's own (13 of 65). The rest come from a one-off corpus read (scratch, not committed):
    - A rail end with a piece beside it: CURVE 4 up beside CURVE 0, 24 rails, the commonest in the corpus.
    - BERNOULLI rails: all 2 cells long; a fall of 6 is commonest (LEFT 61 of 170, RIGHT 61 of 151); LEFT turns one way in 158 of 170, RIGHT the other in 137 of 151.
  - The rail out of a CATCH is flat. It keeps the measured DROP gap of 7 and changes one thing.
  - `runs` is 1, because each judge reads only a code's newest run, as `s59.json` does.
  - No board for the second marble at a switch (timing, not a rule), towers, balconies, balcony rail ends, or two tiles in one cell. Each is a model, not one rule.
- **For the record:**
  - **s58-t48's trigger has fired** (proposal for Colby, yes or no). `plan.md`'s #27 holds the state search on branch `s58-t48` "until a generated course sends two marbles through one switch". At deliver's widest depth, 15 of 4,668 sampled search courses (about 1 in 311, about 14,955 in all) read UNMEASURED for "a second marble reaches" a switch. s59-t5's census counted 0 at plain depth (no rails, no levels).
  - **The search's top unknown is a raised launch pad beside a lower piece:** 65 of 80 unmeasured courses in the sample, about 64,805 of 4,654,469. Every one has a STARTER as the high piece. The step-down board measures it.
  - Ten share codes uploaded 2026-12-17, pinned in `scripts/plan_unknowns.py`. The s60 plan is `scripts/night_plans/s60-unknowns.json`.
  - **A second CATCH unknown, not boarded.** Some saved rails run into a CATCH's side 2 from a higher piece, for example a STARTER 94 up to a CATCH 79 up. The CATCH rule lets a marble out by side 2. catch-rail measures the way out only.
  - **A broken window, named and not fixed:** `scripts/height_pieces.rail_cells` walks from one rail end in a straight line until it reaches the other end. A rail whose ends are not on one line, such as a BERNOULLI curve, loops forever in `place`. `plan_unknowns.bernoulli` adds its rail after `build` for that reason.
  - **A reading risk on step-down.** The basin sits right beside the raised pad, as in the search's courses. The trail reader's hidden-goal rule covers only courses with a drop piece, so it does not flag these. The judge prints the burst beside the trail as a second reading.
- **Friction:**
  - Swap stood at 11.3 of 12.3 GB, so the search sample, the corpus read and the tests ran one at a time.
  - The search sample takes about 270 s. Most of it is walking the candidates, not checking them.
  - Agent shell rules: scratch scripts ran with a `PYTHONPATH=` prefix, and the mutants were restored from a scratchpad copy because the file was not yet tracked.
- **Next:**
  - Play `scripts/night_plans/s60-unknowns.json` on the s60 night. Each answered rule becomes its own task, with the judge's lines as its evidence.
  - Colby's yes or no on merging s58-t48's state search.
  - Next boards, in ranking order: the BERNOULLI straight rail (a third test on the bernoulli board), a DROP 6 above its CATCH, a SPIRAL on the plate (its ports first, by ring board), and a rail into a CATCH.
