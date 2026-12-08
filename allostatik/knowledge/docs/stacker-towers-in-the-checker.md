# Stacker towers in the track checker: what it would take

s58-t61, 2026-12-08. Every number here is printed by one command, with no renders:

    uv run python -m scripts.tower_census

## The answer

Teaching the checker towers is cheap, and most of it is already measured. But towers alone make **no** saved course checkable. 260 corpus tracks hold towers, and every one of them is also held back by something else. Usually it is six or more other things.

So towers are a poor next measurement if the goal is reading more of the corpus. They are a good one if the goal is letting the generator use the 12 towers in Colby's own set. One board measures what is left.

## What a tower is, in the file

A stacker tower (`STACKER_TOWER_CLOSED`, or `STACKER_TOWER_OPENED` with a cutout) is a tree node in a cell. Its children stand on top of it: another tower, a track piece, or a double balcony. Walls hang between towers, and balconies hang on walls.

The checker refuses any cell whose tree has children ("a stacked cell"). That was s58-t10's 152 courses. It was a first refusal only, so it hid the rest.

## How towers are used (674 app-saved courses)

- 298 courses hold a tower. There are 7,196 towers: 5,743 closed and 1,453 opened.
- They stand in 4,572 runs. A run is towers stacked one on another. 3,108 runs are one tower, 961 are two, and 11 are nine.
- On top of a run: nothing in 2,180 runs (those hold walls), a track piece in 2,011, and a double balcony in 378.
- The pieces on top are mostly Colby's kinds: 1,468 of 2,011 (73%). CURVE leads with 1,050, then CROSS 138 and THREEWAY 98.
- A marble reaches the piece on top mostly by rail. Of 1,939 pieces on runs that stand in a layer cell, 1,416 have a rail end at their tower. 309 more have only a piece beside them at the same height, and 214 have neither.
- 226 courses have a rail end at a piece on a tower. Of 2,325 such ends, 1,840 are STRAIGHT rails at a ground port.

## What the checker would need, and what is measured

1. **A piece on towers stands 14 small stackers higher per tower**, plus any stackers under each tower. `heights.py` already does this arithmetic.
   - *Corpus: measured from both sides, by D128's method.* Take the 616 STRAIGHT rails whose two ends stand on different numbers of towers. With a tower 14 tall, 1 rail is past its limit: ANR3TFLSJG's, which is already #39's outlier. With 13, 11 rails are past. With 15, 35 are. At 14, 26 rails sit exactly at their limit with the towered end higher, so 15 would break them. 2 sit at it with the towered end lower (LP9A5TZ83B, P8DI6A9YE4), so 13 would break them.
   - *Live: not measured against a rail limit.* PROBOOK12's launch pad stands on two towers. It has played live, and its variant THIIEUH35Z finished (s41, s55-t4). That shows a marble leaving a piece on towers along a rail. It does not pin the height.
2. **A rail end that names a tower meets the piece on top of it.** It sits at local (0, 0), with its port height measured from that piece.
   - *Corpus: yes.* The validator has read it this way since s55-t43: 1,071 of 1,075 tower rails fit the limit this way, against 562 read at the tower's top.
   - *Live: no*, apart from PROBOOK12.
3. **The piece on top follows its own rule; the tower carries no marble.** *Unmeasured live* for any piece but STARTER (PROBOOK12).
4. **Pieces side by side on towers at the same height pass the marble.** *Measured once*, at 4 up on stackers (s55-t15). Towers would reuse it.
5. **A run with nothing on top is an empty cell to the marble.** *Not measured.* It is a modelling choice: a marble that hits a tower stops. That is the dead end the checker already gives an empty cell.

`collapse_towers` in the census script is rules 1, 2 and 5, written as a change to the course. A piece on towers becomes the same piece on stackers, and a rail end at a tower moves to that cell. The real `check_course` then walks it. In `track_graph.py` this would be about 40 lines (an estimate): skip tower nodes, and resolve a tower's rail ends the way `validator._rail_end_heights` already does.

The census is held to the checker. On all 674 courses, it finds no reason exactly when `check_course`, with towers modelled, gets into the walk (0 disagree; `tests/test_tower_census.py` pins it).

## What towers would unlock

49 courses have no STARTER and no goal: towers and walls only, such as "PX TOWERS Level 1". They are not tracks. That leaves 625 tracks, 260 of them with towers.

- Towers are the only reason for **0** tracks.
- Towers plus one other reason: **2** tracks (6ZFQ83RUN3, K22J65OK7J). The other reason is the same for both: "a rail and a piece on one side".
- Towers plus two to five others: 17 tracks. Towers plus six or more: 241.
- What else holds the tower tracks back: a rail and a piece on one side (214), two tiles in one cell (141), a rule for CASCADE (133), rails at THREEWAY (128), rail ends on a balcony or light base (125), rail ends above a ground port (122).

**Rules in order.** Start from s58-t42's two rules, which were measured tonight and wait on its branch. Add towers next, then each time the rule that lets the most tracks into the walk. 9 of 625 tracks reach the walk before any rule is added.

| rule added | tracks needing it | new | total |
|---|---|---|---|
| rails at THREEWAY (s58-t42) | 292 | 8 | 17 |
| a SPIRAL 6 above its CATCH (s58-t42) | 82 | 0 | 17 |
| **towers** | 260 | **0** | 17 |
| a rule for TWO_WAY | 166 | 6 | 23 |
| a rail and a piece on one side | 406 | 5 | 28 |
| a SPIRAL with no CATCH below | 55 | 5 | 33 |
| a rule for SPLASH | 58 | 5 | 38 |
| a rule for VOLCANO | 122 | 4 | 42 |
| a rule for BRIDGE | 85 | 4 | 46 |
| two tiles in one cell | 278 | 3 | 49 |
| a rule for CASCADE | 246 | 6 | 55 |
| rails at CATCH | 168 | 8 | 63 |

