# s58-t17 — boards for a STRAIGHT rail into a THREEWAY, and a SPIRAL 6 above its CATCH

**Status:** DONE

**In one paragraph:** Both measurements are built and uploaded, six codes in all, nothing played. The THREEWAY board puts a 2-cell rail falling 2 into each of the THREEWAY's four rail sides, and out of each of its two ways out, beside a control the app has already finished (D124). Seven tests do not fit on one board, so they sit on two: `RODC9VKI8M` (six) and `VNDQ7FUKNG` (one). The SPIRAL question is four one-test courses: a SPIRAL 6 above its CATCH at two level heights, each with a 7-above control. Their codes are `WDME4JSK3N`, `8O8UQ8QA4R`, `XM4SVIB2YN` and `984PBD5KZV`. Every test names one GOAL_BASIN cell. If the rule holds, the trail ends there. If it fails, it does not.

## Open (written before the work)
- **Goal:** Build the two measurement boards s58-t10 ranked cheapest and most useful (20 and 23 corpus courses blocked on them), for live runs later tonight.
- **Scope:** `scripts/probe_threeway_rail.py`, `tests/test_probe_threeway_rail.py`, `scripts/probe_spiral_height.py`, `tests/test_probe_spiral_height.py`.
- **Budget:** 90 minutes; uploads allowed (at most 8), no renders.
- **Done check:**
  1. *Step:* one board per question from Colby's set, each with a manifest that states what the frames show if the rule holds and if it does not, written under `screenshots/`, uploaded with `--upload`.
  2. *True after:* each board has a code, a sha256 and two declared readings that differ in a named cell or trail.
  3. *Miss cases:* a board both readings would draw the same; a rail past its drop limit (the app draws none, s55-t11); a level tile on a pillar's top cell (#43).
  4. *Reads:* the manifests, the course files, s58-t10's report, `scripts/height_pieces.py` and `scripts/rail_board.py`.
  5. *Check:* the tests rebuild each board to its sha256 and confirm the two readings differ.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
  - **What the blocked courses hold.** A scratch run over s58-t10's last rung read each refusal's courses.
    - THREEWAY, 20 courses, 48 rail ends. In by side 1 (7), side 2 (7) and side 3 (10). Out by side 5 (13). Flat at side 2 (2) and side 5 (3). 6 climb up from a CANNON, which is a different unmeasured rule.
    - SPIRAL, 23 courses. Every gap of 6 is a CATCH raised under its level. The commonest: a level at 2.52 (7 small stackers) over a CATCH 2 up, 7 courses; a level at 2.16 over a CATCH 1 up, 5 courses; a level at 3.24 over a CATCH 4 up, 4 courses.
  - **The THREEWAY board.** Each test is one route travelling E from its own launch pad, packed GAP 3 apart by `rail_landings.pack`:
    - `control_beside`: pad and THREEWAY side by side at ground, in by 2, out by 5 into a GOAL_BASIN. D124's measured case. If it misses, the run is no evidence.
    - `into_side1`, `into_side2`, `into_side3`, `into_side5`: pad 2 up, a 2-cell rail falling 2 into that side, then a GOAL_BASIN on the THREEWAY's way out.
    - `out_of_side5`, `out_of_side2`: pad and THREEWAY side by side 2 up, then a 2-cell rail falling 2 from the way out into a GOAL_BASIN.
    - Board 1 holds the control and five probes. `out_of_side2` did not fit, so it is board 2.
  - **The SPIRAL courses.** Each starts from `height_pieces`' measured `spiral_side2_adjacent` (`E8ZP22PJBI`): a STARTER on the level beside the SPIRAL, the CATCH below it, a GOAL_BASIN on the CATCH's way out.
    - One change for every course: the SPIRAL stands at the level's NW corner, not its E one. At the E corner the trail reader finds the goal drawn under the level, so the last frame cannot tell (`E8ZP22PJBI` reads finished only through earlier frames). At NW the goal is in clear view.
    - `gap7_level6` is the control. `gap6_level6` raises the CATCH and its basin 1. `gap7_level7` puts the level at 2.52 with the CATCH and basin 1 up. `gap6_level7` raises them 2, the corpus' commonest form.
    - The basin stands at the CATCH's height. Otherwise the CATCH's way out would be a step down, which is unmeasured too and would muddy the reading.
  - **The readings.** Each test's manifest row carries `holds`, `fails` and `differs_at`, the GOAL_BASIN cell. They are the checker's own verdicts under each rule:
    - THREEWAY: with THREEWAY added to `RAIL_PIECES`, every probe reads VALID. With it added to `RAIL_REFUSED` (as GOAL_RAIL is), every probe reads INVALID. An `into` pad then loads no marble; an `out_of` route stops at the THREEWAY.
    - SPIRAL: with `LEVEL_DROP_GAP` read as 6, both gap-6 courses read VALID. As the checker stands they read UNMEASURED with the corpus' exact refusal.
  - **Uploads.** 6 of the 8 allowed. Codes are in the manifests.
  - **The judges were tried on runs already on disk.** `judge_board` on s55-t15's rail landings reads all six as recorded, `into_goal_rail` as "no trail". That is the shape of a failed `into` test here. `judge` on `height_pieces`' spiral and drop runs reads each one that finished as finished, and the two that bounced as unread, because their goal is hidden.
