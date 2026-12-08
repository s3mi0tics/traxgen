# s58-t48 — two marbles through one switch: a prototype (branch only)

**Status:** DONE (branch `s58-t48`, unmerged, waiting for Colby)

**In one paragraph:** The prototype is `traxgen/switch_state.py`. It walks every marble at once and remembers each switch's lever. It tries every order the marbles can reach the switches in. It reads eight switch boards the app played the way the app played them, and `OGIVHBFRK7` (D106). It gets one board wrong, `8D9CU5AEY3`, where the app lost marbles on six flat X-intersections; the model has no way to lose a marble on a straight line. At deliver's depth, `check_course` refuses 2,584 switch routes. The prototype decides all of them: 1,346 VALID and 1,238 INVALID. None of them needed the order search. In every one, the pad's second marble never touches the switch. So D104's guard is what blocks them, not marble order. Narrowing that guard would recover the same 1,346 courses without the state search.

## Open (written before the work)
- **Goal:** With #31 answered (a marble entering by side 2 flips the lever, s58-t43) and D106 (a launch pad releases its marbles together), prototype #27's state search: a checker that tracks each switch's lever as marbles pass and calls a course VALID only if every order of arrival ends in goals. Kept in its own module and unmerged: the track rules are Colby's gate (D134).
- **Scope:** `traxgen/switch_state.py`, `tests/test_switch_state.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* a walk over (doorway, every lever's position), marbles taken in every arrival order, using `track_graph`'s piece rules and D103/D104's switch rule extended by #31.
  2. *True after:* the prototype reproduces s48-t4's measured two-marble switch boards and s58-t13's boards, and reports how many of the search's UNMEASURED switch routes it can decide.
  3. *Miss cases:* arrival order fixed to one guess; a lever state shared between switches; a measured board it gets wrong left out of the report.
  4. *Reads:* D103, D104, D106, #27 and #31 in the record, s48-t4 and s58-t13/t43 reports and their boards, `traxgen/track_graph.py`.
  5. *Check:* the tests pin the measured boards' verdicts, and the report gives the count of search routes it moves out of UNMEASURED.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **The model.** The state is every marble's place and every lever's position. A marble's place is the switch it waits to enter, or its end. Between switches a marble's way is fixed. So each stretch (a *leg*) is walked once, by `track_graph`'s own walk, with a switch standing in for a goal. At a switch the lever decides. A lever's position is named by the switch kind whose table it follows (D103). A SWITCH_LEFT starts at SWITCH_LEFT. Every marble the lever lets through flips it, whatever side it came in by (s48-t4 for the branches, s58-t43 for side 2). A marble the lever holds is lost.
  - **Orders.** At each step, any waiting marble may go next. So every order of arrival at every switch is tried, not one order of marbles. VALID needs every order to end with every marble in a goal. INVALID needs every order to lose a marble. Mixed reads UNMEASURED, "orders disagree: k of n ways...".
  - **Launch pads.** Every pad releases its marbles (D106). The measured boards all carry several pads, and `check_course` takes one, so this was needed to read them.
  - **The measured boards.** Each is rebuilt in the tests from its tile list and pinned to the sha256 of the bytes the app played (s49's two excepted: their title is not on disk).
    - `8WL7RXS9H4` (s48-t4): in the near-first order both marbles leave by side 2, the second meeting the flipped lever. That is what the frames showed, in order. In the far-first order the far marble is held.
    - `ZJR47DUFFX` (s48-t4): both lone-pad controls are held in every order. The pairs' reading (two marbles out by side 2, order unseen) is the near-first order.
    - `YLEIFEK4QW` and `MDMUDDFDQT` (s58-t13, read in s58-t43): the near marble leaves by LEFT 4 or RIGHT 0, the far one by the other branch. Each control leaves by the first branch in every order.
    - `Q7AE2SM7MC` and `54TI3KWGTH` (s48-t3 ring boards): each ring's marble leaves or is held as the app played it. There is exactly one way to end, because each switch has its own lever.
    - `DLYQPCH46H` reads VALID and `8B3RSYR8XW` INVALID, as the app played them (s49).
    - `OGIVHBFRK7` (s50-t2): VALID, six marbles in six goals. `check_course` says UNMEASURED (3 starters).
    - **Wrong:** `8D9CU5AEY3` (s48-t4, six X-intersections). The app lost both far marbles before the switch. The model has them reach it in every order. Nothing in the model loses a marble on a straight run. `check_course` has the same gap for one marble.
  - **The count.** `uv run python -m traxgen.switch_state` runs the route search's candidates at deliver's defaults (vertical starter, standard square, 3 middle pieces, no rails), in 55 s. 212,776 candidates hold a switch. `check_course` calls 210,192 VALID and 2,584 UNMEASURED, all 2,584 by the two-marble guard. The prototype decides every one: 1,346 VALID (1,345 also pass `validate`, so the search would keep them) and 1,238 INVALID. None reads "orders disagree".
  - **Why none needs an order.** In all 2,584, the pad has two joined ports and the second marble never touches the switch: two marbles, one switch pass in total. In the 1,238, that marble dead-ends. These routes hit D104's coarse guard ("it blocks a second marble even if its route never touches the switch"), not marble order. At this depth the search never builds a course where two marbles meet at one switch. Only the measured multi-pad boards exercise the order search.
  - **A gap in `check_course`.** Its loop check runs before its switch guard. A route that comes back into a switch by the side it first entered reads INVALID "loop", though the lever has flipped. The test `test_a_route_back_in_by_the_same_side_follows_the_flipped_lever` builds one: the search says VALID (out by 4, round, in by 2, out by 0, into the goal). No generated route does this, since routes never revisit a cell.
- **What changed:** `traxgen/switch_state.py` and `tests/test_switch_state.py` (both new). Nothing else.
- **Evidence:**
  - Tests: `uv run pytest tests/test_switch_state.py -n 0 -q`: 31 passed in 2.91 s.
  - Mutants, each run against that file: 9 of 9 killed. They were: order fixed to the first waiting marble (6 failed), order fixed to the last (6), one lever shared by every switch (8), side 2 does not flip (5), no flip at all (9), a held marble leaves the lever as it was (2), an unmeasured step outranks a lost marble (1), disagreeing orders read INVALID (1), only the first launch pad (11).
  - Parity: the test turns or swaps one tile of a spread of route-search candidates, 16,968 courses. The search gives `check_course`'s answer on all of them: 2,036 VALID, 6,771 INVALID, 269 UNMEASURED mid-walk, and 7,892 refused before the walk for the same reason. None of the sample hit the switch guard.
  - Census output (no rails): `1238 guarded -> INVALID`, `1346 guarded -> VALID`, `1345 of the VALID, validate passes too`, `2584 switch routes, check_course UNMEASURED`, `210192 switch routes, check_course VALID`.
  - With `--rails` the census had not finished after 415 s, so I stopped it. The number above is deliver's default, without rails.
  - ruff: clean on both files.
  - `task_check`: `s58-t48: in scope -- 3 files changed since open commit 7691df6, all declared`
- **Decisions made inside the task:**
  - Every interleaving of switch arrivals counts as an order, not one ordering of marbles. That covers marble A first at one switch and B first at another.
  - A held marble makes its switch's lever unknown. The next marble there ends UNMEASURED. Its order already failed, so no verdict depends on it.
  - In one order, a lost marble outranks an unmeasured step: that order fails whatever the other marble does.
  - A loop is the whole state repeating in one order: every marble's place and every lever.
  - `check_switches` keeps `check_course`'s answer wherever it decides. Only its UNMEASURED goes to the search.
  - `_prepare` copies `check_course`'s setup, check for check, taking any number of pads. Splitting `check_course` would remove the copy, but `track_graph.py` was out of scope. The parity test holds the copy to the original.
  - The measured boards are tile lists in the test, pinned by sha256, not imported from the probe scripts (plan item 16).
- **For the record:**
  - `plan.md` #27: a state-search prototype is on branch `s58-t48` (`traxgen/switch_state.py`), unmerged. It reads the eight measured switch boards right and `8D9CU5AEY3` wrong (marbles lost on six flat X-intersections, physics it does not model). At deliver's depth it decides all 2,584 routes `check_course` refuses at a switch: 1,346 VALID, 1,238 INVALID, none by order.
  - D104, a candidate amendment for Colby: narrow the guard from "a course with a switch and two marbles" to "a switch a second marble can reach". That alone recovers the 1,346 courses (1,345 strictly valid) with no order search. The order search is only needed once a generated course sends two marbles through one switch.
  - `track_graph`, a broken window: `_Walk._enter` checks for a loop before its switch-revisit guard. A route back into a switch by its first side reads INVALID, not UNMEASURED. No generated route reaches it.
  - The prototype imports private names: `_Walk`, `_unmodelled`, `_rails`, `_side_by_side_at_two_heights`, `_height_of` from `track_graph`, and `_candidates`, `_plates` from `route_search` (the test also uses `_starts`). Merging means a public setup and leg walk in `track_graph`.
- **Friction:** none beyond the copied setup. The worktree's no-compound-command rule meant scratch scripts put the worktree on `sys.path` themselves.
- **Next:** Colby's call: merge the state search, or first narrow D104's guard (the cheaper change, the same 1,346 courses). After either, a live board where order decides a finish (`ZJR47DUFFX`'s left pair with a goal past side 2) would test "orders disagree" in the app.
