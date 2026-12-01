# s55-t14 — the search places a raised launch pad and a rail (`--rails`)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** with `rails=True` (`generate --search --rails`, `deliver --rails`), a route may start with the launch pad on stackers and a STRAIGHT rail from its port to the first piece at ground. The rail's length and drop are pairs the rail boards measured: length 2 with drops 0, 2 and 5; length 3 with 0, 4 and 7; length 4 with 0, 5 and 8. The cells under the rail stay empty. Rails are opt-in, so every pinned output without the flag is unchanged.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`, `traxgen/__main__.py`, `tests/test_main.py`, `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** one hour of building; one deliver boot with 6 rail candidates.
- **Done check:**
  1. *Step:* `Route.rail`; the walk's rail start; `course_of` raises the pad and writes the rail; `order_key` puts rail routes after flat ones of the same length; the flag.
  2. *True after:* every rail route the search keeps is VALID by the checker (t12's rule) and strictly valid against the set (stacker budget included). The full suite is green. A deliver run with `--rails` hands out codes finished by trail.
  3. *Miss cases:*
     - A rail over a used cell.
     - A drop outside the measured pairs.
     - The default `--search` course changes.
     - The full suite is not run.
  4. *Reads:* tests, and the deliver manifest.
  5. *Check:* the tests and the full suite, then the live manifest.
- **Outcomes declared before any live run:** `deliver --rails --with-rail --count 3 --candidates 6`: at least 5 of 6 finish by trail, as the rail boards predict.