- **What changed:**
  - `scripts/probe_threeway_rail.py`: builds, uploads (`--upload`) and judges (`--judge`) the THREEWAY boards. Writes `screenshots/threeway_rail/<board>.course` and `boards.json`.
  - `scripts/probe_spiral_height.py`: the same for the four SPIRAL courses, into `screenshots/spiral_height/`. It judges with `trail.read_run` plus the burst from `frames.json`.
  - `tests/test_probe_threeway_rail.py` (13 tests) and `tests/test_probe_spiral_height.py` (9 tests). They rebuild every course to its pinned sha256. They check that the two readings disagree under the checker, that each reading names the test's own GOAL_BASIN cell, and that every rail falls 2 over 2 cells. Each THREEWAY test alone validates against Colby's set, and so does each SPIRAL course. No level tile stands on a pillar top. Each gap-6 course differs from its control only in the CATCH and basin heights. Every goal is in the trail reader's clear view.
- **Evidence:**
  - `task_check`: `s58-t17: in scope -- 5 files changed since open commit 399ab00, all declared` (the four files, plus this report).
  - `uv run pytest tests/test_probe_threeway_rail.py tests/test_probe_spiral_height.py -n 0 -q`: 22 passed in 0.74 s.
  - `uv run pytest -q -n 3`: 2067 passed in 239.19 s.
  - `ruff check` on the four files: all checks passed.
  - Upload output, 2026-12-07:
    - `threeway_rail1` sha256 `dd9bf706f567...` -> `RODC9VKI8M`
    - `threeway_rail2` sha256 `486f881ed067...` -> `VNDQ7FUKNG`
    - `gap7_level6` sha256 `0818f8191b2b...` -> `WDME4JSK3N` (checker VALID)
    - `gap6_level6` sha256 `fe2d4b68c126...` -> `8O8UQ8QA4R` (checker UNMEASURED: a SPIRAL 6 above its CATCH)
    - `gap7_level7` sha256 `2126be0d5c3a...` -> `XM4SVIB2YN` (checker VALID)
    - `gap6_level7` sha256 `5d2e8de58abc...` -> `984PBD5KZV` (checker UNMEASURED: a SPIRAL 6 above its CATCH)
- **Decisions made inside the task:**
  - Seven THREEWAY tests, not the four sides the corpus needs. Adding THREEWAY to `RAIL_PIECES` opens every side the THREEWAY's tracks use, so each is measured: into 1, 2, 3 and 5, out of 5 and 2. The corpus' flat rails at sides 2 and 5 could run either way, so both directions matter there.
  - Every rail falls 2 over 2 cells: inside D123's limit of 5, inside the corpus' range, and the same rail s55-t15 put into the CROSS and switches.
  - A control on the THREEWAY board, so a dead run is told apart from a failed rule.
  - The SPIRAL question is four courses, not one board. The trail reader's level rules (a hidden goal, earlier frames) read one pad and one goal per course, and the burst cannot say which of several finished.
  - Two level heights, each with its own control. If `gap6_level7` fails but `gap6_level6` finishes, `gap7_level7` says whether the level height or the gap is the cause. `gap7_level7` is declared `finished` because the checker already calls it VALID, never played.
  - Both readings are written as checker verdicts under a changed rule. The tests swap the rule with `monkeypatch`; `track_graph.py` is not edited.
- **For the record:**
  - **Six codes wait for a live run** (`screenshots/threeway_rail/boards.json`, `screenshots/spiral_height/cases.json`). Play them in one boot: `uv run python -m scripts.probe_finish_frames --link RODC9VKI8M VNDQ7FUKNG WDME4JSK3N 8O8UQ8QA4R XM4SVIB2YN 984PBD5KZV`. Then judge: `uv run python -m scripts.probe_threeway_rail --judge` and `uv run python -m scripts.probe_spiral_height --judge`.
  - **What each result would change** (proposed, not applied). THREEWAY tests finishing: add THREEWAY to `RAIL_PIECES`. `into` pads leaving no trail: add it to `RAIL_REFUSED`, as GOAL_RAIL is. Gap-6 courses finishing: the checker's level drop becomes 6 or 7, not 7 only. Then rerun `scripts.audit_checker_corpus` to see how many of the 20 and 23 courses get past their first refusal.
  - **A level board's drop piece belongs at the level's NW corner** (for `environment.md` or `knowledge/`). At the E corner, where `height_pieces` puts it, the CATCH sends the marble screen-up and the trail reader finds the goal drawn under the level. That is why `E8ZP22PJBI` reads finished only through earlier frames, and `height_pieces`' two bounced-rail runs read unread.
- **Friction:** The worktree refuses compound shell commands, so scratch analysis ran as files in the scratchpad with `uv run --directory`. That built a fresh `.venv` in the worktree on first use (gitignored, a known gotcha). A helper first named `test_of` would have been collected by pytest when a test imported it; renamed `spec_of`.
- **Next:** The live half, as its own task: play the six codes in one boot and judge them. If a rule holds, its change to `track_graph.py` is a separate task, with these courses as its tests.
