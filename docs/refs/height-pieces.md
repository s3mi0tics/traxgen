# Height pieces — what the app has shown so far

The pieces in the PRO Vertical Starter-Set (26832) that move a marble up or
down: DROP, SPIRAL, THREE_ENTRANCE_FUNNEL, CATCH and CANNON, plus the
transparent level some of them stand on. Also THREEWAY, the last flat piece
measured. Measured live in session s55 (2026-11-30 to 12-01) on the Android
emulator.

Each claim names the task report under `allostatik/knowledge/task_reports/`
that holds its evidence. Heights are in small stackers. Piece sides are in the
piece's own frame. Most readings are **one run per case**, and many are read by
the finish burst, not the trail (see *What the trail reader can see*). Treat
them as first measurements.

The piece names are the format's, from lfrancke/murmelbahn's reverse-engineered
schema (Apache-2.0). This project is not affiliated with Ravensburger.

## The transparent level, as built

The courses in s55-t26 and t28 used one structure, built by
`scripts/height_pieces.py` (its docstring gives the corpus counts behind it):

- one transparent level, `LayerKind.LARGE_LAYER` (radius 2), at
  `layer_height` 2.16, which is 6 small stackers (2.16 / 0.36);
- held up by three vertical pillars at the level-local corners
  (-2,2), (0,-2) and (2,0), each standing on an empty base cell.

The app loaded and played every course built this way (s55-t26, t28). The
route search builds the same structure (s55-t32).

Two things went wrong when the structure was built badly (s55-t37):

- a drop piece on the level cell above a pillar;
- a rail whose level end named the baseplate's layer instead of the level's.

Both gave an empty board in the app. The checker now reads a tile on a
pillar's top cell as UNMEASURED, and resolves a rail end on the layer it names
(s55-t38).

## DROP, SPIRAL, THREE_ENTRANCE_FUNNEL

The checker's rule for these and the CATCH is D125 in `allostatik/decisions.md`.

Each stood on the level and dropped the marble into a CATCH 6 below, in the
same cell. Entrances that finished (s55-t26, t28):

| Piece | Entered by | Fed from | Burst (sparkles) |
|---|---|---|---|
| DROP | 2 | launch pad beside it on the level | 11 |
| DROP | 2 | rail falling 1, 2 | 37, 35 |
| SPIRAL | 2 | launch pad beside it on the level | 9 |
| SPIRAL | 5 | rail falling 1, 2 | 28, 31 |
| THREE_ENTRANCE_FUNNEL | 2 | launch pad beside it on the level | 29 |
| THREE_ENTRANCE_FUNNEL | 4 | launch pad beside it on the level | 32 |
| THREE_ENTRANCE_FUNNEL | 0 | rail falling 1, 2 | 24, 29 |

Fed by a **flat** rail from a pad at the level's nominal height, all three
bounced the marble back: 0 sparkles each (s55-t26). The frames show the
marble rolling back (s55-t28). So a rail onto a level piece must fall at
least 1. A piece on the level stands a little above `layer_height` / 0.36;
the exact offset is not measured (s55-t28).

Generated level courses also finished: 4 of 4 with a pad on the level
(s55-t32), and 4 of 4 with a rail falling onto the level (s55-t37), both by
burst.

The funnel is not in Colby's set; it was measured anyway (s55-t32).

## CATCH

- **In from above:** every drop test above fed a CATCH 6 below, and the
  marble went on to the goal (s55-t26, t28).
- **In by side 5** from a curve 6 higher beside it: finished, trail and burst
  agreeing, 33 sparkles (s55-t26).
- **In by side 3** from a curve 6 higher beside it: finished by burst, 29
  sparkles. The trail reader misread it as not finished (s55-t26).
- **Out by side 2.** It is the only exit any test built (s55-t26). Whether
  other sides let a marble out is not measured.

## THREEWAY

Locked as D124.

A flat piece, measured on a goal-less ring board (`MAUP8GIGME`), each side
once (s55-t21):

- in by side 1, 2 or 3: out by 5;
- in by side 5: out by 2;
- sides 0 and 4 take no marble.

So it merges three ways in into one way out, and 2 to 5 is a straight track
both ways. The corpus' rail sides (1, 2, 3, 5) agree. Six generated THREEWAY
routes finished, 6 of 6 by trail (s55-t22).

## CANNON

Locked as D114, amended by D126.

- In by side 2, out by 5 (D114, from s52).
- A rail out of side 5 lifted a lone marble up 6 over 3 cells, trail and burst
  agreeing, 36 sparkles (s55-t26). A flat rail over 2 cells also finished, 30
  sparkles (s55-t26).
- Generated climbing courses: 4 of 4 finished by trail, two of them landing on
  a raised switch or curve after the climb (s55-t33).

This is the only piece seen to send a marble uphill. A launch pad's rail
rising 2 did not carry (s55-t11; see `rail-specs.md`). The checker allows the
climb out of a cannon only, and only the one measured (s55-t30).

## What the trail reader can and cannot see

- **Cannot:** DROP, SPIRAL, THREE_ENTRANCE_FUNNEL and CATCH. The marble's
  path runs under the level, or the catch curls the trail. On s55-t26's
  rail-fed level courses the trail said "finished" while the burst said 0
  sparkles and the frames showed a bounce (s55-t26). The reader now refuses
  any course holding one of these pieces (s55-t27).
- **Can:** a transparent level on its own. PROBOOK12's labelled runs have a
  level and read correctly (s55-t4, t27).
- **Can:** the CANNON. Its trails agreed with the burst (s55-t27).
- **Can:** raised launch pads and goals, read at a screen point raised by
  their stack height (s55-t4).
- Across 70 s55 runs, trail and burst never disagreed where both gave a
  verdict: 44 finished both ways, 1 not finished both ways (s55-t31). On the
  15 refused courses, the burst said 12 finished and 3 not finished, the 3
  being the bounces above.

A trail rule for level courses is being tried in s55-t40 (open at the time of
writing). Whether the burst may decide where the trail cannot is open
question #42, Colby's call.

## Still unmeasured

- The exact height of a piece on a level above `layer_height` / 0.36
  (s55-t28).
- A drop into a CATCH at any gap other than 6 (s55-t29 reads other gaps as
  UNMEASURED).
- A CATCH entered from beside it by any side but 5 and 3, or let out by any
  side but 2 (s55-t26, t29).
- Any piece on a level cell above a pillar (s55-t38).
- Any cannon climb other than 6 over 3 cells, and any rail into a cannon
  (s55-t30).
- Levels at other heights, other layer kinds, and other pillar layouts.
- Repeat runs: almost every case above was played once.
