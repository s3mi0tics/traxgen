# s55-t6 — `generate --search --pieces`: the pieces I want to build with

**Status:** DONE

**In one paragraph:** `generate --search --pieces KIND=N,...` is the user story's build palette. The named pieces replace the set's tiles, the set's plates and structure stay, and every course is searched and strictly validated against the palette. A palette may hold more than Colby owns (40 curves is a request, not an ownership claim). A piece the search can't place yet is named on stderr, e.g. `not placed by the search yet: SPIRAL`. A malformed palette exits 2, and one with no launch pad or goal exits 3. Both write nothing.

## Open (written before the work)

- **Goal:** the user story's first clause (vision.md). A request names the pieces to build with, e.g. `--pieces STARTER=1,GOAL_RAIL=1,CURVE=4`, and every course the search hands out uses only those pieces, held to those counts.
- **Scope:** `traxgen/__main__.py`, `tests/test_main.py`.
- **Budget:** 45 minutes, with no renders.
- **Done check:**
  1. *Step:* parse `--pieces` into an `Inventory` that keeps `--set`'s plates and structure but replaces its tiles. Pass it to the search and to strict validation.
  2. *True after:* with `--pieces STARTER=1,GOAL_RAIL=1,CURVE=2`, every written course holds no CROSS and at most 2 CURVEs. With `CURVE=0` (or CURVE left out), only no-middle routes come out. A malformed or unknown kind exits 2 and writes nothing. A palette with no STARTER or no GOAL_RAIL exits 3, because nothing can be found.
  3. *Miss cases:* the palette narrows the search but validation still runs against the set, so a palette over the set's counts is refused; pieces the search does not place are silently ignored; the bytes without `--pieces` change.
  4. *Reads:* the written course files, parsed.
  5. *Check:* tests parse every written course and count kinds against the palette. The default `--search` output still hashes as before (an existing test).
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I added `parse_pieces`, `palette` and `SEARCHED` in `__main__.py`, a usage check, and the stderr note.
- **What changed:** `traxgen/__main__.py`, `tests/test_main.py`.
- **Evidence:**
  - `task_check`: in scope. `tests/test_main.py`: 41 passed, 11 of them new for the palette.
  - By hand:
    - `STARTER=1,GOAL_RAIL=1,CURVE=2 --count 3`: 3 VALID courses.
    - `STARTER=1,GOAL_RAIL=1`: no-middle routes.
    - `CURVE=3`: "found 0 VALID route(s), wanted 3".
    - `FOO=1`: "--pieces: no piece called FOO", exit 2.
- **Decisions made inside the task:**
  - `--set` stays required, as the source of plates and structure.
  - A count of 0 is dropped from the palette rather than kept as a zero entry.
- **For the record:**
  - `vision.md`: the user story's palette clause is built.
  - `plan.md`: the palette exists for searched courses only. Pieces the checker knows but the search does not place (switches, GOAL_BASIN as a goal) are the next ones to add to the search.
- **Friction:** none.
- **Next:** the end-to-end deliver command: palette in, courses generated, uploaded, played in one boot, judged by trail, and only finished share codes handed out.
