# scripts/emulator.py
"""Boot and kill the render AVD -- the two ends of a working session.

    uv run python -m scripts.emulator boot   # session open, only if this session will render
    uv run python -m scripts.emulator kill   # session close, first step

Session scope is a locked decision (`decisions.md`, 2026-08-26): cold at open,
dead at close, nothing per-campaign. What per-session cycling does *not* buy is
recorded there rather than implied -- it does nothing about drift *within* a
session, which is what running `scripts/preflight.py` before every campaign is
for.

Four things here were each paid for by a failure:

1. **The boot wait is bounded and never suppresses stderr.** Observations #25
   is an unbounded `until` loop with `2>/dev/null` wrapped around a bare `adb`:
   "command not found" went to /dev/null and the loop spun forever, presenting
   as a hang with no output. A timeout here exits non-zero and prints the last
   thing adb actually said.

2. **Teardown asks the emulator to quit, then confirms the process died.**
   `adb emu kill` rather than signalling `qemu-system` directly, because a
   direct kill can strand the AVD's lock file and make the *next* boot fail as
   something unrelated.

3. **An interrupted boot kills what it launched.** The emulator is spawned in
   its own session and outlives this process by design, so a wait abandoned
   partway leaves a 2 GB orphan that is neither cold nor known-good -- and it
   quietly breaks the `bad color buffer`-starts-at-0 invariant that makes a
   nonzero count later in the session unambiguous. `finally` alone does not
   survive SIGTERM (#32 rule (d), learned when an interrupted mutation battery
   stranded a mutation on disk), so the guard is the three layers that battery
   ended up with: the normal path, signal handlers, and an `atexit` backstop.

4. **A session does not hand over the phone until the emulator's own setup
   has landed** (s59-t48). A few seconds after boot the emulator turns on its
   Pixel 6 overlays over adb, and Android relaunches every activity alive at
   that moment; GraviTrax, relaunched, closes itself (cause A1). `session()`
   waits for that change in the phone's log before its body launches anything
   (`wait_for_launch_settle`, `allostatik/knowledge/docs/s59-launch-settle.md`).

**Scope, stated rather than implied.** `boot` confirms the *device* -- attached,
booted, zero graphics errors -- by running preflight's first three checks. It
deliberately does not run the last two. Right after a cold boot the phone
launcher is in front rather than GraviTrax, and a geometry reading taken
against the launcher measures the launcher (`environment.md`, Gotchas). Those
two are campaign-time checks; run the whole of `scripts/preflight.py` before
each campaign.
"""

from __future__ import annotations

import argparse
import atexit
import os
import re
import signal
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import BinaryIO

from scripts.boot_cause import evidence_header, why_block
from scripts.chime import chime
from scripts.preflight import (
    DEFAULT_EMULATOR_LOG,
    Check,
    check_app_version,
    check_boot_complete,
    check_device_attached,
    check_graphics_errors,
    check_renderer,
)
from traxgen.android import (
    DEFAULT_ANDROID_HOME,
    DEFAULT_PACKAGE,
    DEFAULT_SCREENSHOT_DIR,
    EMULATOR_SERIAL,
    EMULATOR_SERIAL_PATTERN,
    AdbCommandFailedError,
    AdbContext,
    AdbNotFoundError,
    AndroidAutomationError,
    MenuArrival,
    _run_adb,
    _run_adb_binary,
    read_app_version,
    reset_to_main_menu,
    resolve_context,
)

DEFAULT_AVD = "traxgen_m6c"

# What `-gpu` is passed as. Until s36 no `-gpu` flag was passed at all, so the
# renderer came from the AVD's `config.ini` -- an environment term every
# campaign silently inherited and no file recorded, and the one that turned out
# to be software (plan #19). Named here so a boot's renderer is a property of
# this file rather than of a config nobody reads.
DEFAULT_GPU_MODE = "host"

# The process name `pgrep` matches (not the command line, s59-t36). The emulator
# process is `qemu-system-aarch64` on this Mac, shown as `qemu-system-aar`; the
# prefix is used so an SDK update that renames the suffix does not silently turn
# the teardown confirmation into "nothing was running".
QEMU_PATTERN = "qemu-system"

BOOT_TIMEOUT = 300.0
BOOT_POLL_INTERVAL = 2.0
KILL_TIMEOUT = 60.0
KILL_POLL_INTERVAL = 1.0

