# s57-t19 — campaign scripts adopt emulator.session() and the main-menu wait (plan item 16)

**Status:** DONE

**In one paragraph:** No campaign script sleeps a fixed `SETTLE_SECONDS` any more. Each one now relaunches the app and waits until the main menu is recognised before its first render, through one shared helper, `start_campaign`. The helper reads the app version once and writes it, and the menu wait's numbers, into the campaign's sidecar. If the menu never comes, the campaign renders nothing and its sidecar says why. `run_sweep_queue` gains `--fresh`: one `emulator.session()` around every sweep, so a stopped queue leaves the phone's evidence behind. Sweeps never boot or kill an emulator. Old sidecars still resume. No render was run.

## Open (written before the work)

- **Goal:** The campaign scripts stop resetting the app with `reset_to_main_menu()` plus a fixed `SETTLE_SECONDS` sleep and use `emulator.session()` and `wait_for_main_menu` like `render_course --fresh`, logging each run's menu arrival and recording `app_version` in their sidecars.
- **Scope:** scripts/run_sweep_queue.py,scripts/probe_plate_membership.py,scripts/probe_half_hole.py,scripts/probe_plate_boundary.py,scripts/probe_share_link.py,scripts/sweep_goal_rotation.py,scripts/sweep_starter_rotation.py,scripts/sweep_parity_model.py,scripts/sweep_side_hex_rot.py,tests/test_run_sweep_queue.py,tests/test_probe_plate_membership.py,tests/test_probe_half_hole.py,tests/test_probe_plate_boundary.py,tests/test_sweep_goal_rotation.py,tests/test_sweep_starter_rotation.py,tests/test_sweep_parity_model.py
- **Budget:** 3 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* no `SETTLE_SECONDS` sleep left in the scoped scripts; each campaign's reset goes through `wait_for_main_menu` (bounded, refuses an unreadable or wrong screen); each sidecar row carries the menu arrival and `app_version`; old sidecars still resume; tests with the existing fakes cover the new reset path and a menu-wait failure mid-campaign.
  3. *Miss cases:* a campaign that now boots its own emulator inside a queue that already holds one (`run_sweep_queue` runs several); a resume path broken for sidecars written before this change; a fixed sleep moved rather than removed; `probe_finish_frames.py` or `preflight.py` changed (out of scope: they already wait for the menu or do not reset).
  4. *Reads:* plan item 16, D072, D084, D085, `scripts/emulator.py` (`session()`), `traxgen/android.py` (`wait_for_main_menu`, `read_app_version`), `scripts/render_course.py` as the model, each campaign's tests.
  5. *Check:* `grep -n SETTLE_SECONDS` over the scoped scripts shows no sleep, the tests for the new path and for resuming an old sidecar pass, and the full suite is green.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** All scoped scripts were read; three campaigns slept or reset by hand, the rest assumed the app sat at its menu. One helper replaced both habits. The queue's own reset and sleep went, because each sweep now owns its start. Tests run the real `reset_to_main_menu` and `read_app_version` against `FakeAdb`, so the wait's own logic is what they check.
