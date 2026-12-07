# s57-t8 — For-the-record items that never reached the record

**Status:** DONE

**In one paragraph:** I read every *For the record* section in the s52-s56 task reports and checked each item against the record. There are 246 items in 110 sections. 182 are folded, 26 were overtaken by a later decision or task, 10 are partly folded, and 28 were dropped. Most of the dropped items are small: code notes and corpus facts. Seven matter more. They are stale plan text that now says something false or queues finished work: item 7(a) (s57-t7's find), item 20's "87/13" corpus batch, #35 calling CATCH a goal, #8 still open though D125 answers it, #22 missing a cause, the s55 run-time findings, and the deliver timing in `environment.md`. The close can paste the proposed lines below.

## Open (written before the work)

- **Goal:** List every *For the record* item in the s52-s56 task reports and say, for each, whether `plan.md`, `log.md`, `decisions.md`, `observations.md` or `environment.md` carries it, so the s57 close can fold the ones that were dropped.
- **Scope:** none (report only).
- **Budget:** 2 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* the report holds one row per item: report, item text (short), status FOLDED (with the file and line), PARTLY (what is missing), DROPPED, or SUPERSEDED (by what), and a proposed line for each DROPPED item.
  3. *Miss cases:* an item marked FOLDED on a keyword match without the substance; reports skipped because they are long; an item marked DROPPED that a later decision superseded.
  4. *Reads:* `allostatik/knowledge/task_reports/2026-11-*-s5[2-6]-*.md` and `2026-12-*-s5[5-6]-*.md`, the canonical files.
  5. *Check:* a count of reports read and items found by status, against a grep count of *For the record* sections in those reports.
- **Outcomes declared before any live run:** none, because there is no live run. Expected: s57-t7 found one dropped item (plan item 7a); a handful more is likely, from s55's 70-plus reports.

## Summary

- **Reports read:** 111 (every `*s5[2-6]-*` report: s52 22, s53 8, s54 7, s55 73, s56 1).
- **Grep count:** `grep -il 'for the record' *s5[2-6]-*` gives 110. The one report without the section is s55-t68 (the final showcase). Its facts, 8 of 8 and the four codes, are in `log.md`'s s55 entry. So 110 sections were read, each one whole.
- **Items:** 246. Pointer lines ("see s55-t12", "nothing beyond t1's items", "none beyond the report") are not counted as items.

| Status | s52 | s53 | s54 | s55 | s56 | Total |
|---|---|---|---|---|---|---|
| FOLDED | 42 | 18 | 16 | 103 | 3 | 182 |
| SUPERSEDED | 5 | 0 | 2 | 19 | 0 | 26 |
| PARTLY | 4 | 1 | 0 | 5 | 0 | 10 |
| DROPPED | 11 | 0 | 1 | 16 | 0 | 28 |

- **How it was checked:** I pulled each section out of its report and read it in full. For each item I read the record entry that should carry it: the decision row body (D110-D133), the observation body (#74-#95 and the *Re-fired* lines), the plan bullet or question, the `environment.md` line, or the `log.md` entry. A keyword match alone did not count as FOLDED. Where an item asked for a code or doc change, I looked at the file. Line numbers are at `8bc79ac`.

## DROPPED — the close should write these

Most important first. "Where" is the file and line the proposed text goes to.

| # | Report | Item (short) | Where | Proposed line |
|---|---|---|---|---|
| 1 | s55-t47 | Plan item 7(a), `build_variant` delegating to `build_course`, is done | `plan.md:217`, item 7 | "(a) **DONE 2026-12-01 (s55-t47):** `build_variant` goes through `build_course`; the sweep-side guards now catch generator drift (5 to 8 failures on today's suite, -18 lines); docstring follow-ups in s55-t58, re-verified s57-t7." Leave (b) queued. |
| 2 | s52-t9 | Item 20's "first batch is the corpus ... the curve's 87/13 rail split first" is done: the split was the miner's mirror | `plan.md:209`, item 20 | Strike that sentence. Add: "s52-t9: the 87/13 split was the miner's frame error (D110), not a curve fact; the corpus batch is done." |
| 3 | s52-t15 | CATCH is not a goal; FINISH_ARENA is in-only on its rail side | `plan.md:317`, #35 | "s52-t15, D125: CATCH is not a goal. It passes the marble out by side 2. FINISH_ARENA is in-only on its one rail side (20 in, 0 out), so it is a goal candidate." #35 still lists CATCH among the goals. |
| 4 | s52-t13 | The funnel's {0, 2, 4} survives the frame fix | `plan.md:253`, #8 | "**ANSWERED 2026-12-01 (s55-t26, D125):** entrances {0, 2, 4}, played live into a CATCH; the corpus agrees in the corrected frame (s52-t13)." |
| 5 | s55-t19 | The play button reads inactive when no launch pad has a valid connection | `plan.md:271`, #22 | "**s55-t19:** the triangle also reads inactive when no launch pad has a valid connection, not only when a piece is misplaced (rails past their limit are not drawn, so no marble loads)." |
| 6 | s55-t45 | Run-time findings: a run's end times to ±0.25 s by file times; finished single-pad runs end 4.8 s after the first frame (n=75); the funnel adds ~3 s, the spiral ~1 s; no per-piece model | `plan.md`, *What is true now* (s55 block, near line 45) | As written in s55-t45's report: "A run's end can be timed from saved frames to ±0.25 s; its start only to ~1.3 s. Finished single-pad runs end 4.8 s after the first frame (n=75); route length barely moves it; the funnel adds about 3 s and the spiral about 1 s. No per-piece time model yet (s55-t45)." |
| 7 | s55-t45 | New open question: how long does each piece take? | `plan.md`, *Open questions* | "**#45 How long does each piece take?** -- new 2026-12-01 (s55-t45). Needs a known start and a clock finer than the frames. The grab-time half is built (s55-t59: `tap_time`, `frame_times`); video (`adb shell screenrecord`) is open. *Cheap test:* screenrecord one finished course three times." Race mode needs this. |
| 8 | s55-t55 (and s55-t41) | `environment.md`'s "A two-rail depth-2 pick takes about 2 minutes to search" is out of date | `knowledge/environment.md:76` | Replace with: "Sampled (D130): two-rail depth 2 about 10 s, depth 3 with rails about 26 s." |
| 9 | s55-t43 | Open: does a SMALL_LAYER use the same `transparent_levels` count as a LARGE_LAYER? Heights of a LIGHT_BASE and a DOUBLE_BALCONY under a pillar? | `plan.md`, *Open questions*, or a note on D131 | "D131 counts SMALL_LAYER against `transparent_levels` by assumption; neither of Colby's sets has a small level, so it is unmeasured. LIGHT_BASE and DOUBLE_BALCONY heights under a pillar are also unmeasured (s55-t43)." |
| 10 | s55-t49 | `read_ring_board`'s default `without_dir` reads `5H5NQ7HT7D/before.png`, which is the build tutorial | `plan.md`, item 18 or Deferred cleanup | "`scripts/read_ring_board.py:199` defaults `without_dir` to `FRAME_DIR / code`; for `5H5NQ7HT7D` that frame is the build tutorial (#68). The real frames are in `run_1`, `run_2`. Fix before `read_ring_board` is trusted again (s55-t49)." |
| 11 | s55-t71 | Observation candidate: a corpus outlier is a separate population when nothing sits between it and the limit | `observations.md`, new | "**A corpus outlier with a gap before it is its own population.** (candidate, s55) The five rails left past their limit are 16-21 over, with none between 1 and 15 over, among 14,602 (s55-t71). *How to apply:* check the gap before fitting a rule to an outlier." |
| 12 | s55-t23 | Observation candidate: a growing library slows the suite without failing it; watch wall time at close | `observations.md`, new (the 5.5-minute figure itself is folded at `plan.md:53`) | "**The suite got slow without a test failing.** (candidate, s55) End-to-end search tests grew to 16.6 minutes of wall time while all passed (s55-t22, t23). *How to apply:* report the suite's wall time at close, beside green." |
| 13 | s52-t7 | Two stale pointers | `knowledge/docs/plan-parked.md:51`, Deferred cleanup | "`docs/refs/layer-kinds-and-world-coords.md:42` still says 'No other fixtures probed yet' (s52-t7 read 599 courses); `scripts/probe_plate_arrangement.py:46` names 'item 5' for v7, which is item 8." Both are still there at `8bc79ac`. |
| 14 | s52-t11 | Deferred cleanup "walls with unexpected hex distance silently skipped" is resolved: no corpus wall falls outside {2, 3, 4} | `knowledge/docs/plan-parked.md:51` | Strike the entry, or add: "(s52-t11, D111: no corpus wall lands outside {2, 3, 4}; the skip stays for malformed input only)." |
| 15 | s52-t16 | The corpus holds several versions of some courses under one GUID (14 groups); dedupe by GUID for per-course counts | `knowledge/environment.md` (the corpus line) or `docs/refs/` | "The corpus holds 14 GUIDs with more than one saved version; dedupe by GUID when per-course counts matter (s52-t16)." |
| 16 | s52-t15 | Corpus builders feed switches by side 2 (LEFT 158 in vs 5 out; RIGHT 114 vs 4) and take marbles out by 0 and 4 | `plan.md:285`, #27, or D103 evidence | "s52-t15: real courses feed a switch by side 2 and take marbles out by 0 and 4, the direction D103 measured." |
| 17 | s55-t15 | Two pieces side by side, both 4 stackers up, pass the marble: the checker's equal-height adjacency, measured once | D123 evidence, or `plan.md` *What is true now* | "Equal-height neighbours off the ground pass the marble: a pad and a curve both 4 up (s55-t15, `out_of_curve`). Measured once." |
| 18 | s52-t13 | A rail end's height level `k` is measured from the tile's base and does not move with the tile's stacker height | D110 or D123 body, or `docs/refs/` | "A rail end's `exit_local_pos_y` is measured from its tile's base, not from the baseplate (s52-t13)." |
| 19 | s52-t4 | A trail's first stretch is hidden under the launch pad's top, so trails are found near a pad, not on it | D121 body | "A trail's first stretch is hidden under the pad's top; the reader looks for it near the pad (s52-t4)." |
| 20 | s52-t8 | The generator's baseplate layer id is 100 (`traxgen/generator.py:74`); no app-saved course uses it, and the app accepted it | `plan.md:250`, #5 | "traxgen's baseplate uses layer id 100, which no app course does; `FLW4TMLP5V` accepted it, so uniqueness may be all the app checks. Check before the generator writes towers (s52-t8)." |
| 21 | s52-t8 | `PillarConstructionData.lower_layer_id` also names towers and balconies (1,263 of 6,743) | Deferred cleanup | "`domain.PillarConstructionData.lower_layer_id` names a retainer, not only a layer (s52-t8); rename when that file is next in scope." |
| 22 | s55-t39 | `2JCPSXVBWQ` has a LARGE_LAYER at layer_height 0.0, a level lying on the baseplate; under +1 its tiles stand at 1 | `plan.md:303`, #39 | "s55-t39: `2JCPSXVBWQ`'s level sits at height 0.0, on the baseplate; under D128 its tiles stand at 1." |
| 23 | s55-t65 | The first clock-timed run: `OA59BR6E6Y` ended 5.53 s after the tap, first frame 0.56 s after it | `plan.md`, *What is true now* (with row 6) | "`analyze_run_times` times from the tap when frames.json has `tap_time`: `OA59BR6E6Y` ended 5.53 s after it (s55-t65)." |
| 24 | s54-t5 | A live run where the sparkle count missed and both the glow and the trail caught the finish | D116 evidence | "s54-t5: a live finish the sparkles missed, caught by glow and trail alike." Low value; the close may leave it out and say so. |
| 25 | s55-t42 | t42's TASK-OPEN named a file not in the repo (`scripts/update_docs_20260727.py`) | `log.md` s57 entry, one clause | "s55-t42's scope named a missing file; how the list was built is unchecked." Low value. |
| 26 | s55-t49 | On the standard square, one of the seven calibration cells (screen (1258, 940)) is under the toolbar; fits use six | `knowledge/environment.md:71`, the `probe_board_screen` line | "On the standard square one calibration cell sits under the toolbar; the fit uses six." |
| 27 | s55-t58 | `scripts/sweep_goal_rotation.py`'s control-failure message (~line 197) should take `sweep_starter_rotation`'s wording | Deferred cleanup | As written. Low value. |
| 28 | s55-t62 | s55-t54's report gives `STANDARD_SQUARE_SCREEN`'s (1,1) term as -60.91; the constant is -59.91 (its 22 px figure used the real one) | `log.md` s57 entry, as a correction | "Correction to s55-t54's report: the (1,1) term is -59.91, not -60.91; its figures stand." |

## PARTLY

| Report | Item | Where it is | What is missing |
|---|---|---|---|
| s52-t9 | The corpus channel agrees with the emulator; s45's "the corpus only half agrees" is withdrawn | D110; `plan.md:70` | `plan.md:106` (the s45 curve bullet) still says "The corpus only half agrees ... possibly height". It is marked superseded by s46's measurement, but not as a frame error. Add "(s52-t9: the half-agreement was the miner's mirror, D110)." |
| s53-t7 | Item 19's last open point, other goal pieces, is partly met by GOAL_BASIN | D117 body; `plan.md:62` | `plan.md:208` still ends "Left: the other three goal pieces." Change it to: "GOAL_BASIN done (D113, D117); FINISH_TRIGGER and FINISH_ARENA left." |
| s55-t42 | Plan item 10 is part done: 21 older files are lint-clean | `log.md` s55 reopen ("lint clean on the 21 older files (t42)") | `plan.md:220` still cites 72 findings with no s55 note. Add "s55-t42: 21 files clean." |
| s52-t1 | The pending store release is 2.8.1, dated 2026-10-12; the 10-07 date came from a different reading | `knowledge/environment.md:87` | `environment.md:13` still says "a newer release dated 2026-10-07". Correct it, or point it at line 87. |
| s52-t16 | #6 answered for generation | `plan.md:251` | Two things are missing. The open half: whether the app reads the GUID on load at all. And the option of minting `uuid.uuid4()` per generated course (no change now). |
| s52-t10 | #4 answered for position | D112; `plan.md:249` | A rail end on a balcony is always at local (0,0) (2,777 of 2,777). Columns 0 and 3 never use rows 5-7, unexplained. |
| s55-t4 | Caveats on the raised-pad reader | D121 (the raise is geometric, one frame) | Two misses end just past the in-goal cut, at 48.9 and 49.1 px against 45. That matters for s57's swap, since `IN_GOAL_PX` is under review. |
| s55-t62 | Basin trail ends depend on rotation: rotation 0 and rotation 1 sit ~30 px apart | `plan.md:37` says it for the goal rail | The basin is not named. Add it to the s57 goal-point-per-(kind, rotation) work, which needs it. |
| s55-t32 | Observation candidate: the first live run of a new course kind found a harness crash every offline test missed, because the fake player never produced a refused layout | #87 holds s55-t37's version of the lesson | s55-t32's firing is not named. Add "re-fired s55-t32" to #87, or the line "a fake must produce every state the real one can". |
| s55-t61 | Follow-ups outside its scope | s55-t67 did `perpetual_probe` (`CATCH_STEP_GAP`) and the tests | Still stale at `8bc79ac`: `scripts/probe_corpus_rails.py:327`'s comment calls 6 route_search's `DROP_GAP`; `scripts/height_pieces.py:57`'s `LEVEL_SMALL = 6` names the layer, while tiles stand at 7; its `*_rail`, `*_fall1`, `*_fall2` names now mean rise 1, fall 0, fall 1. These are Deferred cleanup. |

## FOLDED and SUPERSEDED

F = folded, with where. S = superseded, with by what. The line numbers are in `plan.md` unless a file is named.

- **s52-t1:** F #34 :295; F #33 :293; (env date: PARTLY).
- **s52-t10:** (#4: PARTLY); F straight-rail direction, D110.
- **s52-t11:** F D111; F #78; S balcony spans skipped, by s52-t12 and D112; (Deferred cleanup: DROPPED).
- **s52-t12:** F #4 :249, D112.
- **s52-t13:** F port tables and next pieces, :70 (D113, D114 done); S "not knowable from rails", by s52-t15, #76 and D125's live drops.
- **s52-t14:** F #11 :256; F #35 :317; F corpus sweep as a test, #78.
- **s52-t15:** F direction per side, :70 ("passive pieces only (#76)"); S CANNON side 5 mostly in, by D114 and s52-t21.
- **s52-t17:** F #21, :75 and observations.md:164; F env :88; S "both failed renders exited 0", by #77 (they exited 3).
- **s52-t18:** F item 2, :69; F vision.md:68.
- **s52-t19:** F D113; F vision.md:86; F #21 numbers, :75; S control image overwritten, by s53-t2 and D115.
- **s52-t2:** F item 23 done, :223; F sampling numbers, :73 (the UNJUDGED proposal went to D117's trail verdict); F #75.
- **s52-t20:** F generated routes finish, :69; F item 24 :225; F the re-fire at observations.md:164.
- **s52-t21:** F D114; F passive-only premise, :70; F #76.
- **s52-t22:** F D113 body (half-hole term); F item 2, :20.
- **s52-t3:** F #30 :287; F item 24 (c) :225.
- **s52-t4:** F item 24 (b) :225, env :65; (hidden first stretch: DROPPED).
- **s52-t5:** F #18 :267.
- **s52-t6:** F #24 :275; F #24's claim marked answered; F #75.
- **s52-t7:** F vision.md:47; F #10 :255; (stale pointers: DROPPED).
- **s52-t8:** F #5 :250; F the PROBOOK12 pillar note in #5; (two code notes: DROPPED).
- **s52-t9:** F D110; F #74; (s45 bullet: PARTLY; item 20: DROPPED).
- **s53-t1:** F order step, :66; F exit code, #77 and log.md:155.
- **s53-t2:** F #21 s53 :269; F item 18 (a) :207; F :66; F #80.
- **s53-t3:** F item 18 :207, D115.
- **s53-t4:** F the correction in log.md:156.
- **s53-t5:** F D116; F #79; F item 24 :225.
- **s53-t6:** F item 24 (a) :225; F env :93; F env :86.
- **s53-t7:** F D117; F re-fire at observations.md:170; (item 19: PARTLY).
- **s53-t8:** F :62; F env :94.
- **s54-t1:** F :56; F env :80; F D118; F #82.
- **s54-t3:** F #82.
- **s54-t4:** F D118 body ("every output path must be writable, before the first file is written").
- **s54-t5:** F :56; F s54's order step, :56 and log; F #21, observations.md:180; (D116 evidence: DROPPED).
- **s54-t6:** S the D117 amendment, by D119; F #81; F #21, env :80 and observations.md:180; F :59.
- **s54-t7:** S amend D117, by D119; F #37 :299; F item 16 :202; F the negative set, in s54's order line; F the W8IEN7MG92 finding in #81's body.
- **s55-t1:** F D119; F #36 :297, :50.
- **s55-t10:** F rail-end encoding, D123 ("a rail end names a layer cell and edge at y 0.27"); S first-rails bullet, by D123; S next rail board, by s55-t11.
- **s55-t11:** F D123; F `docs/refs/rail-specs.md:65` ("A rising rail is placement, not a path"); F the validator gap, D123 RAIL_DROP_LIMIT.
- **s55-t12:** F D123; F #85.
- **s55-t14:** F vision.md:68; F D127 (amends D118, `--rails`).
- **s55-t15:** F D123's piece list and goal rail; F #87; (adjacency: DROPPED).
- **s55-t17:** F vision.md:68; F sampling, D130; F #21, observations.md:190.
- **s55-t2:** F #36 :297; F D120; F #88.
- **s55-t3:** F D120.
- **s55-t4:** F #37 :299; F :51; F D121; (caveats: PARTLY).
- **s55-t5:** F item 16 :202, :52.
- **s55-t6:** F the palette, D122; S "search places only some pieces", by D127.
- **s55-t7:** F vision.md:16; F #38 :301; F env :75.
- **s55-t8:** F D127; F #38 :301 (the curve limit is in it); F D127 KIND_RANK.
- **s55-t18:** F #39 :304; F #40 :306.
- **s55-t19:** F D123 (limit+1, limit+2); F #40; (#22: DROPPED).
- **s55-t20:** F #39 :304 (8 courses); F #39's cheap test.
- **s55-t21:** F D124; F #39's cheap test (two-plate rebuild).
- **s55-t22:** F D124; F suite time :53; S pieces without a rule, by D125, D126 and :48.
- **s55-t25:** F the triggered review discharged ("Fired again by s55's generator and discharged in s55-t25").
- **s55-t26:** F #41 :308; F D126; F #86; S "the trail needs a level rule", by D129.
- **s55-t27:** F D121 body (`trail_layout` refuses, s55-t27); later narrowed by D129.
- **s55-t28:** F #41; F D125; S "a level piece sits higher by less than 1", by D128.
- **s55-t29:** F D125; S "the search places no levels", by D127; S "the cannon has no rule", by D126.
- **s55-t30:** F D126; F :48.
- **s55-t31:** F #42 :311; S "don't place them for deliver", by D129.
- **s55-t32:** F vision.md:68; F #42; (observation: PARTLY).
- **s55-t33:** F vision.md:68; F D126.
- **s55-t35:** F #42's evidence :311; F the codes at :47.
- **s55-t36:** F the next scaling step, D130.
- **s55-t37:** F #43 :313; F #87 ("Test what the app needs (a rail's retainer)").
- **s55-t38:** F #43.
- **s55-t39:** F #39 :303; F D128; (2JCPSXVBWQ: DROPPED).
- **s55-t40:** F #42 :310; F D129; F the out-of-date bullet, marked at :50.
- **s55-t41:** F sampling built, D130 (env timing: DROPPED under s55-t55).
- **s55-t42:** (item 10: PARTLY; the missing file: DROPPED).
- **s55-t43:** F #43's wrong layer, D131; F level pillars, D131; S the #39 count of 13, by D128 and s55-t71 (five left, :303); S the duplicated height arithmetic, by s55-t56 and D131; (open questions: DROPPED).
- **s55-t44:** F the item 20 proposal, :209; F token use not measured, :209 ("one night measured for its token use"); S "deliver runs no control", by s55-t73 and :45.
- **s55-t45:** F env :72; (findings and the open question: DROPPED).
- **s55-t46:** F log.md (s55 reopen, "three-piece THREEWAY/cannon routes 8/8 (t46)").
- **s55-t47:** S two docstring follow-ups, by s55-t58; (item 7a: DROPPED).
- **s55-t49:** F env :71; (two notes: DROPPED).
- **s55-t50:** F perpetual on the table, vision.md:68 and D133; F the loop verdict deferred to Phase 3, D133; S "does the cannon fire every lap?", by s55-t57 (:43).
- **s55-t51:** S "spread picks over kinds", by s55-t55 and D130.
- **s55-t52:** F D128; S "s56's first job is +1", done in s55-t61 and t67.
- **s55-t53:** F #42 narrower, :310; S the false misses, fixed in s55-t60 and D129.
- **s55-t54:** F :42 (s55-t62, t66).
- **s55-t55:** F sampling in deliver, D130; F kind spread, D130; (env timing: DROPPED).
- **s55-t56:** F one heights home, D131.
- **s55-t57:** F vision.md:68; F D133; F the loop is INVALID, D133.
- **s55-t58:** F the follow-ups done, log.md s55 reopen; (sweep message: DROPPED).
- **s55-t59:** F :45 (`tap_time`, `frame_times`); its finer-clock note is under the s55-t45 DROPPED row.
- **s55-t60:** F :44; F the column hand-off, D129 ("within `HANDOFF_PX` of its column up the screen").
- **s55-t61:** F D128 (+1); F D128 (falls fold into rising, drop 7); F #39 :303; (file follow-ups: PARTLY).
- **s55-t62:** F :42; S the control outcome question, answered by s55-t66 (outcome 1); (basin rotation: PARTLY; t54 typo: DROPPED).
- **s55-t63:** F D130 (amends D122). The scope note is folded as #89.
- **s55-t64:** F :44 (s55-t70).
- **s55-t66:** F the swap, in s56's order line and :37 (s56-t1 tried it). F the D100 amendment, owed when the swap lands; correctly not written yet.
- **s55-t67:** F D128 ("Amends D123 and D125").
- **s55-t69:** F :44 (7 of 8, one false miss).
- **s55-t70:** F :44.
- **s55-t71:** F #39 :303; (observation: DROPPED).
- **s55-t72:** F #39 :303 and the s56 order line.
- **s55-t73:** F :45.
- **s56-t1:** F :37; F #93; F #44 :315.

## Close

- **What happened:** I pulled the *For the record* sections out of all 111 s52-s56 reports and read them whole, 110 sections and 246 items. Each item was checked against the body of the record entry that should carry it. Where an item asked for a code or doc change, I looked at the file. 182 are folded, 26 superseded, 10 partly folded, 28 dropped.
- **What changed:** this report only.
- **Evidence:** `grep -il 'for the record' allostatik/knowledge/task_reports/*s5[2-6]-*` gives 110 of 111 files; s55-t68 has no section. Row counts in this report: 28 DROPPED rows, 10 PARTLY rows. Spot-checks at `8bc79ac`: `environment.md:76` still says "about 2 minutes"; `plan.md:209` still queues the 87/13 split; `plan.md:217` still queues 7(a); `plan.md:317` lists CATCH as a goal; `docs/refs/layer-kinds-and-world-coords.md:42` and `scripts/probe_plate_arrangement.py:46` are unchanged. `uv run python -m scripts.task_check s57-t8` printed: `s57-t8: in scope -- 1 files changed since open commit 8bc79ac, all declared`. The ledger's `TASK-CLOSED` line is left to the main session, as the brief said.
- **Decisions made inside the task:**
  - Pointer lines were not counted as items, because they hold no claim of their own.
  - An item fully replaced by a later decision is SUPERSEDED, even where the record never names the first item.
  - The two env timing items (s55-t41, s55-t55) are one DROPPED row, counted once, under t55.
  - Pure evidence items (rows 24, 25, 27, 28) are listed but marked low value; the close may leave them out, saying so in the log.
- **For the record:**
  - The s57 close folds the DROPPED table, rows 1-23 at least, and the PARTLY fixes, into the files each row names.
  - `observations.md` candidate: the close's fold is keyed on what each report changed, so items that name stale text elsewhere get lost. Over s52-s56, 28 of 246 items were dropped, 16 of them in s55's 73-task session. Most of the dropped items ask for an edit to an *existing* line (plan item 7, item 20, #8, #22, #35, an env line), not for a new entry. *How to apply:* the close greps each report's *For the record* for file and line targets and checks each one, rather than folding from memory of the session.
- **Friction:** the worktree guard refused a `sed` whose path came from a shell variable. Spelling the paths out worked. zsh does not word-split `$R`, so the first batch of greps matched nothing and looked like a clean result. Running the script under `bash` fixed it.
- **Next:** the s57 close folds the rows above.