# Where a failed run leaves the phone's own account of the failure (plan #20).
# Under the gitignored `screenshots/`, not in `/tmp` beside the emulator's log:
# #20's next step after a failure is a Mac restart, and a restart empties `/tmp`.
DEFAULT_EVIDENCE_DIR = DEFAULT_SCREENSHOT_DIR / "device_evidence"

# What a failed run saves, in this order. The wait comes first because one of
# s37's three failures was the adb connection resetting (`device still
# authorizing`), and a phone asked at that moment refuses both reads. Memory
# comes before the log because memory is the reading that keeps moving.
# `logcat -d` dumps and exits -- without `-d` it streams until the timeout and
# saves nothing -- and `-b all` takes in the `events` buffer, where the system
# writes `am_kill` and `am_proc_died` when it kills an app.
EVIDENCE_COMMANDS: tuple[tuple[str, ...], ...] = (
    ("wait-for-device",),
    ("shell", "dumpsys", "meminfo"),
    ("logcat", "-d", "-b", "all"),
)
EVIDENCE_TIMEOUT = 30.0


class EmulatorLifecycleError(Exception):
    """A boot or kill failed in a way worth naming rather than swallowing."""


class EmulatorNotFoundError(EmulatorLifecycleError):
    """The emulator binary is not where ANDROID_HOME says it is."""


class BootTimeoutError(EmulatorLifecycleError):
    """`sys.boot_completed` never reached 1 inside the bound."""


class AlreadyRunningError(EmulatorLifecycleError):
    """An emulator is already up, and a cold boot means nothing is."""


def resolve_emulator_binary(android_home: Path | None = None) -> Path:
    """Locate the emulator binary the way `android.resolve_context` locates adb.

    `$ANDROID_HOME` is not exported in a default shell, so a command written as
    `$ANDROID_HOME/emulator/emulator` expands to `/emulator/emulator` -- and
    because the documented invocation redirects into a log, it fails *silently*
    while appearing to background successfully (`environment.md`, Gotchas).
    """
    home = android_home or Path(os.environ.get("ANDROID_HOME", DEFAULT_ANDROID_HOME))
    binary = home / "emulator" / "emulator"
    if not binary.is_file():
        raise EmulatorNotFoundError(
            f"emulator not found at {binary}. Set ANDROID_HOME or pass android_home."
        )
    return binary


def running_emulator_pids(*, run: Callable[..., object] = subprocess.run) -> tuple[str, ...]:
    """PIDs of running `qemu-system*` processes.

    `pgrep` exits 1 when nothing matches, which is the expected case at open and
    the success case at close -- so a non-zero exit here is data, not an error.
    It matches the process name (`qemu-system-aar` on this Mac), never the command
    line: with `-f`, a shell whose command text merely mentioned qemu-system read
    as a running emulator and killed a night's round (s59-t36).
    """
    result = run(["pgrep", QEMU_PATTERN], capture_output=True, text=True, check=False)
    return tuple(pid for pid in result.stdout.split() if pid.strip())


