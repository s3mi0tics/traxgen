# s58-t10 — the track rules against real courses

**Status:** DONE

**In one paragraph:** The rules call no saved course INVALID, but they can read almost none of them. As the checker stands it reads 0 of 674 app-saved courses. The app saves every baseplate at layer_height -0.2, and the checker refuses any layer off 0 that is not a level. Reading baseplates at 0, as `heights.py` already does, makes 1 course VALID (`QCRMPL7P75`) and none INVALID. Even with a rule for every piece, small levels counted as levels, and tiles allowed on pillar tops, only 8 courses get past the whole-course refusals. A second test does reach the corpus. Of 24,470 rail ends at a ruled piece, none sits on a side its rule calls closed. With the side mapping deliberately wrong, the same test finds hundreds to thousands, so it can fail.

## Open (written before the work)
- **Goal:** Run `check_course` over the app-saved corpus and list every course the rules call INVALID, since people save courses that work and each one is a place a rule may be wrong (#102).
- **Scope:** `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`.
- **Budget:** 90 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* parse every corpus course (`~/Claude/Projects/traxgen-corpus/raw/`, read-only), run `check_course`, and count VALID, INVALID and UNMEASURED, with the reason for each INVALID and the most common UNMEASURED reasons.
  2. *True after:* the report lists the counts, every INVALID course with its dead end, and a read of whether each INVALID looks like a rule error, a broken saved course, or a piece interaction the rules do not cover.
  3. *Miss cases:* courses that fail to parse dropped from the totals; duplicates counted twice (14 GUIDs recur); an INVALID explained without looking at the course.
  4. *Reads:* the corpus files, `traxgen/track_graph.py`.
  5. *Check:* the script prints the totals with the parse failures and duplicates counted separately, and its test pins the verdicts on two committed fixtures.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **The files.** 808 files. 700 parse as v3-v5 courses. 31 are SkyTrax (v7): they parse to another type, which the checker does not take. 77 are v2, which the parser refuses. 25 of the 700 repeat the GUID of 14 other courses, so 675 courses are checked once each. The repeats never disagree with their twin. One course, `FLW4TMLP5V`, is traxgen's own upload (its baseplate is at 0.0), so the tables count 674 app-saved courses.
  - **The ladder.** Each rung adds one change and reruns `check_course` on every course:

    | rung | VALID | INVALID | UNMEASURED |
    |---|---|---|---|
    | as is | 0 | 0 | 674 |
    | baseplates at 0 | 1 | 0 | 673 |
    | unmeasured pieces stop the marble | 1 | 0 | 673 |
    | small levels read as large | 1 | 0 | 673 |
    | tiles allowed on pillar tops (not drop pieces) | 1 | 0 | 673 |

    There is no INVALID on any rung. So there is no dead end to read.
  - **Why so little is checkable.** On the last rung, the first refusal for each course:
    - 152: a stacked cell (stacker towers, with pieces on top).
    - 142: more than one tile in one world cell. That is a level above baseplate cells that hold pieces. The checker allows it only for a drop piece over a CATCH.
    - 115: balconies.
    - 78: no STARTER (the course starts from another launcher), and 1 with two.
    - 50: a drop piece over its CATCH at a gap other than 7. Most often a SPIRAL 6 above (23).
    - 49: a rail end at a piece no rail run has measured. Most often THREEWAY (20).
    - 35: rail kinds other than STRAIGHT.
    - 7 courses get into the walk and stop at two pieces side by side at different heights.
  - **The one VALID course.** `QCRMPL7P75` ("KC_01_1"): a STARTER, six CURVEs, a CANNON, a GOAL_BASIN and 3 rails. Its saved route ends in its basin, which is what a saved course should do.
  - **The rail-end test.** Every rail end, of any rail kind, at the ground port of a lone piece the rules know. A builder joins a rail on purpose, so an end on a closed side would mean the rule and a saved course disagree. 24,470 ends in 632 courses, 12 kinds: 0 on a closed side. CURVE alone has 17,652. With the edge read straight as a world side, or mirrored, or turned one step, CURVE alone gets 1,726, 1,705 and 9,161 closed-side ends, and CROSS 1,095, 530 and 1,346 (a scratch run over a slightly wider set of ends, stacked cells included). So the test can fail, and the rules' open sides pass it.
  - **Pillar tops.** Saved courses put pieces on a pillar's top cell all the time: CURVE 2,045 of 8,753 level tiles (23%), STARTER 35%, CANNON 27%. Drop pieces almost never: DROP 0 of 153, funnel 0 of 63, SPIRAL 10 of 362.
- **What changed:**
  - `scripts/audit_checker_corpus.py`: the audit. It runs `check_course` on each rung, prints the file totals, the ladder, the refusals, every INVALID with the pieces around its dead end, the rail-end test and the pillar-top table. It does not change `track_graph.py`. Each rung is a change to the course data or the injected `rules`.
  - `tests/test_audit_checker_corpus.py`: 9 tests. Two corpus courses are inline as base64, pinned by sha256: `QCRMPL7P75` (UNMEASURED as is, VALID at baseplate 0) and `CABTUQ77JR` (UNMEASURED on every rung, in the walk). Also: a built dead end reads INVALID and is described; a rail end turned round a CURVE reads closed on sides 1 and 5 only; the file count keeps duplicates, v7 and v2 files apart; on the real corpus, no INVALID and no closed-side rail end.
- **Evidence:**
  - `task_check`: `s58-t10: in scope -- 3 files changed since open commit 552f7b5, all declared`.
  - `uv run pytest tests/test_audit_checker_corpus.py -n 0 -q`: 9 passed in 1.73 s.
  - `uv run pytest -q -n 3`: 1968 passed in 239.32 s.
  - `uv run python -m scripts.audit_checker_corpus` runs in about 2 s. Every figure above is from its output on 2026-12-07, plus the wrong-mapping counts from a scratch run of the same test.
- **Decisions made inside the task:**
  - Reused `scripts.probe_corpus_rails.load_corpus`. It drops files it cannot parse, so those are counted from the version in their header.
  - One course per GUID: the first file in code order. GUID 0 means no GUID (47 courses carry it, the ADVENT25 ones among them), so those are never duplicates.
  - A course with a baseplate at 0.0 counts as traxgen's, and is left out of the app-saved table.
  - Added rungs and the rail-end test beyond the contract. Without them the audit says "0 INVALID" about a checker that reads 0 courses, which tests nothing.
  - A piece with no rule stops the marble where it enters (`stop_rule`). So an INVALID on rungs 3 to 5 would be a dead end among measured pieces only.
- **For the record:**
  - **The checker refuses every course the app saves** (proposed fix, not applied). `track_graph._unmodelled` calls a baseplate at layer_height -0.2 "raised and not a level". `heights.py` already reads it as 0. The fix: skip `BASEPLATE_LAYER_KINDS` in that check. It only lifts a refusal, and on the corpus it turns up no INVALID. Today `render_course --course FILE` on a course saved in the app would always say UNMEASURED.
  - **The pillar-top refusal is probably too wide** (evidence, not applied). s55-t38 refused any tile on a pillar's top cell after one empty board, which had a DROP there. Saved courses put CURVEs there in 23% of level tiles, and DROPs and funnels never. Proposed: refuse drop pieces only (`DROP_ENTRANCES`). One render of a CURVE on a pillar top would settle it.
  - **No rail end in 24,470 sits on a side a rule calls closed.** This checks which sides open. It cannot check which side a track leads to, which way a marble goes, or heights. STARTER, GOAL_BASIN, the switches and the funnel open the even sides, so a mirror error would not show on them. Only a one-step turn would.
  - **What the corpus can and cannot say about #102.** Saved courses work. So the corpus can catch a rule that is wrong in shape, such as a mirrored side. It cannot catch a rule that is only too generous. A generous rule is the one that would hand out a miss labelled unverified valid.
  - **What to measure next, for the live queue.** No single piece rule makes more than one more course checkable: FLIP (`RBN5ON3U5A`), or TRAMPOLIN_0 with TRANSFER (`7S74HAVVKJ`). What blocks the corpus is modelling: stacker towers, and a level above occupied baseplate cells. From Colby's set, two cheap measurements head the refusal list: a STRAIGHT rail into a THREEWAY (20 courses) and a SPIRAL 6 above its CATCH (23). Outside it, the pieces held by the most saved courses are the stacker towers (279), CASCADE (250) and CURVE_TUNNEL (217).
  - **The corpus accounting**, for `environment.md`'s corpus line: 808 files, 700 v3-v5, 31 v7, 77 v2; 25 duplicate files of 14 courses; `FLW4TMLP5V` in it is traxgen's own upload.
- **Friction:** The worktree refuses compound shell commands, so scratch scripts ran with a `PYTHONPATH=` prefix and a full path. The first draft's loader counted v7 files as failures. They are SkyTrax, read by another parser into another type.
- **Next:** (1) The baseplate fix in `track_graph.py`, as its own task, with these two fixtures as its tests. (2) One render of a CURVE on a level's pillar-top cell, to narrow the pillar-top refusal. (3) A direction test from rail heights for the one-way sides (STARTER out, basin in, CATCH, CANNON), the part of a rule the rail-end test cannot see. (4) Then rerun this audit. The two modelling limits (stacked cells, a level above occupied cells) decide how much of the corpus a rule change can ever reach.