Twelve rules get 63 of 625 tracks into the walk. If the order is picked by tracks alone, towers come tenth and let in 4.

**Tracks built only from kinds in Colby's set: 49**, 12 of them with towers. Towers again let in 0 when added third. Twelve rules get 38 of these 49 in.

**Even inside the walk, towers meet the next unmeasured step.** Take every what-if at once: towers modelled, small levels read as large, unruled pieces stopping the marble, THREEWAY rails, and the rail taking the marble where a rail and a piece share a side. Then 4 of 260 tower tracks reach the walk. All 4 stop at "pieces side by side at different heights", a step no run has measured. None reads INVALID. So the corpus does not contradict the tower model, and it does not test it much either.

## The biggest reasons are modelling, not pieces

The three most common reasons are about how pieces sit together, not about any one piece:

- a rail and a piece on one side: 406 tracks;
- two tiles in one cell: 278 (a level above occupied baseplate cells);
- towers: 260.

The first matters most after towers. The checker refuses any rail that leaves a side where a piece stands in the next cell, whatever their heights. In the corpus, 3,371 of 5,048 such rail ends are higher than that piece, so the rail passes over it. 1,378 are lower and 299 are level. Towers make this common, since a rail from a tower top passes high over the ground.

## The cheapest board

From Colby's kinds: STARTER, CURVE, GOAL_BASIN, stackers, one tower and STRAIGHT rails. Two rings on one board, one with a closed tower and one with an opened one. Each ring:

1. A STARTER on 22 small stackers (11 large).
2. A long rail (4 cells) down to a CURVE on one tower: 22 to 14, a drop of 8, exactly the long rail's limit.
3. A long rail from the CURVE's other track down to a CURVE on 6 small stackers: 14 to 6, again 8, at the limit.
4. A medium rail (3 cells) down to a GOAL_BASIN on the baseplate: 6 to 0, within its limit of 7.

What each outcome means:

- Tower 14: both long rails are drawn and the marble finishes in the basin. This measures rules 1, 2 and 3 for a CURVE on a tower, closed and opened.
- Tower 13: step 2's rail drops 9 and is not drawn, so the STARTER has no valid connection and no marble loads (s55-t19).
- Tower 15: step 3's rail drops 9 and is not drawn. The marble stops at the curve on the tower, and its trail ends there.

Cost: one upload and one boot, about 3 plays, read by trail. The trail reader already reads raised pads (D121) and GOAL_BASIN goals. Each ring is checked on its own, as ring boards are.

On the table this needs 14 large stackers per ring and 4 long rails for both rings. Colby's set has 20 and 3. The app does not count pieces, so the emulator board is fine. For a board he can build, drop step 1's stack and use one ring: a CURVE on the tower (14) to a CURVE on 6, at the limit. That pins the height from above only, and the corpus already pins it from below.

A third ring could measure "a rail over a lower piece": a STARTER on 8 small stackers, a long rail down 8 to a GOAL_BASIN, and a CURVE on the baseplate in the cell the rail passes over first. Keep it a separate ring, so a surprise there cannot be read as a tower result.

## Options

| option | cost | tracks it lets in | what else it buys |
|---|---|---|---|
| A. Tower board, then towers in the checker | 1 board, ~3 plays; about 40 lines and tests in `track_graph.py` (estimate), on a branch | 0 on its own; needed by 260 | the generator can use Colby's 12 towers: 14 small stackers each, where all his stackers together give 49 |
| B. A plus "a rail over a lower piece" (third ring) | the same board; about 10 more lines (estimate) | 5 when added fifth in the table; needed by 406 | tower courses stop failing on rails that pass high over the ground |
| C. Piece rules beyond Colby's set, by corpus count (TWO_WAY, SPLASH, VOLCANO, BRIDGE, CASCADE) | one board each, as for THREEWAY (s58-t17) | 4 to 6 each | the corpus as a check on more rules (#35) |
| D. Stop treating corpus coverage as a target | nothing | 0 | the corpus stays a check on rules (s58-t10's rail-end test), not a goal |

**Pick: B, framed as generator work.** The board is cheap. It measures what the corpus cannot: the rail limit at a tower, live, and a rail over a lower piece. It also opens Colby's own towers to the search. Do not expect corpus coverage from it. The corpus is a long tail: no single rule, added to today's checker, lets in more than 8 tracks, and twelve rules let in 54. If reading the corpus is the goal, option C's order is the table above. Towers come into play only once the pieces on top of them have rules.

## Limits of these numbers

- "Reaches the walk" is the most a whole-course rule can do. Of the 9 tracks that reach it today, the walk still stops some on unmeasured steps (s58-t10).
- The counts assume s58-t16's two fixes (baseplates at -0.2, pillar tops). They are written into the census as changes to the course, since s58-t16 is not merged.
- "Rules in order" picks greedily, so a different order could let in a few more tracks at some step. It never changes the fact that towers alone let in none.
- Opened towers have a cutout a rail can pass through. The checker does not model rails passing through cells, so nothing here depends on it. The generator would need it before it routes a rail through a tower.
- Courses on balconies are not reached at all: 107 tower tracks are still refused for balconies under every what-if. Balcony heights are #4's open half.