- **What changed:**
  - `scripts/sweep_starter_rotation.py`: new `start_campaign(ctx, meta, frame_dir)` and `menu_arrival_record`. It records `app_version` (or `app_version_error`), appends to `menu_arrivals`, or sets `menu_wait_error` and returns False. A timed-out wait's last frame goes to the campaign's output folder. Its own main calls it before rendering.
  - `scripts/sweep_goal_rotation.py`, `scripts/probe_plate_membership.py`: call it before the render loop; a failed wait is `aborted = "harness"` and no cell renders. Membership's `SETTLE_SECONDS` sleep and its `reset_before_render` key are gone.
  - `scripts/sweep_parity_model.py`: calls it; a failed wait returns 1 with `HARNESS_SUSPECT`, as its control abort already did.
  - `scripts/probe_plate_boundary.py`, `scripts/probe_half_hole.py`: the bare leading reset became `start_campaign`; its result goes into the sidecar. `render_arm` passes `on_menu`, so every per-arm wait (`reset_first`) lands in `Arm.menu_arrivals`, retries included.
  - `scripts/run_sweep_queue.py`: no reset, no sleep, no `time`. New `--fresh` wraps the whole queue in one `emulator.session()`. A stop raises `QueueStopped` inside the session so D089's evidence capture fires, then is caught, so exit code and summary are unchanged. `session_fn` is the test seam.
  - `scripts/probe_share_link.py` (s41-t4 one-off, already in a session): its `record.json` now carries `app_version` and each menu arrival.
  - `scripts/sweep_side_hex_rot.py`: unchanged. It is dead: `generate_minimal()` has no rail since M5.b-fix, so it dies with `IndexError` at `base.rail_construction_data[0]` before reaching the device (checked with `--no-render`). It never slept, so nothing to remove.
  - Tests: `tests/test_run_sweep_queue.py` (reset/sleep seams removed; new tests for a mid-queue menu-wait stop, an automation error inside a sweep, `--fresh` as one session, evidence on a stop, a failed boot); `tests/test_sweep_goal_rotation.py` (main on a real menu wait: version and arrival recorded; a wait that fails renders nothing and is a harness abort with its frame kept; `--resume` from a pre-s57-t12 sidecar with `validity` and `reset_before_render`); `tests/test_sweep_starter_rotation.py` (`start_campaign`: success, a splash then the menu, a menu that never comes, an unreadable version; a guard that no campaign sleeps `SETTLE_SECONDS`); `tests/test_probe_plate_boundary.py` (per-arm arrivals across a retry).
- **Evidence:**
  - `s57-t19: in scope -- 12 files changed since open commit fa08c12, all declared`
  - Full suite, junit: 1868 tests, 0 failures, 0 errors, 61 skipped (1807 passed, 95.7 s).
  - `grep -n SETTLE_SECONDS` over the scoped scripts: history notes in comments and one docstring only, no import, no sleep.
  - ruff clean on every touched file.
- **Decisions made inside the task:**
  - The queue owns the emulator; a sweep owns the app. With `--fresh` the queue is the run (one cold boot for all sweeps, D072); without it the queue runs on someone else's emulator and leaves it up. A sweep never boots or kills anything, and always relaunches the app and waits for the menu before its first render.
  - The individual sweeps and probes got no `--fresh` of their own. They are historical one-offs (s20-s28 campaigns), and the queue is the only unattended runner; YAGNI.
  - A failed menu wait stops the campaign before any render, as a harness abort, rather than letting `render_course` tap an unknown screen.
  - Under `--fresh`, a queue stop is raised inside the session on purpose, so the phone's log is saved for exactly the runs worth explaining.
  - `start_campaign` lives in `sweep_starter_rotation.py` because the task's scope did not reach `scripts/emulator.py`, its proper home. Every campaign family already imports from it or from `probe_plate_boundary`.
  - `menu_arrival_record` duplicates `render_course.py`'s private `_arrival_record` (same shape); `render_course.py` was out of scope.
- **For the record:**
  - `plan.md` item 16: campaigns adopted the menu wait and record `MenuArrival` and `app_version` (s57-t19); the queue adopted `session()` via `--fresh`. Left in item 16: `render_course`'s JSON sidecar; campaigns on `by_link=True`; `tests/test_graph.py` importing from `scripts/`; moving `start_campaign` (and `render_course.py`'s `_arrival_record`) into `scripts/emulator.py`.
  - `android.py`'s comment above `SETTLE_SECONDS` says campaign scripts still sleep it. They no longer do; nothing in the scoped scripts imports it. The constant and its comment are now stale (android.py was out of scope).
  - `environment.md` Gotchas: "standalone scripts must do the same (`reset_to_main_menu()` + `SETTLE_SECONDS`)" is stale; the reset alone waits for the menu. `workflow.md` Working notes: "Campaign scripts still carry their own reset-plus-`SETTLE_SECONDS`; they adopt the session in plan item 16" is now done for the queue.
  - `scripts/sweep_side_hex_rot.py` is dead code (crashes on the no-rail `generate_minimal()`); a candidate for removal in a cleanup session.
- **Friction:** None in the routine. One harness note: the worktree guard refused a `pytest` command that used a shell variable for the junit path, so paths were spelled out.
- **Next:** Fold into item 16 at the close. The first live `run_sweep_queue --fresh` would be the live proof; nothing queues one today.
