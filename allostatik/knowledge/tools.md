# traxgen: tools by session

**Read this before you run a probe, a board builder, `deliver`, a night or a report script, when you look for the script that does a job, and before you give Colby a command for one.**

Moved word for word from `allostatik/knowledge/environment.md` in s61's load cut (2026-12-28). It is not loaded at the start. New entries of this kind go here.

Where this page says `environment.md`, *Working notes* or Part 2, the words it means may have moved in the same cut. The pages are `render.md`, `tools.md`, `other-surfaces.md`, `task-routine.md`, `close-additions.md`, `drift-surfaces.md`, `panel.md` and `accounts.md`, all in `allostatik/knowledge/`.

Like `environment.md`, only the session close writes this page.

## Added since the move

- **s61 tools.**
  - `uv run python -m scripts.field_compare description|instructions|PATH [--from FILE] [--quiet]`: copy a claude.ai field first; exit 0 `MATCH`, 1 `DIFFERS`, 2 `CANNOT CHECK` (s61-t4).
  - `uv run python -m scripts.handoff_forms [--name DESCRIPTION]`: the handoff's file name, title, commit and the close's last lines, printed only once everything is committed and pushed; with `--name`, the `/rename` line (s61-t5).
  - `task_check` fails a task that changes one of the five state pages (`STATE_PAGES` in `scripts/task_check.py`: `render.md`, `tools.md`, `other-surfaces.md`, `accounts.md`, `docs/plan-items-s61.md`), and `close_check` reads them back (s61-t6).
  - The load cut's own tools are in `knowledge/docs/s61-load-cut/`. `apply_moves.py` and `apply_places.py` built the landing, and each refuses a second run. `run_test.py`, `grade_join.py` and `sentence_check.py` ran and marked the test sessions. `rows_report.py` and `places_report.py` build the pages of rows and candidates. To test a later change to the start text the same way, put the copies beside the repo, never under a temp folder (s61-t1).
  - `pbpaste` writes MacRoman bytes when the language setting is C (`LC_ALL=C pbpaste` turned a long dash into byte `d1`). `LC_CTYPE=UTF-8 pbpaste` gives UTF-8; `scripts.field_compare.read_clipboard` sets it (s61-t4).

## From `environment.md`

- **A piece's ring test board** (s46, D098; s47, D100): `uv run python -m scripts.ring_board KIND --no-goals` uploads the goal-less board, `uv run python -m scripts.probe_finish_frames --link <code>` plays it (frames go to a fresh `run_<n>` if the code already has some), and the exits come from its trails through `ring_board.STANDARD_SQUARE_SCREEN` (s47-t4's reading, in its report). `read_ring_board KIND` still needs the goal board too. Since s48 the probe's load refuses the build tutorial, a loading screen and the launcher (D102), so a failed attempt says why; `before.png` is still worth a look for screens no check knows.
- **Two marbles at one switch** (s48-t4): `uv run python -m scripts.probe_switch_flip --pairs-only --run 3` uploads a goal-less board with each switch fed by a near launch pad and a far one behind a straight run of X-intersections. Three gives the order cleanly; six loses the far marble.
- **s58 tools.**
  - `caffeinate -di uv run python -m scripts.night --until HH:MM [--plan FILE [--repeat]]` runs a night; `--dry-run` first shows the schedule and the command; `--resume screenshots/night/<stamp>` carries on (s58-t2). Its record is `screenshots/night/<stamp>/night.json`, each round with swap, memory free and `load_avg` read before its boot (s58-t31, t64). A plan entry can be a probe round, with `probe`, `runs`, `judge` and `declared`; it uploads nothing (s58-t53). `scripts.night_report` reads a night, probe rounds included (s58-t54).
  - `uv run python -m scripts.night_tokens --since <time> [--until <time>] [--project-dir DIR]`: token counts, not dollars; run it from the main repo, not a worktree (s58-t3).
  - `uv run python -m scripts.close_check [--base REV]`: the close's read-back check (s58-t5).
  - `deliver` writes `uploads.json` per upload and takes `--out DIR` (s58-t2).
  - Probes: `scripts.probe_level_miss` (s58-t4); `scripts.probe_hidden_miss [--upload | --judge | --cut]` (s58-t30); `scripts.eval_hidden_miss [--all] [--search STRIDE]`, `--all` about 15 minutes (s58-t6); `scripts.probe_threeway_rail` and `scripts.probe_spiral_height`, each with `--judge` (s58-t17).
  - `scripts.piece_timing` prints the stop-square fit and the trail fit side by side; `--plan [--count N] [--plays N] [--handed-out-only]` picks a replay for the trail fit; about 40 s (s58-t8, t26).
  - Race: `uv run python -m scripts.race_search [--upload] [--search]` (s58-t44); `scripts.race_result --manifest PATH` (s58-t50).
  - Sidecars carry `polled_steps` (s58-t32), `tap_time` and `frame_times` (s58-t49); older ones lack them, so read with `.get(...)`. Adding a field does not bump `SIDECAR_VERSION`.
  - An upload needs only `Content-Type`; the other headers were tested one at a time, not together (s58-t36).
