# s59-t2 — why a rails round placed no rails, and why two rounds drew the same picks (s58-t68, again)

**Status:** DONE. One question waits for Colby: should a course that never played be labelled `not played` instead of `rejected`? The proposal and its diff are under *For the record*. Nothing in this task changed a label or the hand-out rule.

**In one paragraph:** Both defects came from one function, `route_search.sample_routes`, which picks deliver's courses. First, `--rails` let rail routes into each launch pad's pool, but the ranking could not see a rail. A rail adds no middle piece and no new kind, and the last tie-break puts fewer rails first. So every pad picked a flat route, and round 3 drew exactly the plain picks. Second, the function took no input that changes from round to round. Any two rounds with the same palette drew the same courses, so round 6 replayed round 3. The fix adds the rail count to the ranking, after the kind spread. It also gives `sample_routes` and `deliver` a `--seed`, and the night runner hands each deliver round its own seed: the night's seed times 1000 plus the round number. That seed is recorded in the round's `args` in night.json. A dry run of round 3's flags with the seed the night would give it now picks 7 of 10 routes with rails. Round 6's flags with its seed share no course with round 3 or with s58's ten. The same seed draws the same ten again, so a resumed night draws what it would have drawn.

## Open (written before the work)

- **Goal:** s58-t67 found block B's round 3 (`--rails --max-rails 2`) placed no rails, and round 6 (plain) replayed round 3's ten courses exactly, so 5 of 22 hand-outs were repeats; find why, and make each round draw what its settings ask and differ from earlier rounds of the night (s58-t68's open half, which never ran).
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`, `traxgen/route_search.py`, `tests/test_route_search.py`, `scripts/night.py`, `tests/test_night.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* reproduce both rounds' picks offline with `deliver --dry-run` and the same arguments; find where the rail setting and the sampling seed are lost; fix so a rails round's picks hold rails and a night's rounds draw with distinct seeds, recorded in `night.json`.
  2. *True after:* a dry run of round 3's arguments picks routes with rails; two rounds of one night with the same arguments pick different courses; the same night resumed draws the same picks again.
  3. *Miss cases:* the hand-out rule or labels changed (Colby's gate: s58-t67's "never-played codes labelled rejected" goes in the report as a proposal, with its diff, not merged); variety bought by dropping the cover aim; a resumed night draws new picks.
  4. *Reads:* `screenshots/deliver/` and `screenshots/night/20261208-000830/night.json` from the s58 night, s58-t67's and s58-t68's reports.
  5. *Check:* tests pin a rails round holding rails, two rounds differing and a resume repeating; the report quotes both dry runs.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **Reproduced.** At the open commit, `deliver --rails --max-rails 2 --count 8 --candidates 10 --dry-run` printed the ten courses of s58's round 3 (`screenshots/deliver/20261208-005637`) and round 6 (`-012619`), the same ten sha256 prefixes in the same order, none with a rail. s58's deliver.json files show round 3 and round 6 hold the same ten (10 of 10).
  - **Defect 1, the rails round with no rails.** `sample_routes` takes one pick per launch pad, ranked by the most middle pieces, then the kind the picks so far use least, then `order_key`. A rail is not a tile, so a rail route ties a flat route of the same pieces on the first two keys. `order_key` then puts fewer rails first, so the flat route always won. The new failing test proved it at depth 1: `sample_routes(..., rails=True, max_rails=2)` picked 6 routes and none had a rail.
  - **Defect 2, the repeated picks.** `sample_routes` is deterministic, and nothing in a night changed its input between rounds with the same palette. The night's seed fed only `random_palette`. Round 6's plain flags drew the same picks as round 3's rails flags, because of defect 1. Even without defect 1, a `--repeat` night would replay every round that has neither `--cover` nor `random_palette` each time the plan came round.
  - **Fix.** In `sample_routes`, a start's ties after the kind spread go to the rail count the picks so far use least (0, 1 or 2 rails), then to `order_key`. With `rails` off every route has 0 rails, so the picks are unchanged. A new `seed` argument shifts which starts the picks come from and shuffles each start's last tie-break. With no seed, the picks are the same as before. `deliver` passes `--seed` through to `candidates` and to `--cover`'s spread fill. The night runner's `Plan.round_at` adds `--seed <night seed * 1000 + round number>` to every deliver round. So night.json records the seed in each round's `args`, and a resume recomputes the same seed for the same round number. `--seed` joins the flags a plan may not set.
  - **Kept.** The cover aim is unchanged: `greedy_cover` still picks first, and only the spread fill takes the seed. Labels, `hand_out` and the grader are unchanged.
- **What changed:** `traxgen/route_search.py` (`sample_routes`), `scripts/deliver.py` (`candidates`, `cover_candidates`, `build_parser`, `main`'s flags, the docstring), `scripts/night.py` (`RUNNER_FLAGS`, `Plan.round_at`, the docstring, `--seed`'s help), `tests/test_route_search.py`, `tests/test_deliver.py` and `tests/test_night.py` (five new tests; `test_each_round_runs_deliver_in_a_named_folder_with_its_log` now expects `--seed` before `--out`; one new refused-flag case). The failing tests are commit 994fae5, before the fix.
- **Evidence:**
  - Dry runs, compared by sha256 prefix against s58's deliver.json files with a scratch script (`compare_picks.py`, outside the repo):

    | Run | Flags | Picks | With rails | Shared with s58's ten |
    |---|---|---|---|---|
    | open commit | round 3's: `--rails --max-rails 2 --count 8 --candidates 10` | 10 | 0 | 10 |
    | fix, no seed | round 3's | 10 | 6 | 3 |
    | fix, round 3's night seed | round 3's `--seed 20261208000830003` | 10 | 7 | 0 |
    | fix, round 6's night seed | round 6's: `--count 8 --candidates 10 --seed 20261208000830006` | 10 | 0 | 0 |
    | the same, run again | as above | 10 | 0 | 0 |
    | fix, round 12's night seed | round 6's flags, `--seed 20261208000830012` (round 6 repeated by `--repeat`) | 10 | 0 | 0 |

    Round 6's seed, run twice, printed the same ten lines. Every other pair of runs after the fix shares 0 courses. The fix without a seed shares 3 with the open commit: on those three pads the ranking still picks the flat route.
  - Round 3's flags with its night seed, as printed:

    ```
    c1 0e113bdd8589 STARTER@(2,-3)r0 CURVE@(0,-3)r2 SWITCH_LEFT@(0,0)r1 CURVE@(1,0)r4 GOAL_BASIN@(0,1)r0 rails=[(0, 2, 2), (1, 0, 7)]
    c2 71c5cefca43b STARTER@(3,-4)r0 CROSS@(3,-1)r1 SWITCH_RIGHT@(3,0)r1 SWITCH_RIGHT@(2,1)r0 GOAL_RAIL@(1,1)r3 rails=[(0, 0, 0)]
    c3 bbfcf49209ea STARTER@(4,-5)r0 CURVE@(3,-5)r5 THREEWAY@(2,-4)r1 CURVE@(2,-3)r0 GOAL_BASIN@(3,-4)r1
    c4 a566e3c1389a STARTER@(5,-3)r0 CROSS@(3,-3)r0 CANNON@(2,-3)r3 CROSS@(-1,-3)r0 GOAL_RAIL@(-2,-3)r3 rails=[(0, 2, 5), (2, 2, -6)]
    c5 1d3d642b07d6 STARTER@(7,-5)r0 SWITCH_LEFT@(3,-5)r3 THREEWAY@(2,-4)r3 SWITCH_LEFT@(1,-4)r3 GOAL_RAIL@(0,-3)r2 rails=[(0, 2, 8)]
    c6 9e9893679ab2 STARTER@(-4,2)r0 CANNON@(-4,3)r1 SWITCH_RIGHT@(-4,4)r1 SWITCH_RIGHT@(-5,5)r0 GOAL_RAIL@(-6,5)r3
    c7 8a45edf0615e STARTER@(-3,4)r0 CURVE@(-3,5)r3 CURVE@(-2,5)r2 CURVE@(-1,4)r5 GOAL_BASIN@(2,4)r0 rails=[(3, 5, 7)]
    c8 b8656280baa2 STARTER@(-2,4)r0 CROSS@(-3,4)r0 CROSS@(-4,4)r0 CROSS@(-5,4)r0 GOAL_RAIL@(-6,4)r3
    c9 3904f69e936e STARTER@(0,-3)r0 SWITCH_LEFT@(0,-1)r1 CANNON@(1,-1)r0 SWITCH_LEFT@(3,-1)r0 GOAL_RAIL@(4,-2)r5 rails=[(0, 0, 5), (2, 5, 0)]
    c10 fa4e7a82f7fe STARTER@(1,-3)r0 SWITCH_RIGHT@(1,-1)r1 SWITCH_RIGHT@(0,0)r0 THREEWAY@(-1,0)r0 GOAL_RAIL@(-2,0)r3 rails=[(0, 0, 5)]
    ```

    Round 6's flags with its night seed, as printed:

    ```
    c1 d9872fddc03a STARTER@(5,-3)r0 CANNON@(4,-3)r3 CURVE@(3,-3)r2 CURVE@(3,-2)r1 GOAL_RAIL@(2,-1)r2
    c2 e230f5583a76 STARTER@(7,-5)r0 SWITCH_RIGHT@(6,-5)r1 THREEWAY@(6,-6)r3 CROSS@(5,-6)r0 GOAL_RAIL@(4,-6)r3
    c3 312f801f5f66 STARTER@(-4,1)r0 SWITCH_LEFT@(-4,2)r1 CURVE@(-3,2)r2 CURVE@(-2,1)r4 GOAL_BASIN@(-3,1)r1
    c4 e77a160dceed STARTER@(-3,4)r0 CROSS@(-2,3)r0 CROSS@(-1,2)r0 CROSS@(0,1)r0 GOAL_BASIN@(1,0)r1
    c5 c17955bdc1cf STARTER@(-2,4)r0 SWITCH_LEFT@(-2,5)r1 SWITCH_LEFT@(-1,5)r0 THREEWAY@(0,4)r0 GOAL_BASIN@(1,4)r0
    c6 e035aa310dc9 STARTER@(0,-3)r0 CANNON@(0,-2)r1 SWITCH_RIGHT@(0,-1)r1 SWITCH_RIGHT@(-1,0)r0 GOAL_BASIN@(-2,0)r1
    c7 74bc745dd2e3 STARTER@(1,-3)r0 CURVE@(1,-2)r0 CURVE@(2,-3)r5 CURVE@(3,-3)r0 GOAL_RAIL@(3,-2)r1
    c8 537d3113495a STARTER@(2,-4)r0 CROSS@(2,-3)r1 CROSS@(2,-2)r1 CROSS@(2,-1)r1 GOAL_BASIN@(2,0)r1
    c9 9227f369c087 STARTER@(3,-4)r0 SWITCH_LEFT@(2,-4)r3 SWITCH_LEFT@(1,-3)r2 THREEWAY@(1,-2)r0 GOAL_RAIL@(2,-2)r0
    c10 1d9909a91f22 STARTER@(4,-5)r0 SWITCH_RIGHT@(4,-4)r1 CANNON@(3,-3)r2 SWITCH_RIGHT@(2,-2)r0 GOAL_RAIL@(1,-2)r3
    ```
  - `scripts.night --plan <s58's plan> --repeat --until 04:00 --seed 20261208000830 --dry-run` lists every deliver round with its own seed: `round 3 rails ...: deliver --rails --max-rails 2 --count 8 --candidates 10 --seed 20261208000830003`, `round 6 plain ...: deliver --count 8 --candidates 10 --seed 20261208000830006`, `round 12 plain ...: ... --seed 20261208000830012`. Round 5's drawn palette is the one s58's round 5 played (`STARTER=1,GOAL_BASIN=1,GOAL_RAIL=1,CROSS=1,CANNON=1,SWITCH_LEFT=1,STACKER=20,STACKER_SMALL=9`), so the palette draw is unchanged.
  - Tests: `uv run python -m scripts.affected_tests --base e865a2e` named 38 files; `uv run pytest -n 2` on them: `1053 passed, 33 skipped in 474.13s` (junit: errors 0, failures 0, tests 1086). `ruff check` on the six changed files: `All checks passed!`
  - `task_check`: `s59-t2: in scope -- 7 files changed since open commit e865a2e, all declared`
  - The five new tests failed at commit 994fae5, before the fix: both rails tests with `assert any(...)` False, the seed tests with `unexpected keyword argument 'seed'` and `unrecognized arguments: --seed 1`, and the night test with `'--seed' is not in list`.
- **Decisions made inside the task:**
  - `--rails` stays "also allow rails", as its help text says, so a rails round mixes flat and rail routes. A round that must hold only rail routes already has `--with-rail` or `--min-rails 1`.
  - The rail count ranks after the kind spread, not before it, so s55-t55's spread over kinds stays the first concern. Round 3's flags still drew 7 rail routes out of 10.
  - The seed both shifts the starting pad and shuffles the last tie-break. A shift alone gives only about `starts / n` different sets of pads, and each pad would keep its one pick.
  - The night derives the seed as `night seed * 1000 + round number`, not as a hash, so a person can read the night and round off it. Seeds collide only past 999 rounds in a night.
  - The seed goes into `args`, as `random_palette`'s `--pieces` already does, not into a new night.json field. That keeps the night.json shape, and the edit, inside `Plan.round_at`.
  - Without `--seed`, a hand-run `deliver` draws the same picks as before the change, so its existing tests and today's default hand-out stay as they were.
- **For the record:**
  - s59-t2: s58's round 3 placed no rail because `sample_routes` could not rank a rail: a rail adds no middle piece and no kind, and `order_key` puts fewer rails first. Round 6 replayed round 3 because `sample_routes` was deterministic and the night never varied its input. Now the rail count ranks after the kind spread, and each deliver round runs with `--seed` = the night's seed times 1000 plus the round number, recorded in night.json's round `args`. A plan may not set `--seed`.
  - With a seed, the last tie-break is shuffled. So a seeded pick's goal is drawn between GOAL_RAIL and GOAL_BASIN where both fit: 16 of the 30 picks in the three seeded dry runs under *Evidence* end in the basin (3, 5 and 8 per run). The open commit's ten, which are s58's ten, all end in GOAL_RAIL, the lower `KIND_RANK`. The basin's finish is read by trail (D113, D117), so this changes the night's mix, not what can be judged.
  - **Proposal for Colby (not applied): a never-played course gets its own label.** s58-t67 found G7V2FQJ4LO, ISTCCJG9JZ and 6XZTW2OELC labelled `rejected`, reason `never played`, in round 6 (adb timeouts), after round 3 handed them out as verified. So the night's record gives a course that never played the same label as a seen miss. The proposal adds `not played`. It is not in `HANDED_OUT`, so the hand-out rule does not change. The grader keys on the verdict `no run`, not the label (`deliver.grade_planted_miss`, `night.grader_alarm`), and `night_coverage` and `night_report` read only handed-out codes, so neither changes. The exact diff:

    ```diff
    --- a/traxgen/trail.py
    +++ b/traxgen/trail.py
    @@ class FinishLabel(StrEnum):
         VERIFIED = "verified"  # its trail is seen to end in the goal
         UNVERIFIED_VALID = "unverified valid"  # rules pass, button active, the reader cannot tell
    -    REJECTED = "rejected"  # its trail is seen to end elsewhere, or anything else fails
    +    REJECTED = "rejected"  # it played, and its trail is seen to end elsewhere or a check fails
    +    NOT_PLAYED = "not played"  # it never loaded, or no frame came after play
    --- a/scripts/deliver.py
    +++ b/scripts/deliver.py
    @@ module docstring, step 4
        VALID, its play button read active and the reader cannot tell; **rejected** when a
    -   trail is seen to end elsewhere, the button is pale, or the run never played. The
    -   burst is recorded beside the label and never decides it;
    +   trail is seen to end elsewhere or the button is pale; **not played** when the course
    +   never loaded or no frame came after play. The burst is recorded beside the label
    +   and never decides it;
    @@ def judge(candidate, folder, record)
    -    rejected = FinishLabel.REJECTED.value
    +    not_played = FinishLabel.NOT_PLAYED.value
         if "error" in record:
             return {"verdict": "no run", "source": str(record["error"]), "delivered": False,
    -                "label": rejected, "label_reason": "never played"}
    +                "label": not_played, "label_reason": "never played"}
    @@
         if not shots:
             return {"verdict": "no run", "source": "no frames after play", "delivered": False,
    -                "label": rejected, "label_reason": "no frames after play"}
    +                "label": not_played, "label_reason": "no frames after play"}
    --- a/tests/test_deliver.py
    +++ b/tests/test_deliver.py
    @@ def test_unverified_valid_codes_are_handed_out_labelled_after_the_verified(
         assert labels == ["unverified valid", "rejected", "verified", "unverified valid",
    -                      "rejected", "verified"]
    +                      "not played", "verified"]
    ```

    One case stays `rejected` either way: `trail.label_run`'s "run not judged" path, for a run that played but whose burst reads UNJUDGED. The proposal leaves that one alone.
- **Friction:**
  - The Mac's one-minute load average reached 121, with swap at 16.4 of 17.4 GB, while other agents ran. A depth-3 rails dry run took about 8 minutes of wall time for about 4 CPU minutes. I ran one heavy process at a time.
  - A foreground `while kill -0` wait is moved to the background after about 3 minutes. Waiting on a long dry run took several calls.
- **Next:**
  - Merge, then run a dry night (`scripts.night --plan ... --dry-run`). Each deliver line should carry its own `--seed`.
  - Merge notes: s59-t1 and s59-t3 also edit `scripts/deliver.py` and `scripts/night.py`. This task touches only `candidates`, `cover_candidates`, `build_parser` (one new argument), `main`'s `flags` dict and the module docstring in deliver, and `RUNNER_FLAGS`, `Plan.round_at`, the `--seed` help and the module docstring in night.
  - Colby's call on the `not played` label above.
  - A cheap always-on signal for this class of bug: `night_report` could flag any code handed out by more than one round of a night. s58's repeat was found only by reading the deliver.json files by hand (s58-t67). Not built here; it is outside this task's scope.
