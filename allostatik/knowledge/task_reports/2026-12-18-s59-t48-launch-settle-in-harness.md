# s59-t48 — the harness waits for the post-boot settings change before launching (on a branch for Colby's yes)

**Status:** DONE (on branch `s59-t48`; it merges only on Colby's yes)

**In one paragraph:** After a cold boot, `scripts.emulator.session()` now waits until the emulator's own post-boot overlay change has landed before it hands the phone to its caller. That is the change that relaunches GraviTrax and makes it close itself (cause A1) when the app starts first. The wait is s59-t35's probe condition, moved into `scripts/emulator.py` as `wait_for_launch_settle`, so the probe and the harness share one copy. Every session prints a `launch_settle` line beside its other PASS lines. A wait that reaches its 120 s bound prints `WARN` and the run goes on, as every run did before. The probe's control arm turns the wait off by name. Nothing ran live. The first live proof is the first render or night after the merge, which should show a `PASS launch_settle` line.

## Open (written before the work)

- **Goal:** Build, on branch `s59-t48`, the fix s59-t35's probe showed holds (today relaunched 1/5, settled 0/5, every boot as the rule predicts): after a cold boot, `scripts.emulator.session()` waits until the emulator's post-boot asset-path configuration change (`Config changes=` with bit 0x80000000, after its `cmd overlay enable-exclusive` requests) has happened, bounded at 120 s, before yielding, so no caller launches GraviTrax ahead of it. Move the settle wait from `scripts/probe_launch_settle.py` into `scripts/emulator.py` so the probe and the harness share it. It merges only on Colby's yes.
- **Scope:** `scripts/emulator.py`, `tests/test_emulator.py`, `tests/test_emulator_session.py`, `scripts/probe_launch_settle.py`, `tests/test_probe_launch_settle.py`, `README.md`
- **Budget:** 75 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* move the settle into `scripts/emulator.py`; `session()` calls it after the boot checks and records its seconds and outcome (settled / timed out) for the caller's record; the probe's 'settled' arm uses the shared function and its 'today' arm skips it explicitly; tests with a fake adb log for: settled after the change, change before the first poll, timeout at the bound (the boot still proceeds and says so).
  2. *True after:* a session after a cold boot never yields before the change or the bound; the settle's seconds appear in what `session()` reports; the probe's dry run is unchanged; s59-t35's saved-log tests still pass.
  3. *Miss cases:* a fixed sleep instead of the log condition; a timeout that fails the boot (it must proceed, as the probe did); the probe and the harness keeping two copies.
  4. *Reads:* s59-t35's report and `allostatik/knowledge/docs/s59-launch-settle.md`; the probe run's output (`screenshots/launch_settle/20261218-132938/`); `scripts/emulator.py` `session`.
  5. *Check:* affected tests pass with `-n 1`; the probe's `--dry-run` output quoted unchanged.

## Close

- **What happened:**
  1. Read the probe, its tests, the doc and the live run (`screenshots/launch_settle/20261218-132938/probe.json`: settled boots waited 2.7 to 5.3 s in 3 to 5 polls, none timed out; today relaunched 1 of 5, settled 0 of 5).
  2. Moved the wait and the log reading it needs (`LogLine`, `parse_log`, `settle_line`, `SettleWait`, the settle constants) from `scripts/probe_launch_settle.py` into `scripts/emulator.py`. The wait now takes an `AdbContext` and reads `logcat -d -s adbd:I ActivityTaskManager:I` through it, the same command the live probe ran. The probe imports all of it; nothing is left in two places.
  3. `session()` gained `settle_fn` (default `wait_for_launch_settle`; `None` skips it) and `on_settle` (receives the `SettleWait`). The wait runs after the device checks and inside the teardown's `try`, before the `yield`. It prints `SettleWait.line()` on `out`.
  4. The probe's `run_boot` now hands the session `settle_fn=None` in the today arm and the probe's own `settle_fn` (with `--settle-timeout`) in the settled arm, and reads the outcome back through `on_settle`.
  5. Tests: the probe's two wait tests moved to `tests/test_emulator.py` and became six, on real lines from today's live boot 2. `tests/test_emulator_session.py` gained the settle in its ordering record and four tests. The probe's arm tests now drive the real `session()` with a fake boot, kill and adb, so a misnamed keyword between the two files would fail them.
  6. Seeded seven mutants, each caught and each restored byte-identical (sha256 before and after): no wait at all (9 tests fail); the wait outside the teardown `try` (2); a timeout that raises (3); a fixed 3 s wait instead of the log (7); any asset-path change, ignoring the overlay requests (7); a failed read that aborts the wait (3); the today arm also waiting (2).
- **What changed:** `scripts/emulator.py`, `scripts/probe_launch_settle.py`, `tests/test_emulator.py`, `tests/test_emulator_session.py`, `tests/test_probe_launch_settle.py`, this report. `README.md` is unchanged.
- **Evidence:**
  - `s59-t48: in scope -- 5 files changed since open commit 3ea3c93, all declared`
  - `scripts.affected_tests --base 3ea3c93` listed 26 files; `pytest -n 1 -q` on all 26: `899 passed in 237.51s`. No test spent real time in the wait: the five slowest are `test_deliver` and `test_render_finish` tests, none of them a settle test.
  - After the last cleanup, the three settle files: `82 passed in 1.19s`; the probe's two whole-evidence-file tests ran, not skipped.
  - `ruff check` on the five files: `All checks passed!`
  - Probe dry run, `--per-arm 5 --dry-run --out <scratch>`, byte-identical before and after the change. Its first line: `plan: 10 cold boots, 5 per arm, in this order: today settled settled today today settled settled today today settled`.
  - What `session()` now prints after the boot's checks: `PASS launch_settle        measured: asset-path change after the overlay requests, seen at 4.1s (5 polls, 0 reads failed)`, or at the bound `WARN launch_settle        measured: no asset-path change after the overlay requests in 120.0s (121 polls, 0 reads failed); launching anyway`.
- **Decisions made inside the task:**
  - The outcome reaches callers through an `on_settle` callback, the shape of `render_course`'s `on_menu`, so `session()` still yields the `AdbContext` and no caller changes.
  - One parameter, `settle_fn`, is both the test seam and the opt-out: `None` skips the wait. Only the probe's control arm passes it.
  - The wait sits inside the teardown's `try`. Before the `yield` but outside the `try`, a Ctrl-C during a wait of up to two minutes would have left the emulator running (a mutant showed it). An error in the wait saves device evidence, as a failed body does.
  - A timeout prints `WARN`, a new word beside `PASS` and `FAIL`, because it does not fail the boot. A grep of `scripts/` and `traxgen/` found nothing that parses those lines.
  - A read that raises `OSError` (the Mac cannot start adb) counts as a failed read, as `save_device_evidence` treats it. The probe's version caught only adb errors.
  - The settle's read timeout stays 30 s, the probe's live value, even though a hung read can carry the wait past 120 s.
  - `scripts.emulator boot` (the bare CLI) does not wait. The brief named `session()`, and every render path goes through it.
  - `README.md` is unchanged. It names the boot only as "cold boot, app to its main menu, ...", which stays true.
- **For the record:**
  - Harness: every `session()` now waits for the emulator's post-boot asset-path change before its body runs (bounded at 120 s, `WARN` and go on at the bound). It needs Colby's yes to merge. After the merge, A1 should stop appearing in dead-boot causes (inferred from s59-t35's rule, not measured). A night's evidence files would show it.
  - The settle outcome is printed only. `render_course`'s sidecar, `deliver`'s `played.json` and `night.json` do not record it yet. Each could pass `on_settle` to `session()` (a follow-up task, outside this scope).
  - s59-t35's suggested `environment.md` gotcha still stands: the emulator runs its own adb commands after boot (overlays, auto-rotate, `logcat -G 2M`), racing the harness's first launch.
- **Friction:**
  - The affected-test run with one worker took about 4 minutes (899 tests), and the agent shell moved it to the background after 3. Mutants had to wait for it, because they edit files the suite imports.
  - `uv run --directory <worktree>` built a fresh `.venv` in the worktree on first use (known, gitignored).
- **Next:** Colby's yes to merge `s59-t48`. Then the next `--fresh` render or night is the live proof: its output should carry a `PASS launch_settle` line a few seconds after the boot's checks.