- **s57 tools.**
  - `uv run python -m scripts.night_coverage [--since STAMP] [--palettes K]`, about 35 s: which placements no handed-out course has held (s57-t3).
  - `uv run python -m scripts.deliver --cover [--dry-run]` aims the picks at those placements, about 45 s for the cover walk (s57-t18). Its codes are labelled verified or unverified valid (D134, s57-t21).
  - `uv run python -m scripts.piece_timing [--runs]` fits run time per piece kind over the tap-timed runs on disk (s57-t13).
  - `uv run python -m scripts.occlusion_census [--no-search] [--stride N]`, about 33 minutes with the search; run `--no-search` first (s57-t20).
  - `read_ring_board` takes the first run whose stop square showed, or refuses; `read_ring_board CROSS` needs `8NN7VNHLIA` played first (s57-t10).
- **s52 tools.** `uv run python -m scripts.search_routes [--upload]` generates courses the checker calls VALID (manifest `screenshots/ring_board/routes.json`); `scripts.probe_goal_basin` builds the basin board; `scripts.read_trail_ends <frames dir> <manifest> [key]` reads where each trail ends (standard square; pads closer than two cells claim each other's trails). `sh allostatik/scripts/session-check.sh open` runs the open's checks since v0.6.0 (s60), the clean start (`state-check.sh`, D109) among them.
- **s55 tools, reopened.**
  - `route_search.sample_routes(...)`, deliver's picker.
  - `scripts.deliver` plays the control `KN6F459ZR3` and the planted miss `NEJM79WSO7` before its candidates in each boot; `--no-controls` skips them (s55-t73).
  - `probe_corpus_rails --last` reads the five rails far past the limit (s55-t71).
  - `scripts.probe_corpus_rails` (#39).
  - `scripts.probe_board_screen build --plates lone|pair|square [--goal-kind GOAL_RAIL]` and `fit NAME WITH BARE` (screen maps). On the standard square one calibration cell sits under the toolbar; the fit uses six (s55-t49).
  - `scripts.analyze_run_times [--runs]` (run durations, from `tap_time` when recorded).
  - `scripts.perpetual_probe` (cannon loops).
- **s55 tools.**
  - `uv run python -m scripts.deliver --count N --candidates M [--pieces KIND=N,...] [--max-pieces K] [--rails --max-rails R --min-rails R] [--levels] [--with KIND,...] [--with-rail] [--with-climb]`: the user story end to end; prints the handed-out codes last; `screenshots/deliver/<stamp>/` holds `played.json`, `deliver.json`, the courses and the frames. Sampled (D130): two-rail depth 2 about 10 s, depth 3 with rails about 26 s.
  - `generate --search` also takes `--pieces`, `--rails`, `--max-rails` and `--levels`.
  - Measurement boards, each with `--upload` and `--judge`: `scripts.probe_rails` (s55-t10), `scripts.rail_board` (t11, t19), `scripts.rail_landings` (t15), `scripts.height_pieces` (t26, t28); `scripts.probe_trail_cases --judge` (t2). `scripts.read_ring_exits KIND` reads a goal-less ring board's exits (t21).
  - The suite runs in parallel by default (`-n auto --dist loadfile`), about 110 s on a loaded Mac; `-n 0` runs it serially; `--durations` still works. The slowest file is `test_probe_trail_cases` (s57-t16).
- **s54 tools.**
  - `uv run python -m traxgen generate --set vertical-starter --board standard-square --search --count N --out x.course` writes `x-1.course` .. `x-N.course` (D118).
  - `uv run python -m scripts.probe_trail_cases [--upload]` builds s54-t6's five stress courses into `screenshots/trail_cases/`.
  - `scripts.search_routes.course_of(route)` still takes the one argument s53's recipe uses.
- **Two s50 probes** (lone or standard board, uploaded, read by trails and the finish check): `uv run python -m scripts.probe_two_marbles` (launch pads with two joined ports, D106) and `uv run python -m scripts.probe_half_holes` (a goal on every half-hole, D107); each writes its manifest under `screenshots/ring_board/` and prints the codes to pass to `probe_finish_frames --link`.
- **A level board's drop piece belongs at the level's NW corner** (s58-t17). At the E corner, where `height_pieces` puts it, the CATCH sends the marble screen-up and the goal is drawn under the level.
- **`night.json`'s round folders are absolute paths into the worktree that ran them**, so they go stale once the worktree is removed (s58-t25).

## The course corpus

*Moved word for word from `allostatik/knowledge/environment.md` in s61 (the fifth build).*

- **The course corpus lives at `~/Claude/Projects/traxgen-corpus/`** — `buildable_courses.json` (820 codes) + `raw/*.course` (808 files), harvested 2026-08-18 from murmelbahn: `POST /api/buildable` with a maximal sets inventory enumerates its cached corpus; `/api/course/{code}/raw` fetches bytes. Outside the repo by locked decision (`decisions.md` 2026-08-18); refetchable; the sandbox egress proxy cannot reach murmelbahn.fly.dev, so harvesting runs from this Mac. The corpus holds 14 GUIDs with more than one saved version; dedupe by GUID when per-course counts matter (s52-t16). Since s57-t4 the parser reads 700 v3-v5 and 31 v7 courses; the v2 files are refused. s58-t10's count: 808 files, 700 v3-v5, 31 v7 and 77 v2; 25 duplicate files of 14 courses; `FLW4TMLP5V` in it is traxgen's own upload.
