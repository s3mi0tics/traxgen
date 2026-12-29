# s59-t81 — deliver does not pick a build that an earlier run already handed out

**Status:** DONE as built (on branch `s59-t81`, not merged); the independent review was cut off and never gave a verdict. Parked 2026-12-28 16:57 for the Allostatik upgrade.

**In one paragraph:** deliver no longer picks a build that an earlier run handed out. Before it picks, `main` reads every earlier run under the same root. For each code in a run's top-level `delivered` list it parses the `.course` file that run kept, and sets aside the title and the other fields that name an upload. What is left is the build. The spread sampling then passes over any route whose course is one of those builds and takes the next in line from the same launch pad, so the number of candidates stays the same while the search has more to give. A `--cover` run's fill goes through the same check. stderr says how many picks were left out. Over the real records, the flags of the run that picked `OA59BR6E6Y` picked that build first before the fix and do not pick it after. Reading the 64 earlier runs takes about 0.1 s. `judge`, `hand_out`, the labels, the grader and the controls are untouched. On a root with no earlier runs the dry run prints the same bytes as main.

## Open (written before the work)

- **Goal:** One build can be handed out twice under two share codes: deliver titles a course by its index in the run, so the same route in a later run is new bytes and a new code, and nothing stops a later run picking a route an earlier run handed out. By the records' hand-out lists it has happened once (3EFPHV79PV and OA59BR6E6Y, the same five tiles and no rail, in two runs; found by s59-t75), and by the rows' own flags 14 builds have qualified under two or more codes. s59-t2 stopped repeats inside one night; this is the same defect across runs. Make deliver skip, when it picks candidates, any build that an earlier run's hand-out list already holds, so an upload and a play are not spent on a course the user already has.
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`
- **Budget:** 120 minutes; saved records only; no emulator, no uploads, no network; at most two niced processes at a time
- **Done check:**
  1. *Step:* in scripts/deliver.py the picking of candidates (both the default spread and the --cover picks) leaves out any route whose build was handed out by an earlier run found under the same root night_coverage reads; a build is the course as built apart from its title and other per-upload fields, so two courses that differ in a cell, a turn, a rail or where a level stands are different builds; what was handed out is the earlier deliver.json's top-level delivered list and never a row's own flag; the run says on stderr how many picks it left out for this reason; judge, hand_out, the labels, the grader check and the controls are not changed
  2. *True after:* with a made-up earlier run that handed out a build, a new run with the same flags and seed does not pick that build and picks another in its place, so the count of candidates is unchanged where the search has more to give; a build an earlier run only played (its row flagged but not in the hand-out list), rejected, or never played is still picked; the control and the two planted misses are still played every boot whatever earlier runs hold; a dry run over the real records with the flags and seed of the run that picked OA59BR6E6Y no longer picks that build; deliver --dry-run output for a root with no earlier runs is byte for byte what main prints
  3. *Miss cases:* a change to which rows are handed out or how they are labelled; the planted misses or the control skipped as repeats; a build left out because an earlier row was merely flagged; equality decided by share code or by title; a run with nothing left to pick failing where it should hand out fewer and say so; reading every earlier .course file on every run so slowly that a round's start is delayed (measure it over the real records and state the time)
  4. *Reads:* scripts/deliver.py's candidates, cover picks, route_filter and main; how s59-t2 keeps a night's rounds from replaying picks (commit 40825a8) and how --seed reaches the sampler in traxgen/route_search.py (read, not changed); scripts/night_coverage.py's way of finding every earlier run and its route_of; the two real runs that hold 3EFPHV79PV and OA59BR6E6Y under screenshots/deliver/ (read-only)
  5. *Check:* the new tests pass with -n 0; uv run python -m scripts.affected_tests --run passes; the dry-run comparison over the real records shown in the report; the time the earlier-runs read adds; ruff check . passes; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run

## Close

Every figure below is measured in this task unless it says inferred or guess.

- **What happened:**
  - **Reproduced.** At the open commit, `deliver --count 3 --dry-run` over the real records printed as its first pick the bytes of `OA59BR6E6Y`: hash `52dbf7f014e6`, the three-curve build. `--count 3` with no seed is what `20261130-215706` ran: 6 rows, 3 middle pieces each, and `--seed` did not exist until s59-t2.
  - **What the records hold.** 67 run folders, 64 with a deliver.json. By the top-level lists: 230 hand-outs, 221 codes, 220 builds. So 10 hand-outs repeated a build that had already gone out. Nine went out under the code they already had: 7 codes were handed out more than once, each time with the same sha256. One went out under a new code. The build of `OA59BR6E6Y` went out 5 times: as `OA59BR6E6Y` in `20261130-215706`, `20261201-061625`, `20261208-005637` and `20261208-012619`, and as `3EFPHV79PV` in `20261207-231939`.
  - **Why a row cannot decide.** A row holds tiles, rails and heights. The search walks routes that share all three and stand on different levels. A walk of the full set with no middle piece (9,750 routes, before any check) found 1,548 groups of such routes. Two routes of one group, both VALID and on levels one cell apart, are in the tests as `LEVEL_A` and `LEVEL_B`.
  - **The fix.** `main` builds an `EarlierHandOuts` from `handed_out_builds(out_root)`. That function reads each `*/deliver.json` under the root, takes the codes in its top-level `delivered` list, and parses the `.course` file each of those rows names. `build_of` keeps every field of the parsed course except `header` and `meta_data`. `main` passes `EarlierHandOuts.new_build` to the picker as `fresh`. `candidates` asks it of a route after the trail reader has taken the route, inside `sample_routes`' own `check`. A route it refuses is passed over, and the sampler takes the next in line at the same start. `cover_candidates` hands the same `fresh` to its spread fill.
  - **What the run says.** When any pick was left out, stderr prints `left out N pick(s) an earlier run already handed out; M of K candidates picked`. When nothing is left, it prints `no route left to play: an earlier run handed out every pick` and exits 3, the code a run with no VALID route already uses.
  - **Tests first.** The tests are commit `9e1ff71`, the fix is `2f09f74`.
- **What changed:**
  - `scripts/deliver.py`. New: `Build`, `PER_UPLOAD`, `build_of`, `handed_out_builds`, `EarlierHandOuts`. Code changed in three functions: `candidates` (a `fresh` argument, and its `check` asks the trail reader and then `fresh`), `cover_candidates` (a `fresh` argument, passed to the fill's `candidates` call) and `main` (reads the earlier builds, passes `fresh`, the two stderr lines). Docstrings changed in the module, `candidates` and `cover_candidates`. Two imports added: `fields` and `parse_course`.
  - Not changed: `judge`, `hand_out`, `play_and_judge`, `grade_control`, `grade_planted_miss`, `planted_miss`, `planted_level_miss`, `route_filter`, `as_candidates`, `print_dry_run`, `build_parser` and every label. No file outside the scope.
  - `tests/test_deliver.py`: 13 new tests, five helpers and one fixture. The file went from 64 tests to 77.
- **Evidence:**
  - `task_check`: `s59-t81: in scope -- 3 files changed since open commit 86aba8d, all declared`
  - `tests/test_deliver.py` with `-n 0`: `77 passed in 352.10s`.
  - `scripts.affected_tests --run` with `PYTEST_ADDOPTS="-n 2"`: 14 test files, `750 passed in 558.80s`, exit 0.
  - `ruff check .`: `All checks passed!`
  - **Which code changed.** A scratch script parsed `scripts/deliver.py` at the open commit and at the branch's head, removed every docstring from both syntax trees, and compared each function and class by name. Added: `build_of`, `handed_out_builds`, `EarlierHandOuts`. Code changed: `candidates`, `cover_candidates`, `main`, and the module level (two imports, `Build`, `PER_UPLOAD`). The other 20 are the same, `judge`, `hand_out`, `play_and_judge`, `grade_control`, `grade_planted_miss`, `planted_miss` and `planted_level_miss` among them.
  - **Before the fix** (commit `9e1ff71`, the 13 new tests and 8 older ones the same `-k` matched): `9 failed, 12 passed`. Five failed on the defect itself. The first read `assert not ({...} & {'STARTER@(-6,4)r0 CURVE@(-6,5)r0 CURVE@(-5,4)r1 GOAL_RAIL@(-5,3)r4', 'STARTER@(1,0)r0 CURVE@(0,0)r1 CURVE@(1,-1)r1 GOAL_RAIL@(1,-2)r4'})`: both handed-out builds picked again. The less-to-give test played 4 courses where 2 were left. The nothing-left test reached the upload. Four failed on `module 'scripts.deliver' has no attribute 'EarlierHandOuts'`, which is the fix's new name and not the defect. They are the four cases of one test, and the mutants below show them failing for the right reason. The four new tests that passed are meant to pass both ways: they guard against leaving out too much. **After the fix** the same selection: `21 passed`.
  - **The dry run over the real records**, `deliver --count 3 --dry-run`. Before:

    ```
    c1 52dbf7f014e6 STARTER@(-6,4)r0 CURVE@(-6,5)r0 CURVE@(-5,4)r1 CURVE@(-5,3)r2 GOAL_RAIL@(-4,3)r0
    c2 31e9f4e1ef55 STARTER@(-3,3)r0 CROSS@(-4,3)r0 SWITCH_LEFT@(-5,3)r3 SWITCH_LEFT@(-6,4)r2 GOAL_RAIL@(-6,5)r1
    c3 4f19e0f46a8b STARTER@(-1,1)r0 SWITCH_RIGHT@(-2,1)r1 SWITCH_RIGHT@(-2,0)r2 THREEWAY@(-1,-1)r0 GOAL_RAIL@(0,-1)r0
    c4 6f57acf57eb3 STARTER@(1,0)r0 CURVE@(0,0)r1 CURVE@(1,-1)r1 CANNON@(1,-2)r4 GOAL_RAIL@(1,-3)r4
    c5 e2aeae94225a STARTER@(3,-5)r0 CROSS@(3,-4)r1 CROSS@(3,-3)r1 CROSS@(3,-2)r1 GOAL_RAIL@(3,-1)r1
    c6 1e426f03b132 STARTER@(4,1)r0 SWITCH_LEFT@(3,1)r3 SWITCH_LEFT@(2,2)r2 THREEWAY@(2,3)r0 GOAL_RAIL@(3,3)r0
    ```

    After, with `left out 2 pick(s) an earlier run already handed out; 6 of 6 candidates picked` on stderr:

    ```
    c1 0694e6847e7f STARTER@(-6,4)r0 CURVE@(-6,5)r0 CURVE@(-5,4)r1 CROSS@(-5,3)r1 GOAL_RAIL@(-5,2)r4
    c2 94d4489648f2 STARTER@(-3,3)r0 SWITCH_LEFT@(-4,3)r3 SWITCH_LEFT@(-5,4)r2 THREEWAY@(-5,5)r0 GOAL_RAIL@(-4,5)r0
    c3 c7de494403a6 STARTER@(-1,1)r0 SWITCH_RIGHT@(-2,1)r1 SWITCH_RIGHT@(-2,0)r2 CANNON@(-1,-1)r5 GOAL_RAIL@(0,-2)r5
    c4 96db68fd0b6c STARTER@(1,0)r0 CURVE@(0,0)r1 CURVE@(1,-1)r1 CURVE@(1,-2)r0 GOAL_RAIL@(0,-2)r3
    c5 e2aeae94225a STARTER@(3,-5)r0 CROSS@(3,-4)r1 CROSS@(3,-3)r1 CROSS@(3,-2)r1 GOAL_RAIL@(3,-1)r1
    c6 1e426f03b132 STARTER@(4,1)r0 SWITCH_LEFT@(3,1)r3 SWITCH_LEFT@(2,2)r2 THREEWAY@(2,3)r0 GOAL_RAIL@(3,3)r0
    ```

    A scratch check that does not use the fix compared each pick with the rows of all 230 hand-outs, by tiles and rails as text. Before, c1 matched 5 hand-outs: `OA59BR6E6Y` four times and `3EFPHV79PV`. After, 0 of 6 picks matched any. Both runs wrote nothing: no file under `screenshots/deliver` is newer than a marker made before them, and the folder count stayed 67. The after run was repeated at the final commit and printed the same bytes.
  - **The `--cover` run over the real records**, with the flags of the run that handed out `3EFPHV79PV` (`20261207-231939`, from its night.json): `--cover --count 12 --candidates 12`. Main's code and the branch's ran side by side, each printing the checkout it imported. Today no placement is missing, so all 12 picks are spread fill in both. With main's code 6 of the 12 picks held an earlier hand-out's tiles and rails: c1 the build of `OA59BR6E6Y` again, and c2 to c6 the builds of `JLD9WUDPN6`, `SN6DIVM8ZQ`, `PEM5A8ZWZU`, `7FKXQG8EQ3` and `S8Y8J8V68X`, which that same run handed out. With the branch's code 0 of 12 did, and stderr said `left out 4 pick(s) an earlier run already handed out; 12 of 12 candidates picked`. A scratch run of the same sampling printed the four: at the first launch pad the three-curve build and, next in line, the same curves into a goal basin (handed out as `4RCQ2U2H7D`); then the builds of `7FKXQG8EQ3` and `S8Y8J8V68X`. The builds of `JLD9WUDPN6`, `SN6DIVM8ZQ` and `PEM5A8ZWZU` were not left out. They were no longer first in line at their launch pads, because a different first pick shifts the sampler's spread over piece kinds. The two runs took 345.6 s and 345.5 s, one run each on the loaded Mac, so the read adds nothing that this can see. Neither wrote a file under the root.
  - **A root with no earlier runs.** A scratch driver called `deliver.main(["--dry-run", ...], out_root=<an empty temporary folder>)` for six flag sets: the default `--count 3`; with `--seed 7`; `--rails --max-rails 2` and `--levels` at `--max-pieces 2`, each with a seed; a `--pieces` palette; and `--cover` on a small palette. It ran once with main's code and once with the branch's, and each run printed which checkout it imported. The two outputs are the same 4,319 bytes (`cmp` exit 0). The branch wrote nothing to stderr in any of the six.
  - **The earlier-runs read.** `deliver.handed_out_builds` over the real records, 9 reads in one process: median 0.097 s, range 0.034 to 0.261 s. Each read returned 220 builds from 230 hand-outs, so the work happened. The Mac was under another project's load test, load average about 240 on 10 cores, which is where the spread comes from: the same files read in 0.034 s and in 0.261 s. The work is 294 small file reads, 751 KB of JSON and 87 KB of course files. The whole plain pick, read included, took 16.1 s in one timed dry run on the same loaded Mac, so the read is about 0.6% of the pick. A `--cover` pick took 345 s. A round's boot comes on top of either (about 150 s by `environment.md`, not measured here). No cache.
  - **Mutants**, each one change to `scripts/deliver.py`, run against the new tests and put back:

    | Mutant | New tests that fail |
    |---|---|
    | a row's own flag counts as a hand-out | 1: the played-and-not-handed-out test |
    | the title is part of the build | 8 |
    | only the base plates' tiles count, so where a level stands is ignored | 1: the `where-the-level-stands` case |
    | the spread sampling does not ask | 4 |
    | the `--cover` fill does not ask | 1: the cover test |
    | a left-out pick is not counted | 8 |
    | every played course counts as a hand-out | 3 |
    | nothing is ever a repeat | 8 |

    After the last mutant `git diff` on `scripts/deliver.py` showed only the edit I had made by hand.
  - **The same records, two readers.** A scratch copy of the reader's loop and `night_coverage.handed_out` find the same 230 hand-outs, compared by run and code. Those 230 hold 220 builds, and `handed_out_builds` itself returns 220. All 230 rows name a `.course` file that exists, hashes to the row's `sha256`, parses, and serializes back to its own bytes. For the 206 hand-outs with no level, today's `course_of` on the row's route rebuilds the same build as the file holds. The other 24 stand on a level.
- **Decisions made inside the task:**
  - A build is compared as parsed `.course` files on both sides. A candidate's course is serialized and parsed before it is compared, so number fields compare as the file stores them.
  - The header is set aside with the metadata. Its guid and save version name a file, and neither is a piece on the board.
  - The check sits in the sampler's own `check`, after the trail reader's. That is what makes the sampler take the next route at the same start, so the count of candidates holds.
  - `--cover`'s aimed picks get no check. Each holds a placement that no handed-out course under the root holds, so its build cannot have been handed out. A check there could never fire. Only the fill can repeat, and it did. `3EFPHV79PV` was a fill (inferred: its round log says 3 middle pieces, and the cover walk places 2 at most).
  - Earlier records are trusted, as `night_coverage` trusts them. A deliver.json that does not parse, or a listed row whose `.course` file is gone, stops the pick with a traceback. All 64 read today. A `--cover` run already stopped that way. A plain run now does too, and it did not read the records before.
  - No cache per run. The read costs about 0.1 s.
  - With no earlier hand-out, `new_build` answers yes before it builds anything. A root with no earlier runs does no new work.
  - A run with nothing left to play exits 3 with its own message. It does not say `no VALID route`, because VALID routes exist.
  - In the tests the earlier run is made by running `main` itself on a fake boot wherever a test is about which rows count. The reader is then tested against what the writer really writes.
- **For the record:**
  - deliver's picks now depend on the records under its root, as well as on the flags and the seed. s59-t2's "the same seed draws the same picks" holds for the same records. A resumed night reads the same earlier rounds, so it should draw what it would have drawn (inferred from the code, not run).
  - Leaving out one pick can change later picks. The sampler spreads piece kinds over the picks so far, so a different first pick shifts the ranking at later starts. In the real `--count 3` dry run above, c1 to c4 changed. Both left-out routes were at the first launch pad: the three-curve build, and next in line the same curves into a goal basin, which went out as `4RCQ2U2H7D`. c2 to c4 changed only because c1 did.
  - The count in the stderr line is of routes that were next in line at their start and were left out. It can pass the number of picks replaced. A `--cover` run samples all its candidates for the fill and uses only the slots left. In a nothing-left run every route is counted.
  - By the hand-out lists, 10 of 230 hand-outs repeated a build: 9 under the same code and 1 under a new one. s59-t75's "1 build under two codes" is that one. The 9 are the same defect seen by the code. This fix stops both kinds across runs.
  - `README.md`'s deliver section and `environment.md`'s tool notes do not say that a build is handed out once. Both are outside this task's scope.
  - A broken earlier record now stops a plain run (the trust decision above). If that is not wanted, the change is to skip the run that will not read and say so on stderr. It is Colby's call, because a skipped run is a way for a repeat to go out unseen.
- **Friction:**
  - "The flags and seed of the run that picked `OA59BR6E6Y`": four runs handed out that code. I used the first, `20261130-215706`.
  - "`deliver --dry-run` there must print byte for byte what `main` prints", for a root with no earlier runs: the root is not a command-line flag. `--out` names the run's own folder. So the comparison went through `main(out_root=...)` in a scratch driver, not the command line.
  - `main` moved 5 commits during the task (`86aba8d` to `cdb071f`). None touches a file this task reads or changes: `git diff --stat 86aba8d main` lists only the ledger and `s59-overnight-decisions.tsv`.
  - The usage limit cut the task off once. Nothing had been committed or edited, so only time was lost.
  - The Mac's load average read between 240 and 340 each time I looked. The serial run of `tests/test_deliver.py` took 352 s and the affected tests 559 s.
  - Time: about 50 minutes by the Mac's clock after the cut-off (07:33 to 08:24), plus the reading done before it. Inside the 120-minute budget.
  - The task routine's close asks for `TASK-CLOSED` in the ledger. The brief keeps the ledger with the lead, so this report's commit does not carry that line.
- **Next:** the lead closes the task in the ledger and merges. Two things a later task could take, neither opened here: say in `README.md` that a build goes out once, and decide whether a broken earlier record should stop a run or be skipped with a line on stderr.

## Parked (the lead, 2026-12-28 16:57)

- The reviewer (checkout `panel-t81`, since emptied with the scratch folder) was cut off by the usage limit on 2026-12-23 before reporting. No finding is known; none is ruled out.
- **Before a merge:** an independent review of `scripts/deliver.py`'s `EarlierHandOuts` path, then the merge gate.
