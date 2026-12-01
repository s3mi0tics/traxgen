# s55-t6 — `generate --search --pieces`: the pieces I want to build with

**Status:** OPEN

**In one paragraph:** _written at close_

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