def spawn_emulator(
    binary: Path,
    avd: str,
    log_path: Path,
    *,
    gpu_mode: str = DEFAULT_GPU_MODE,
    serial: str = EMULATOR_SERIAL,
    popen: Callable[..., object] = subprocess.Popen,
) -> object:
    """Launch the AVD cold and detached, with its log truncated.

    `-port` comes from the serial the harness pins (#67): `emulator-5554` is
    the AVD on console port 5554. Left to choose, the emulator takes the next
    free port, and the pinned serial would then name nothing -- or another
    emulator. With the port fixed, a taken port fails the boot loudly instead.

    Truncating the log is what makes preflight's "zero graphics errors *since
    boot*" an honest sentence rather than a count over every session this
    machine has ever run.

    `start_new_session=True` puts the emulator in its own process group, so a
    Ctrl-C in this terminal does not reach it. That is deliberate rather than
    tidy: teardown here goes through `adb emu kill`, and an implicit SIGINT
    arriving first is exactly the direct signal that can strand the AVD lock.
    """
    with log_path.open("wb") as log:
        return popen(
            [
                str(binary), "-avd", avd, "-no-snapshot-load", "-gpu", gpu_mode,
                "-port", _console_port(serial),
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )


def _console_port(serial: str) -> str:
    match = EMULATOR_SERIAL_PATTERN.fullmatch(serial)
    if match is None:
        raise ValueError(f"not an emulator serial: {serial!r}")
    return match.group(1)


def wait_for_boot(
    ctx: AdbContext,
    *,
    timeout: float = BOOT_TIMEOUT,
    interval: float = BOOT_POLL_INTERVAL,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> float:
    """Poll `sys.boot_completed` until it reads 1. Return the elapsed seconds.

    Bounded, and the last thing adb actually said is carried into the timeout
    message rather than discarded. Observations #25 is the version of this loop
    that had neither property.
    """
    start = clock()
    last = "adb was never reached"
    while True:
        try:
            value = _run_adb(ctx, "shell", "getprop", "sys.boot_completed").strip()
        except AdbCommandFailedError as exc:
            last = (exc.stderr or "").strip() or f"adb exited {exc.returncode}"
        else:
            if value == "1":
                return clock() - start
            last = f"sys.boot_completed={value!r}"
        elapsed = clock() - start
        if elapsed >= timeout:
            raise BootTimeoutError(
                f"sys.boot_completed did not reach 1 within {timeout:.0f}s "
                f"({elapsed:.1f}s elapsed); last: {last}"
            )
        sleep(interval)


@dataclass
class TeardownGuard:
    """Run `teardown` exactly once, unless it is disarmed first.

    Idempotence is the point, not an optimisation: three layers fire this and
    two of them can fire in the same process, so without it a single interrupt
    would tear down twice and report two contradictory outcomes.
    """

    teardown: Callable[[], None]
    spent: bool = False

    def fire(self) -> bool:
        """Run the teardown unless it already ran or was disarmed."""
        if self.spent:
            return False
        self.spent = True
        self.teardown()
        return True

    def disarm(self) -> None:
        """The guarded thing succeeded -- leave the emulator up."""
        self.spent = True


@contextmanager
def guarded(
    teardown: Callable[[], None],
    *,
    set_handler: Callable[..., object] = signal.signal,
    get_handler: Callable[[int], object] = signal.getsignal,
    register_atexit: Callable[..., object] = atexit.register,
    unregister_atexit: Callable[..., object] = atexit.unregister,
    resignal: Callable[[int], None] = signal.raise_signal,
) -> Iterator[TeardownGuard]:
    """Wire a `TeardownGuard` to all three exit paths for the duration of the block.

    Each layer covers what the one before it cannot:

    * the ``finally`` covers every ordinary exit that is not an explicit
      ``disarm()`` -- an exception, a Ctrl-C Python turned into
      ``KeyboardInterrupt``, or a plain early ``return``;
    * the signal handlers cover **SIGTERM**, which never becomes an exception at
      all -- no ``finally`` in this process would ever run;
    * ``atexit`` covers an interpreter shutdown neither of the above observed.

    The handlers are why this is a context manager rather than a ``try/finally``:
    they must be installed around the block and the *previous* handler restored
    afterwards, not assumed to have been the default. After firing, the handler
    restores the previous disposition and re-raises the same signal, so the
    process still dies of what it was sent rather than exiting 0.
    """
    guard = TeardownGuard(teardown)
    previous: dict[int, object] = {}

    def handler(signum: int, _frame: object) -> None:
        guard.fire()
        set_handler(signum, previous.get(signum, signal.SIG_DFL))
        resignal(signum)

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            previous[sig] = get_handler(sig)
            set_handler(sig, handler)
        except ValueError:
            # Not the main thread. Two layers instead of three, rather than a crash.
            previous.pop(sig, None)

    register_atexit(guard.fire)
    try:
        yield guard
    finally:
        # Commit-or-rollback, not try/except: leaving this block *without* having
        # disarmed is a teardown, whatever the exit route. An earlier version
        # fired only on an exception, which made `disarm()` decorative -- a
        # normal exit tore nothing down either way -- and would have leaked the
        # emulator on any early `return` a later refactor added. The mutation
        # battery found that; no test did, because both paths looked identical.
        guard.fire()
        for sig, prev in previous.items():
            set_handler(sig, prev)
        unregister_atexit(guard.fire)


@dataclass(frozen=True, slots=True)
class KillOutcome:
    """What the teardown asked for and what it then measured."""

    requested: bool
    died: bool
    elapsed: float
    survivors: tuple[str, ...]
    detail: str

    def line(self) -> str:
        status = "PASS" if self.died else "FAIL"
        if not self.requested:
            measured = self.detail
        elif self.died:
            measured = f"{self.detail}; process gone after {self.elapsed:.1f}s"
        else:
            measured = f"{self.detail}; survivors {' '.join(self.survivors)}"
        return f"{status} {'emulator_down':<20} measured: {measured}"


def kill_emulator(
    ctx: AdbContext,
    *,
    timeout: float = KILL_TIMEOUT,
    interval: float = KILL_POLL_INTERVAL,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    run: Callable[..., object] = subprocess.run,
) -> KillOutcome:
    """Ask the emulator to quit, then confirm `qemu-system` is actually gone.

    A failed `adb emu kill` is reported and then *waited out* rather than
    raised: the command failing and the emulator staying up are different
    claims, and only `pgrep` can settle the second one.
    """
    start = clock()
    if not running_emulator_pids(run=run):
        return KillOutcome(False, True, 0.0, (), "no qemu-system process was running")

    detail = "adb emu kill accepted"
    try:
        _run_adb(ctx, "emu", "kill")
    except AdbCommandFailedError as exc:
        said = (exc.stderr or "").strip()[:120] or f"exit {exc.returncode}"
        detail = f"adb emu kill failed ({said}); waited on pgrep anyway"

    while True:
        survivors = running_emulator_pids(run=run)
        elapsed = clock() - start
        if not survivors:
            return KillOutcome(True, True, elapsed, (), detail)
        if elapsed >= timeout:
            return KillOutcome(
                True, False, elapsed, survivors, f"{detail}; still up after {timeout:.0f}s"
            )
        sleep(interval)


def boot(
    *,
    avd: str = DEFAULT_AVD,
    android_home: Path | None = None,
    log_path: Path = DEFAULT_EMULATOR_LOG,
    package: str = DEFAULT_PACKAGE,
    timeout: float = BOOT_TIMEOUT,
    interval: float = BOOT_POLL_INTERVAL,
    gpu_mode: str = DEFAULT_GPU_MODE,
    ctx: AdbContext | None = None,
    out: Callable[[str], None] = print,
    popen: Callable[..., object] = subprocess.Popen,
    run: Callable[..., object] = subprocess.run,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> list[Check]:
    """Cold-boot the AVD, time it, and confirm the device is up.

    Returns preflight's three device-level checks. The elapsed boot time is
    printed because `decisions.md` declares the cold-boot cost at ~2 minutes and
    says outright it has never been measured on this AVD -- if it is much
    cheaper, per-campaign cycling deserves the second look that row names.
    """
    binary = resolve_emulator_binary(android_home)
    # A real default, overridable per call site -- the same shape as `AdbContext`'s
    # own seams, so the whole flow runs offline without patching resolution.
    ctx = ctx or resolve_context(android_home=android_home, package=package)

    already = running_emulator_pids(run=run)
    if already:
        raise AlreadyRunningError(
            f"qemu-system already running (pid {' '.join(already)}), and a cold boot means "
            "nothing is. Run `kill` first, or leave the existing one if it is this session's."
        )

    out(f"booting {avd} cold with -gpu {gpu_mode}; log -> {log_path}")
    spawn_emulator(binary, avd, log_path, gpu_mode=gpu_mode, serial=ctx.serial, popen=popen)

    def teardown() -> None:
        out("interrupted before boot completed -- tearing down what was launched")
        out(kill_emulator(ctx, clock=clock, sleep=sleep, run=run).line())

    with guarded(teardown) as guard:
        elapsed = wait_for_boot(ctx, timeout=timeout, interval=interval, clock=clock, sleep=sleep)
        guard.disarm()

    out(f"boot_completed in {elapsed:.1f}s")
    checks = [
        check_device_attached(ctx),
        check_boot_complete(ctx),
        # The one that would have stopped s35 on its first attempt instead of
        # its fifth: a software renderer is a dead session, not a slow one.
        check_renderer(ctx),
        check_graphics_errors(log_path),
        # Device-level like the three above -- `dumpsys package` answers with
        # the launcher in front -- and the one that turns a silent Play Store
        # update into a refused session rather than a voided campaign (s33).
        check_app_version(ctx),
    ]
    for check in checks:
        out(check.line())
    passed = all(check.ok for check in checks)
    out("boot: " + ("device checks passed" if passed else "DEVICE CHECKS FAILED"))
    out(
        "preflight's app_in_foreground and screencap_geometry are campaign-time checks "
        "(the launcher is in front on a cold boot) -- run scripts/preflight.py before each campaign"
    )
    return checks


def _new_evidence_file(directory: Path, stem: str) -> tuple[Path, BinaryIO]:
    """Create `stem.txt`, or `stem-2.txt` and on: two failures in one second keep both (s38-t4)."""
    attempt = 1
    while True:
        path = directory / (f"{stem}.txt" if attempt == 1 else f"{stem}-{attempt}.txt")
        try:
            return path, path.open("xb")
        except FileExistsError:
            attempt += 1


def emulator_started_at(*, run: Callable[..., object] = subprocess.run) -> datetime | None:
    """When the running `qemu-system` process started, by the Mac's process table: the
    boot's start, since `session` boots cold. None unless exactly one is running and
    `ps` answers. Read on the Mac, so a phone that no longer answers adb still names
    its boot (s59-t31's first gap)."""
    try:
        pids = running_emulator_pids(run=run)
        if len(pids) != 1:
            return None
        result = run(["ps", "-o", "lstart=", "-p", pids[0]], capture_output=True, text=True,
                     check=False, timeout=10, env={**os.environ, "LC_ALL": "C"})
        return datetime.strptime(" ".join(result.stdout.split()), "%a %b %d %H:%M:%S %Y")
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        return None


def save_device_evidence(
    ctx: AdbContext,
    directory: Path = DEFAULT_EVIDENCE_DIR,
    *,
    reason: str,
    error: BaseException | None = None,
    now: Callable[[], datetime] = datetime.now,
    timeout: float = EVIDENCE_TIMEOUT,
    boot_started: Callable[[], datetime | None] | None = None,
) -> Path:
    """Write the phone's memory report and log to one file, before a teardown wipes both.

    A command that fails is written into its own section and the next one still
    runs: a phone that cannot fork a shell, or an adb connection still resetting,
    is part of the answer #20 is asking for, not a reason to keep nothing. The
    file is written section by section, so a capture cut short keeps what it had
    already read. Bytes throughout, because a phone's log is not promised to be
    valid UTF-8.

    Under `why:` the header names the boot's start (`boot_started`, by default
    `emulator_started_at`) and keeps `error`'s fields one per line, its type, notes
    and, for an adb error, the command, return code and stderr (s59-t33;
    `boot_cause.evidence_header` writes them and `boot_cause.read_evidence` reads them).
    """
    stamp = now()
    boot = (boot_started or emulator_started_at)()
    directory.mkdir(parents=True, exist_ok=True)
    path, file = _new_evidence_file(directory, f"{stamp:%Y%m%d-%H%M%S}")
    with file:
        file.write(f"device evidence, {stamp:%Y-%m-%d %H:%M:%S}\n".encode())
        file.write((why_block(reason) + evidence_header(boot, error)).encode())
        for args in EVIDENCE_COMMANDS:
            try:
                body = _run_adb_binary(ctx, *args, timeout=timeout) or b"(no output)\n"
            except (AdbCommandFailedError, OSError) as exc:
                # OSError is the Mac's side: starting `adb` at all can fail on a
                # host this short of memory (s37 measured ~60 MB free).
                body = f"FAILED: {exc}\n".encode()
            file.write(f"\n===== adb {' '.join(args)} =====\n".encode())
            file.write(body)
            file.flush()
    return path


# --- The launch settle (s59-t35, s59-t48) -------------------------------------
#
# After `sys.boot_completed` the emulator itself enables its Pixel 6 overlays
# over adb (`cmd overlay enable-exclusive ... emulation.pixel_6`). Android then
# changes the global configuration's asset paths (`Config changes=80000000`)
# and relaunches every activity alive at that moment. GraviTrax's manifest does
# not cover that change, and relaunched, the app closes itself (cause A1). A
# launch after the change is safe: 29 of 29 saved boots, and live on 2026-12-18
# no settled boot relaunched (0 of 5) against 1 of 5 launched as before
# (`allostatik/knowledge/docs/s59-launch-settle.md`).

# Only the two tags the condition needs, so a poll stays small at the moment the
# phone is busiest. The full dump is the one evidence files hold.
SETTLE_LOG_ARGS = ("logcat", "-d", "-s", "adbd:I", "ActivityTaskManager:I")
SETTLE_READ_TIMEOUT = 30.0
SETTLE_INTERVAL = 1.0
# The slowest change on record came 68 s after the boot checks (20261124-064416).
SETTLE_TIMEOUT = 120.0
OVERLAY_REQUEST = "cmd overlay enable-exclusive"
ASSETS_PATHS = 0x80000000  # ActivityInfo.CONFIG_ASSETS_PATHS

_LOG_LINE = re.compile(r"^(\d\d-\d\d \d\d:\d\d:\d\d\.\d{3})\s+(\d+)\s+\d+\s+[VDIWEF]\s+(.*)$")
_CONFIG = re.compile(r"ActivityTaskManager: Config changes=([0-9a-f]+) ")


@dataclass(frozen=True, slots=True)
class LogLine:
    index: int  # line number in the dump; the dump's order, not the phone's clock
    stamp: str  # "MM-DD HH:MM:SS.mmm"
    pid: int
    text: str


def parse_log(text: str) -> list[LogLine]:
    """The logcat lines of `text`, in dump order; an evidence file's other lines are skipped."""
    lines = []
    for index, raw in enumerate(text.splitlines(), 1):
        if match := _LOG_LINE.match(raw):
            lines.append(LogLine(index, match.group(1), int(match.group(2)), match.group(3)))
    return lines


def _is_assets_change(line: LogLine) -> bool:
    match = _CONFIG.search(line.text)
    return match is not None and bool(int(match.group(1), 16) & ASSETS_PATHS)


def settle_line(lines: list[LogLine]) -> LogLine | None:
    """The asset-path change after the emulator's first overlay request, or None.

    The first request, not the last: in 3 of 52 saved boots the change landed
    between requests.
    """
    request = next((line for line in lines if OVERLAY_REQUEST in line.text), None)
    if request is None:
        return None
    return next((ln for ln in lines if ln.index > request.index and _is_assets_change(ln)), None)


@dataclass(frozen=True, slots=True)
class SettleWait:
    """How long the launch settle waited, and whether it saw the change or reached its bound."""

    seconds: float
    timed_out: bool
    polls: int
    read_failures: int

    def line(self) -> str:
        counts = f"{self.polls} polls, {self.read_failures} reads failed"
        if self.timed_out:
            return (
                f"WARN {'launch_settle':<20} measured: no asset-path change after the overlay "
                f"requests in {self.seconds:.1f}s ({counts}); launching anyway"
            )
        return (
            f"PASS {'launch_settle':<20} measured: asset-path change after the overlay "
            f"requests, seen at {self.seconds:.1f}s ({counts})"
        )


def wait_for_launch_settle(
    ctx: AdbContext,
    *,
    timeout: float = SETTLE_TIMEOUT,
    interval: float = SETTLE_INTERVAL,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> SettleWait:
    """Poll the phone's log until the asset-path change follows the emulator's overlay requests.

    Bounded, and the bound is returned rather than raised: the launch goes
    ahead either way, as it did before this wait existed, and the outcome says
    which. A read that fails (a phone too busy to answer, or a Mac that cannot
    start adb) counts as not settled yet.
    """
    start = clock()
    polls = failures = 0
    while True:
        polls += 1
        try:
            raw = _run_adb_binary(ctx, *SETTLE_LOG_ARGS, timeout=SETTLE_READ_TIMEOUT)
        except (AdbCommandFailedError, OSError):
            failures += 1
            raw = b""
        if settle_line(parse_log(raw.decode("utf-8", "replace"))) is not None:
            return SettleWait(clock() - start, False, polls, failures)
        if clock() - start >= timeout:
            return SettleWait(clock() - start, True, polls, failures)
        sleep(interval)


@contextmanager
def session(
    *,
    avd: str = DEFAULT_AVD,
    android_home: Path | None = None,
    log_path: Path = DEFAULT_EMULATOR_LOG,
    package: str = DEFAULT_PACKAGE,
    ctx: AdbContext | None = None,
    out: Callable[[str], None] = print,
    boot_fn: Callable[..., list[Check]] = boot,
    kill_fn: Callable[..., KillOutcome] = kill_emulator,
    evidence_dir: Path = DEFAULT_EVIDENCE_DIR,
    evidence_fn: Callable[..., Path] = save_device_evidence,
    settle_fn: Callable[[AdbContext], SettleWait] | None = wait_for_launch_settle,
    on_settle: Callable[[SettleWait], None] | None = None,
) -> Iterator[AdbContext]:
    """A cold emulator for exactly the duration of the block.

    Three guarantees, each of which a fixed habit failed to give this project:

    * **It starts from nothing.** Whatever is running is killed first -- and
      `kill_emulator` on nothing running is a pass, so this is idempotent. The
      2026-09-06 render ran on an emulator up for a day and met one
      `bad color buffer`; the next morning's diagnosis ran on the same one.
    * **It always comes down.** The teardown is in `finally`: a clean run, an
      exception, a harness refusal and a Ctrl-C all leave no `qemu-system`
      behind. Nothing inside the block can opt out.
    * **It refuses rather than guesses.** A pre-kill that leaves survivors, or
      a boot whose device checks fail, raises before the body runs -- a run on
      a half-dead emulator is the thing every guard in `android.py` exists to
      catch after the fact, and this catches it before.

    And a failure leaves the phone's own account behind. When the device checks
    fail or the body raises, `evidence_fn` saves the phone's memory report and
    log to `evidence_dir` *before* the teardown kill, because the kill wipes
    both. s37's three failed renders each left one line of text, and nothing
    could say whether the phone ran out of memory, killed the app or reset adb
    (plan #20). A clean run saves nothing, and neither does a Ctrl-C, which is
    someone stopping the run rather than a failure to explain. A capture that
    fails is reported, and never stands between the run and its teardown or
    its own error.

    And the body gets a settled phone (s59-t48). After the device checks,
    `settle_fn` waits until the emulator's post-boot overlay change has landed,
    so the body's first launch is not relaunched by it (cause A1). Its outcome
    is printed on `out` as a `launch_settle` line and handed to `on_settle` for
    the caller's record. A wait that reaches its bound prints `WARN` and the
    body runs anyway, as every run did before the wait existed. The wait sits
    inside the teardown's `try`, so a Ctrl-C during it still kills the
    emulator. `settle_fn=None` skips it; the launch-settle probe's control arm
    is the one caller that should.

    The unit is the *run* -- one CLI render, one campaign -- not the arm.
    Cold boot plus app launch is ~75s against a ~25s render, so per-arm cycling
    would quadruple a campaign; per run it is the ~4% `decisions.md` measured.
    `render_course.py --fresh` is the first caller; campaigns adopt it with the
    harness extraction rather than by a fourth copy of the loop.
    """
    ctx = ctx or resolve_context(android_home=android_home, package=package)

    def keep_evidence(reason: str, error: BaseException | None = None) -> None:
        # Broad on purpose: whatever goes wrong in here, the kill still runs and
        # the caller still sees the run's own error rather than this one.
        try:
            path = evidence_fn(ctx, evidence_dir, reason=reason, error=error)
        except Exception as exc:
            out(f"device evidence NOT saved: {type(exc).__name__}: {exc}")
        else:
            out(f"device evidence saved: {path}")

    before = kill_fn(ctx)
    out(before.line())
    if not before.died:
        raise EmulatorLifecycleError(
            f"refusing to boot over a running emulator: {before.detail}; "
            f"survivors {' '.join(before.survivors)}"
        )
    checks = boot_fn(
        avd=avd, android_home=android_home, log_path=log_path, package=package, ctx=ctx, out=out
    )
    failed = [check.name for check in checks if not check.ok]
    if failed:
        lines = [check.line() for check in checks if not check.ok]
        keep_evidence("\n  ".join([f"device checks failed after cold boot: {failed}", *lines]))
        after = kill_fn(ctx)
        out(after.line())
        raise EmulatorLifecycleError(f"device checks failed after cold boot: {failed}")
    try:
        if settle_fn is not None:
            settle = settle_fn(ctx)
            out(settle.line())
            if on_settle is not None:
                on_settle(settle)
        yield ctx
    except Exception as exc:
        # `Exception`, not `BaseException`: a Ctrl-C goes straight to the kill.
        notes = getattr(exc, "__notes__", ())
        keep_evidence("\n  ".join([f"{type(exc).__name__}: {exc}", *notes]), exc)
        raise
    finally:
        after = kill_fn(ctx)
        out(after.line())
        if not after.died:
            out(f"WARNING: emulator survived teardown: {after.detail}")


# --- Campaign start (plan item 16) -------------------------------------------
#
# Every campaign used to reset the app and then sleep `SETTLE_SECONDS` (35s)
# before its first tap, or reset and throw the wait's numbers away. The sleep
# was a guess, too short after a cold boot (s32), and blind to a wrong screen.
# `reset_to_main_menu` has waited for the main menu itself since s32 (D072), so
# the sleep was only ever extra time. This is the one start every campaign in
# the sweep and probe families shares, beside `session()`.


def menu_arrival_record(arrival: MenuArrival) -> dict[str, object]:
    """A menu arrival as plain JSON values, with the line stderr printed.

    One shape for every sidecar writer, `render_course.py` included, so one
    reader fits them all.
    """
    return {
        "elapsed": arrival.elapsed,
        "polls": arrival.polls,
        "distance": arrival.distance,
        "unreadable": list(arrival.unreadable),
        "line": arrival.line(),
    }


def start_campaign(ctx: AdbContext, meta: dict, frame_dir: Path) -> bool:
    """Read the app version once, then relaunch the app and wait for its main menu.

    Writes into `meta`, which the caller writes as its sidecar:

    * `app_version`, and `app_version_error` when the reading is None. A failed
      read is recorded, never raised: the campaign can still run, and the
      sidecar says why the version is missing.
    * `menu_arrivals`, the wait's `MenuArrival` appended as a record.
    * `menu_wait_error` when the wait fails, with any notes the error carries.

    Returns False when the wait failed. The caller then renders nothing: a run
    that never reached the main menu taps on whatever screen it found (D072).
    A wait that times out leaves its last frame in `frame_dir`.
    """
    try:
        version = read_app_version(ctx)
    except Exception as exc:  # the sidecar must survive a device that does not answer
        meta["app_version"] = None
        meta["app_version_error"] = f"{type(exc).__name__}: {exc}"
    else:
        meta["app_version"] = version
        if version is None:
            meta["app_version_error"] = "dumpsys package carried no versionName"
    print("relaunching the app and waiting for the main menu...", file=sys.stderr)
    try:
        arrival = reset_to_main_menu(ctx, timeout_frame_dir=frame_dir)
    except AndroidAutomationError as exc:
        notes = list(getattr(exc, "__notes__", ()))
        meta["menu_wait_error"] = "; ".join([f"{type(exc).__name__}: {exc}", *notes])
        print(f"main-menu wait FAILED: {meta['menu_wait_error']}", file=sys.stderr)
        return False
    print(arrival.line(), file=sys.stderr)
    meta.setdefault("menu_arrivals", []).append(menu_arrival_record(arrival))
    return True


def main(argv: list[str] | None = None, *, chime_fn: Callable[..., str] = chime) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    boot_parser = sub.add_parser("boot", help="cold-boot the AVD and confirm the device is up")
    boot_parser.add_argument("--avd", default=DEFAULT_AVD)
    boot_parser.add_argument("--log", type=Path, default=DEFAULT_EMULATOR_LOG)
    boot_parser.add_argument("--package", default=DEFAULT_PACKAGE)
    boot_parser.add_argument("--timeout", type=float, default=BOOT_TIMEOUT)
    boot_parser.add_argument(
        "--gpu",
        default=DEFAULT_GPU_MODE,
        help="emulator -gpu mode (host, swiftshader_indirect, angle_indirect, auto...)",
    )

    kill_parser = sub.add_parser("kill", help="ask the AVD to quit and confirm the process died")
    kill_parser.add_argument("--package", default=DEFAULT_PACKAGE)
    kill_parser.add_argument("--timeout", type=float, default=KILL_TIMEOUT)

    for subparser in (boot_parser, kill_parser):
        subparser.add_argument(
            "--no-sound",
            action="store_true",
            help="suppress the completion chime (for queues and unattended runs)",
        )

    args = parser.parse_args(argv)
    status = _dispatch(args)
    chime_fn(status == 0, enabled=not args.no_sound)
    return status


def _dispatch(args: argparse.Namespace) -> int:
    """Run the chosen subcommand. Returns a process exit code."""
    try:
        if args.command == "boot":
            checks = boot(
                avd=args.avd,
                log_path=args.log,
                package=args.package,
                timeout=args.timeout,
                gpu_mode=args.gpu,
            )
            return 0 if all(check.ok for check in checks) else 1
        outcome = kill_emulator(resolve_context(package=args.package), timeout=args.timeout)
        print(outcome.line())
        return 0 if outcome.died else 1
    except (EmulatorLifecycleError, AdbNotFoundError) as exc:
        print(f"FAIL {type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
