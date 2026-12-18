"""Drive the GraviTrax Android app via adb to render a course from a share code.

The flow this module automates was mapped manually during the M6.c session
(2026-04-25). The tap coordinates assume the AVD `traxgen_m6c` is running
at its default 2400x1080 landscape resolution. Coordinates may need to be
re-measured if the device profile changes.

Path: traxgen/traxgen/android.py
"""

from __future__ import annotations

import hashlib
import io
import os
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Any, NamedTuple

if TYPE_CHECKING:  # trail.py imports this module, so only for the types
    from traxgen.domain import Course
    from traxgen.trail import TrailReading

# --- Configuration ---------------------------------------------------------

DEFAULT_ANDROID_HOME = Path.home() / "Library" / "Android" / "sdk"
DEFAULT_PACKAGE = "com.ravensburger.gravitrax"
# The serial every adb call names. adb with no `-s` picks whatever single
# device is attached, and on 2026-11-01 that was Colby's USB phone (#67), so
# the harness never runs unpinned. `scripts.emulator` boots the AVD on the
# matching console port, which is what makes this name the AVD it booted.
EMULATOR_SERIAL = "emulator-5554"
EMULATOR_SERIAL_PATTERN = re.compile(r"emulator-(\d+)")
# The app version the harness is calibrated against: the main-menu signature,
# the refused-screen set, the 40-50s splash timing and the DoD render were all
# measured on it (2026-09-06/07, s32), and it was the first version ever written
# down -- four months into the measured runs, so which version the earlier
# campaigns rendered on is not recorded anywhere. `scripts/preflight.py` fails
# when the installed `versionName` differs, because the AVD is a Play Store
# image with auto-update on and a silent update would invalidate every
# signature above while `adb devices` still said `device`. Bumping this is a
# deliberate act: archive the new APK splits beside the 2.8 ones
# (`knowledge/environment.md`), re-measure the signatures, then change it.
MEASURED_APP_VERSION = "2.8"
# Repo-relative: `screenshots/` at the repo root, gitignored. The previous value pointed at a
# `~/Desktop/Hub` checkout deleted in July 2026 and was silently recreated by every render.
DEFAULT_SCREENSHOT_DIR = Path(__file__).resolve().parent.parent / "screenshots"

# Tap coordinates in 2400x1080 device space. Mapped manually; document any
# changes in docs/refs/android-automation.md.
COORDS = {
    "share_code_hex": (265, 970),
    "load_track_now": (1450, 800),
    "code_input_field": (1200, 630),
    "ime_ok": (2270, 305),
    "load_track_button": (1200, 800),
    "loaded_track_hex": (1200, 540),
    "back_save_icon": (180, 60),
    "dont_save": (950, 800),
    "trash_icon": (1530, 280),
    "delete_confirm": (1200, 800),
}

# Wait durations (seconds). Tuned during M6.c manual mapping (2026-04-25) against a
# warm emulator.
#
# Bumped 2026-08-07 after the goal-rotation sweep's positive control failed: on a
# cold-booted AVD the fullscreen extract-mode IME had not finished laying out when
# `ime_ok` fired, so the share code was never submitted and every later step ran
# against a keyboard -- the play-button oracle sampled key pixels and returned
# 'inactive'. The tap coordinate was verified correct against the uiautomator bounds
# ([2216,252][2384,378] contains (2270,305)), so this is a timing failure, not a
# geometry one.
#
# These are still fixed sleeps and they still assert nothing: too short is flaky,
# too long is slow, and the right value moves with machine load.
#
# s58-t12 (plan item 3) replaced two of them with polls. The share link now waits
# until the confirm dialog is on screen (`open_share_link`), and the course load
# waits until the editor stops changing (`load_course`). The ones left are not
# waits for a screen anyone has measured:
# - `after_load` waits for the main menu to show the loaded track in its centre
#   hex. The menu animates, so "stopped changing" cannot say when that happened,
#   and no frame of that screen exists to build a signature from.
# - `after_tap` paces one input event from the next, on every tap in the module.
# - `after_text` and the typed route's taps wait on the IME, which `uiautomator`
#   can see (`wait_for_node`); not wired yet, see `load_course`.
# - `after_back` and `after_delete` wait on cleanup's dialogs, unmeasured (#25).
WAITS = {
    "after_tap": 0.8,
    "after_text": 1.5,
    "after_load": 4.0,
    "after_back": 1.0,
    "after_delete": 1.5,
}

# How long `input text` gets. The blanket 10s default cost three render runs in
# a row. The screenshot from 2026-09-14 settled why: nine of the share code's
# ten characters were already in the field when the command was killed, so
# injection was running at roughly a character a second and had simply not
# finished. That rate is a property of a slow device -- this AVD renders in
# software -- not of anything here, so the bound is set generously rather than
# tuned to the measurement. The asymmetry is the argument: overshooting costs a
# slower failure, undershooting costs the entire run, which it did three times.
TEXT_ENTRY_TIMEOUT = 60.0

# How long the Unity app needs after a force-stop-and-relaunch before it will
# drive. Measured during the 2026-08-10 queue work; a cold splash needs real
# time and 8s was demonstrably not enough (2026-08-07).
#
# Defined in `scripts/run_sweep_queue.py` from 2026-08-10, and imported from
# there by `scripts/probe_plate_membership.py` as of ba41b2f (s21, 2026-08-21).
# That put a fact about the *app* inside a script, and left the library-level
# `reset_first` below unable to reach it without traxgen importing from scripts
# -- the dependency arrow backwards. Moved here 2026-08-23 (s23); both scripts
# now import it from the library.
#
# 2026-09-07 (s32): SUPERSEDED on the reset path. On a cold boot of app 2.8 the
# splash cleared between 40s and 50s after launch -- measured, one frame every
# 10s -- so 35s put every tap of a render onto the splash and the *later* taps
# onto the main menu at coordinates meant for other screens, which is how a
# render ends on the build tutorial (the 2026-08-25 refused screen, and again
# 2026-09-06). `reset_to_main_menu` now waits for the menu to be *recognised*
# (`wait_for_main_menu` below) instead of sleeping a number. The constant stays
# because the campaign scripts still sleep it after their own reset; those
# sleeps are now redundant and retire with the harness extraction.
SETTLE_SECONDS = 35.0

# Ceiling and cadence for `wait_for_main_menu`. 90s is twice the slowest
# arrival measured (50s, cold boot, app 2.8); 2s polls cost one screencap each.
MENU_WAIT_TIMEOUT = 90.0
MENU_WAIT_INTERVAL = 2.0

# How many screencaps in a row with no frame in them -- zero bytes, or bytes
# that are not a PNG -- `wait_for_main_menu` takes before it calls the device
# dead. Declared, not measured (s37, plan item 17(d)). The first version
# counted every unreadable frame, and its first live run refuted it: three
# truncated frames in a row (polls 5-7, 336-1,116 KB each), which is a device
# sending most of an image, not one that stopped answering. Truncated frames
# are skipped and counted with no run limit; the wait's own ceiling bounds them.
MENU_WAIT_MAX_NO_FRAME_RUN = 3

# Where a timed-out main-menu wait leaves the last frame it read, unless the
# caller names a folder (`render_course` passes its own screenshot folder). In
# s49-t3 four waits timed out 124 to 127 from the menu and no frame of that
# screen was kept, so nobody could look at it (plan item 18).
MENU_TIMEOUT_FRAME_DIR = DEFAULT_SCREENSHOT_DIR / "menu_wait_timeout"


# --- Exceptions ------------------------------------------------------------

class AndroidAutomationError(Exception):
    """Base for every failure mode of the android automation module."""


class AdbNotFoundError(AndroidAutomationError):
    """ANDROID_HOME doesnt point to a valid SDK with adb."""


class AdbCommandFailedError(AndroidAutomationError):
    """An adb invocation returned non-zero or otherwise failed."""

    def __init__(self, cmd: list[str], returncode: int, stderr: str) -> None:
        self.cmd = cmd
        self.returncode = returncode
        self.stderr = stderr
        super().__init__(
            f"adb failed (rc={returncode}): {' '.join(cmd)}\n  stderr: {stderr[:200]}"
        )


class NotAnEmulatorError(AndroidAutomationError):
    """A context was asked to drive a serial that is not an emulator's."""

    def __init__(self, serial: str) -> None:
        self.serial = serial
        super().__init__(
            f"refusing to drive {serial!r}: the harness taps and deletes, so it "
            "only drives an emulator (`emulator-<port>`). Unset ANDROID_SERIAL "
            "or point it at the emulator."
        )


class EmulatorNotReadyError(AndroidAutomationError):
    """The emulator is not running, not visible to adb, or not booted."""


# Public name, imported by callers and tests; renaming to *Error would break them.
class UiConditionTimeout(AndroidAutomationError):  # noqa: N818
    """A polled UI condition did not become true within its timeout."""


class OracleFrameError(AndroidAutomationError):
    """The screencap does not look like a rendered course, so it wasn't classified."""


class FrameUnreadableError(AndroidAutomationError):
    """A screencap did not come back as a whole PNG.

    Three shapes: zero bytes, bytes that are not a PNG at all, and a PNG cut
    off before its IEND chunk. `adb exec-out screencap` exits 0 in all three,
    so without this guard the first thing to notice is Pillow, thirty lines
    into a decode (s35, twice). Until s37 they were read as one finding, the
    device stopped answering. The first two still mean no frame arrived; the
    third does not -- s37 caught three in a row carrying 336-1,116 KB each,
    a frame that started and was cut off. `truncated` keeps that difference
    readable by code, not only in the message.

    Deliberately NOT the frame equivalent of `dump_ui` returning None.
    `uiautomator dump` fails *while a view animates*, which is exactly when a
    poller runs, so None there means "not ready yet". `screencap` has no such
    state: it returns a frame or it fails. Tolerating a gap here would be worse
    than useless, because `wait_until` skips the predicate on a None sample --
    so the frame before the gap and the frame after it would count as
    consecutive, stitching a quiet streak across an interval nobody observed.

    That argument binds waits whose predicate compares *successive* frames.
    `wait_for_main_menu` asks a per-frame question -- is this the menu? -- and
    a frame that never arrived cannot answer yes, so it catches this error and
    counts the poll as a missed look (s37, plan item 17(d)), stopping only on
    `MENU_WAIT_MAX_NO_FRAME_RUN` screencaps in a row with no frame in them.
    Everything else still raises it at once.
    """

    def __init__(self, message: str, *, truncated: bool) -> None:
        super().__init__(message)
        self.truncated = truncated  # a PNG began arriving and was cut off


class WrongForegroundAppError(AndroidAutomationError):
    """A different app is in front, so taps would land on it.

    Deliberately neither subclasses the other: they are siblings under
    `AndroidAutomationError`, so one `except` still catches both, but neither
    can be caught *as* the other. "The launcher is
    up" and "adb exited 0 saying nothing I could parse" are different findings
    that send a human looking in different places.

    Note the third case is a different class again: if adb itself fails, exits
    non-zero, or times out, `_run_adb` raises `AdbCommandFailedError` and
    neither of these is reached.
    """

    def __init__(self, *, expected: str, found: str) -> None:
        self.expected = expected
        self.found = found
        super().__init__(
            f"{found!r} is in the foreground, not {expected!r}. Taps would land on "
            "the wrong app and the oracle would sample it. Launch the app (or pass "
            "reset_first=True) before rendering."
        )


class RefusedScreenError(AndroidAutomationError):
    """The captured frame matches a screen known not to be a render.

    A sibling of `OracleFrameError` rather than a subclass, for the same reason
    `WrongForegroundAppError` and `ForegroundUnreadableError` are siblings: the
    two send a human to different places. Near-white means the app was still
    loading and the fix is time. This means the app was showing a *finished*
    screen that is not the course -- the tap sequence went somewhere else -- and
    the fix is the tap, or a retry.

    Carries `distance` because that number is the calibration data for
    `REFUSED_SCREEN_DISTANCE`. Swallowing it is what would leave the threshold
    permanently declared, the same argument as `FrameStability.differences`.
    """

    def __init__(self, *, screen: str, distance: float, threshold: float, path: Path) -> None:
        self.screen = screen
        self.distance = distance
        self.threshold = threshold
        self.path = path
        super().__init__(
            f"{path.name} matches the refused screen {screen!r} "
            f"(distance {distance:.3f} <= {threshold}); refusing to classify it as a "
            "render. The share code was not loaded -- the flow ended somewhere else."
        )


class ForegroundUnreadableError(AndroidAutomationError):
    """adb answered, but nothing in the dump named a foreground package."""

    def __init__(self, dump: str) -> None:
        self.dump = dump
        excerpt = dump.strip()[:200] or "<empty>"
        super().__init__(
            "could not read the foreground package from `dumpsys window`; refusing "
            f"to proceed blind. Output was:\n  {excerpt}"
        )


# --- adb wrapper -----------------------------------------------------------

@dataclass(frozen=True)
class AdbContext:
    """Resolved paths and configuration for adb invocations.

    `runner` and `sleep` are the seams that make the automation flow testable
    without an emulator. Both default to the real thing (`subprocess.run`,
    `time.sleep`), and tests pass fakes -- one that records the argv the code
    actually built, one that costs no elapsed time. Same shape as the injected
    callables in `scripts/run_sweep_queue.py`: a real default, overridable per
    call site, so production behaviour is unchanged by the seam existing.

    `sleep` is injectable for a concrete reason, not symmetry. The flow spends
    22.5s of fixed `WAITS` per render on the default path, 15.3s with
    `cleanup=False`; with only `runner` faked, the offline tests in
    tests/test_android_foreground.py took 63s against a 12s suite. A slow
    offline test is one that stops being run.
    """

    adb_path: Path
    package: str = DEFAULT_PACKAGE
    # Every adb call carries `-s serial`. Validated at construction so no
    # context, real or fake, can exist pointed at a phone (#67).
    serial: str = EMULATOR_SERIAL
    runner: Callable[..., subprocess.CompletedProcess[Any]] = field(
        default=subprocess.run, repr=False, compare=False
    )
    sleep: Callable[[float], None] = field(
        default=time.sleep, repr=False, compare=False
    )
    # The clock the bounded waits read their deadlines from. Injected beside
    # `sleep` for the same reason and as the same pair: a test that swallows
    # sleeps against a *real* clock turns a 90s ceiling into 90s of busy
    # polling (found the day `wait_for_main_menu` landed, s32). A fake clock
    # whose `sleep` advances it makes the ceiling deterministic and instant.
    clock: Callable[[], float] = field(
        default=time.monotonic, repr=False, compare=False
    )

    def __post_init__(self) -> None:
        if not EMULATOR_SERIAL_PATTERN.fullmatch(self.serial):
            raise NotAnEmulatorError(self.serial)


def resolve_context(
    android_home: Path | None = None,
    package: str = DEFAULT_PACKAGE,
    serial: str | None = None,
) -> AdbContext:
    """Locate adb and pin the device: `serial`, else ANDROID_SERIAL, else the default emulator."""
    home = android_home or Path(os.environ.get("ANDROID_HOME", DEFAULT_ANDROID_HOME))
    adb = home / "platform-tools" / "adb"
    if not adb.is_file():
        raise AdbNotFoundError(
            f"adb not found at {adb}. Set ANDROID_HOME or pass android_home."
        )
    serial = serial or os.environ.get("ANDROID_SERIAL") or EMULATOR_SERIAL
    return AdbContext(adb_path=adb, package=package, serial=serial)


def _run_adb(ctx: AdbContext, *args: str, timeout: float = 10.0) -> str:
    """Run an adb command and return stdout. Raise on non-zero exit."""
    cmd = [str(ctx.adb_path), "-s", ctx.serial, *args]
    try:
        result = ctx.runner(
            cmd, capture_output=True, text=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired as exc:
        raise AdbCommandFailedError(cmd=cmd, returncode=-1, stderr=f"timeout: {exc}") from exc
    if result.returncode != 0:
        raise AdbCommandFailedError(
            cmd=cmd, returncode=result.returncode, stderr=result.stderr
        )
    return result.stdout


def _run_adb_binary(ctx: AdbContext, *args: str, timeout: float = 30.0) -> bytes:
    """Run an adb command that produces binary output."""
    cmd = [str(ctx.adb_path), "-s", ctx.serial, *args]
    try:
        result = ctx.runner(
            cmd, capture_output=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired as exc:
        raise AdbCommandFailedError(cmd=cmd, returncode=-1, stderr=f"timeout: {exc}") from exc
    if result.returncode != 0:
        raise AdbCommandFailedError(
            cmd=cmd,
            returncode=result.returncode,
            stderr=result.stderr.decode("utf-8", errors="replace"),
        )
    return result.stdout


def device_state(devices_out: str, serial: str) -> str | None:
    """The state `adb devices` lists for `serial` (`device`, `offline`, ...), or None."""
    for line in devices_out.splitlines():
        parts = line.split("\t")
        if len(parts) == 2 and parts[0] == serial:
            return parts[1].strip()
    return None


def assert_emulator_ready(ctx: AdbContext) -> None:
    """Verify an emulator is connected and booted.

    Scope, stated because misreading it cost a run. This checks the *emulator*
    and says nothing about what is in front of it: a booted device with the app
    closed passes here. That is what `assert_app_in_foreground` is for, and on
    2026-08-21 the gap between the two produced a confident wrong verdict off a
    screenshot of the Android launcher (observations #17).
    """
    devices_out = _run_adb(ctx, "devices")
    if device_state(devices_out, ctx.serial) != "device":
        raise EmulatorNotReadyError(
            f"{ctx.serial} is not attached. adb devices output:\n{devices_out}"
        )
    boot = _run_adb(ctx, "shell", "getprop", "sys.boot_completed").strip()
    if boot != "1":
        raise EmulatorNotReadyError(
            f"emulator not booted (sys.boot_completed={boot!r})"
        )


# --- Primitives ------------------------------------------------------------

def tap(ctx: AdbContext, coord_name_or_xy: str | tuple[int, int]) -> None:
    """Tap a named coordinate or a literal (x, y) tuple."""
    if isinstance(coord_name_or_xy, str):
        if coord_name_or_xy not in COORDS:
            raise ValueError(f"unknown coord name: {coord_name_or_xy}")
        x, y = COORDS[coord_name_or_xy]
    else:
        x, y = coord_name_or_xy
    _run_adb(ctx, "shell", "input", "tap", str(x), str(y))
    ctx.sleep(WAITS["after_tap"])


def type_text(
    ctx: AdbContext, text: str, *, timeout: float = TEXT_ENTRY_TIMEOUT
) -> None:
    """Inject text via the native IME.

    Carries its own timeout rather than the module-wide default for cheap
    commands: injection happens a character at a time and is visibly slow on
    this device, so a bound that fits `input tap` does not fit this. See
    `TEXT_ENTRY_TIMEOUT` for what was measured.
    """
    _run_adb(ctx, "shell", "input", "text", text, timeout=timeout)
    ctx.sleep(WAITS["after_text"])


# A PNG opens with this signature and closes with an IEND chunk. Both ends are
# checked because the capture has broken at both: `adb exec-out screencap` exits
# 0 with an empty buffer on a dying device, and it also returns a PNG cut off
# mid-stream, whose header Pillow accepts before raising `image file is
# truncated` well below this layer (s35). A header check alone misses the second.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PNG_TRAILER = b"\x00\x00\x00\x00IEND\xaeB\x60\x82"


def _require_png(raw: bytes | None, *, what: str) -> bytes:
    """Return `raw` unchanged if it is a whole PNG; otherwise raise.

    The message carries what was measured -- how many bytes arrived and which
    end failed -- so a reader can tell "the device answered with nothing" from
    "the device stopped answering part-way through".
    """
    if not raw:
        raise FrameUnreadableError(f"{what}: screencap returned 0 bytes", truncated=False)
    if not raw.startswith(PNG_MAGIC):
        raise FrameUnreadableError(
            f"{what}: screencap returned {len(raw)} bytes that are not a PNG "
            f"(first 8 bytes: {raw[:8]!r})",
            truncated=False,
        )
    if not raw.endswith(PNG_TRAILER):
        raise FrameUnreadableError(
            f"{what}: screencap returned a truncated PNG -- {len(raw)} bytes, no IEND chunk",
            truncated=True,
        )
    return raw


def capture_png(ctx: AdbContext, *, what: str = "screencap") -> bytes:
    """One screencap, verified whole before it is returned.

    Every live capture in this module goes through here. Injected `sample_fn`
    seams deliberately do not: a fake's bytes are the test's business, a real
    device's bytes are this guard's.
    """
    return _require_png(_run_adb_binary(ctx, "exec-out", "screencap", "-p"), what=what)


def screencap(ctx: AdbContext, dest: Path) -> Path:
    """Capture a screenshot to dest."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(capture_png(ctx, what=f"screencap -> {dest}"))
    return dest


def force_stop(ctx: AdbContext) -> None:
    """Force-stop the GraviTrax app."""
    _run_adb(ctx, "shell", "am", "force-stop", ctx.package)


def launch(ctx: AdbContext) -> None:
    """Launch the GraviTrax app via monkey."""
    _run_adb(
        ctx, "shell", "monkey", "-p", ctx.package,
        "-c", "android.intent.category.LAUNCHER", "1",
    )


# --- Foreground guard ------------------------------------------------------
#
# `render_course()` opens with a blind coordinate tap. On 2026-08-21 it ran
# against a booted emulator with GraviTrax closed: every tap landed on the
# Android launcher, and the oracle sampled dark wallpaper -- which sits in the
# same brightness range as a real render, so the near-white frame guard passed
# it and returned a confident `inactive`. The probe being served *predicted*
# its discriminating cells dark, so the harness produced a flawless-looking
# confirmation of the hypothesis under test (observations #17, third firing).
#
# WHAT THIS CAN AND CANNOT SEE. Captured on AVD `traxgen_m6c` (API 34) on
# 2026-08-23, ~3s after launch (splash) and again after a 30s settle (main
# menu), `dumpsys window` returned byte-identical text. Both captures are
# committed -- tests/fixtures/dumpsys_window_gravitrax_t3s.txt and
# _t33s.txt -- and their identity is asserted by a test, so this is evidence
# rather than a recollection.
#
# So this answers "is the app in front" and cannot answer "which screen is
# showing"; the Unity surface is opaque here exactly as it is to uiautomator.
# The launcher failure is closed. The splash failure (2026-08-07) is not.
# Note it is NOT closed by plan.md's sequenced item 3 either: that item wires
# in `wait_for_node`, which is uiautomator-only and therefore blind to this
# same surface. Per plan.md's triggered review on the two Unity-surface waits,
# a pixel-stability predicate is the only route -- `wait_until` accepts an
# arbitrary dump_fn, so the polling primitive fits; the uiautomator predicate
# does not.

_FOREGROUND_PATTERNS = (
    re.compile(r"mCurrentFocus=Window\{\S+\s+\S+\s+([A-Za-z0-9_.]+)/"),
    re.compile(r"mFocusedApp=ActivityRecord\{\S+\s+\S+\s+([A-Za-z0-9_.]+)/"),
)


def parse_foreground_package(dumpsys_window_output: str) -> str | None:
    """Read the foreground package out of `dumpsys window`, or None if it can't be.

    Tries `mCurrentFocus` first and falls back to `mFocusedApp`, because
    `mCurrentFocus=null` occurs legitimately between windows while
    `mFocusedApp` still names the app. A `mCurrentFocus` naming a system window
    with no package (`StatusBar`) also falls through, by the same rule.

    None means "nothing here named a package" -- deliberately distinct from
    naming the wrong one. Callers must not treat it as an app identity.
    """
    for pattern in _FOREGROUND_PATTERNS:
        match = pattern.search(dumpsys_window_output)
        if match:
            return match.group(1)
    return None


_VERSION_NAME = re.compile(r"^\s*versionName=(\S+)", re.MULTILINE)


def parse_app_version(dumpsys_package_output: str) -> str | None:
    """The `versionName=` value in a `dumpsys package <pkg>` dump, or None.

    None means the dump did not carry one -- the package is not installed, or
    adb answered with something else -- and is deliberately distinct from a
    version that differs. Callers must not treat it as "unknown but fine".
    """
    match = _VERSION_NAME.search(dumpsys_package_output)
    return match.group(1) if match else None


def read_app_version(ctx: AdbContext) -> str | None:
    """Ask the device which version of `ctx.package` is installed.

    `dumpsys package` works with the app closed and the launcher in front, so
    this is a device-level reading -- it belongs with the boot checks rather
    than the campaign-time ones (`scripts/emulator.py`).
    """
    return parse_app_version(_run_adb(ctx, "shell", "dumpsys", "package", ctx.package))


# `dumpsys SurfaceFlinger` prints one line naming the GL stack the compositor
# is actually using -- vendor, renderer, version. It answers with the launcher
# in front, so it is a device-level reading like the version check above.
_GLES_LINE = re.compile(r"^\s*GLES:\s*(.+)$", re.MULTILINE)


def parse_gles_renderer(dumpsys_surfaceflinger_output: str) -> str | None:
    """The `GLES:` line's value from a `dumpsys SurfaceFlinger` dump, or None.

    None means the dump did not carry one -- adb answered with something else --
    and is deliberately distinct from a renderer this project refuses. A reading
    that never happened must not be reported as a healthy one.
    """
    match = _GLES_LINE.search(dumpsys_surfaceflinger_output)
    return match.group(1).strip() if match else None


def read_gles_renderer(ctx: AdbContext) -> str | None:
    """Ask the device which GL stack is drawing. None if the dump didn't say.

    Filtered on-device like `_dump_foreground`: the unfiltered SurfaceFlinger
    dump is thousands of lines and one of them is wanted.

    The device is asked rather than the emulator log, which is where s35 read
    this. A log is not a reliable instrument for it: `/tmp/emulator.log` is
    truncated at every boot and gone entirely after a reboot, so the next
    session could not reproduce s35's own finding (s36). The device answers the
    same question and is always there.
    """
    return parse_gles_renderer(
        _run_adb(ctx, "shell", "dumpsys SurfaceFlinger | grep -i -m1 'GLES:'")
    )


def _dump_foreground(ctx: AdbContext) -> str:
    """Raw `dumpsys window` focus lines, filtered on-device to keep it small.

    `dumpsys activity activities` also names the package -- both were captured
    on the AVD (2026-08-23) and the activities capture is committed alongside.
    Either would work. `dumpsys window` was picked because its unfiltered output
    is the smaller of the two; that comparison was not measured, and the two
    committed captures are both post-grep, so they do not evidence it.
    """
    return _run_adb(
        ctx, "shell", "dumpsys window | grep -E 'mCurrentFocus|mFocusedApp'"
    )


def read_foreground_package(ctx: AdbContext) -> str | None:
    """Ask the device which package is in front. None if the dump didn't say."""
    return parse_foreground_package(_dump_foreground(ctx))


def assert_app_in_foreground(ctx: AdbContext) -> None:
    """Raise unless `ctx.package` is the foreground app.

    Both failure directions stop the run, because proceeding blind is the
    failure being guarded -- but they raise *different* exceptions, since
    "the launcher is up" and "adb would not say" send a human looking in
    different places.

    The dump is read exactly once and the unreadable error carries *that* text.
    Re-dumping to build the message would quote a different adb call than the
    one that failed, which is a report that can disagree with its own evidence.
    """
    dump = _dump_foreground(ctx)
    found = parse_foreground_package(dump)
    if found is None:
        raise ForegroundUnreadableError(dump)
    if found != ctx.package:
        raise WrongForegroundAppError(expected=ctx.package, found=found)


# --- UI state polling ------------------------------------------------------
#
# Generation-two synchronization for the steps that have something to poll.
# The Unity game surface is opaque to uiautomator; the native dialogs and IME
# are not. See docs/refs/ui-automation-synchronization.md.

class Bounds(NamedTuple):
    """A uiautomator node's pixel bounds in device space."""

    left: int
    top: int
    right: int
    bottom: int

    @property
    def center(self) -> tuple[int, int]:
        """Center point, suitable for passing straight to `tap`."""
        return ((self.left + self.right) // 2, (self.top + self.bottom) // 2)

    def contains(self, x: int, y: int) -> bool:
        """Whether a point falls inside these bounds."""
        return self.left <= x <= self.right and self.top <= y <= self.bottom


def parse_bounds(raw: str) -> Bounds:
    """Parse uiautomator's `[left,top][right,bottom]` bounds string."""
    try:
        first, second = raw.replace("]", "").split("[")[1:]
        left, top = (int(v) for v in first.split(","))
        right, bottom = (int(v) for v in second.split(","))
    except (ValueError, IndexError) as exc:
        raise ValueError(f"unparseable bounds: {raw!r}") from exc
    return Bounds(left, top, right, bottom)


def find_node(
    hierarchy: str, *, cls: str | None = None, text: str | None = None
) -> Bounds | None:
    """Return the bounds of the first node matching every given attribute, else None."""
    if cls is None and text is None:
        raise ValueError("find_node needs at least one of cls or text")
    try:
        root = ET.fromstring(hierarchy)
    except ET.ParseError:
        return None
    for node in root.iter("node"):
        if cls is not None and node.get("class") != cls:
            continue
        if text is not None and node.get("text") != text:
            continue
        raw = node.get("bounds")
        if raw:
            return parse_bounds(raw)
    return None


def dump_ui(ctx: AdbContext, *, remote_path: str = "/sdcard/window_dump.xml") -> str | None:
    """Return the current uiautomator hierarchy XML, or None if it can't be read.

    Returning None rather than raising is deliberate. `uiautomator dump` fails
    while a view is animating ("could not get idle state"), and to a poller
    that is "not ready yet", not an error. Raising here would reintroduce the
    flakiness polling exists to remove.
    """
    try:
        _run_adb(ctx, "shell", "uiautomator", "dump", remote_path, timeout=15.0)
        out = _run_adb(ctx, "shell", "cat", remote_path, timeout=15.0)
    except AdbCommandFailedError:
        return None
    return out if "<hierarchy" in out else None


def wait_until[Sample](
    dump_fn: Callable[[], Sample | None],
    predicate: Callable[[Sample], bool],
    *,
    timeout: float = 10.0,
    interval: float = 0.25,
    description: str = "condition",
    sleep_fn: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> None:
    """Poll `dump_fn` until `predicate` holds; raise `UiConditionTimeout` otherwise.

    A `dump_fn` returning None means "not readable yet" and never satisfies the
    predicate. `sleep_fn` and `clock` are injectable so the polling logic is
    testable without real elapsed time or an emulator.

    Generic over the sample type, and the generalisation is typing only -- the
    body is byte-for-byte what it was when the sample was always a uiautomator
    hierarchy string. `wait_for_stable_frame` polls frames rather than XML, and
    the alternative was a second copy of this deadline loop.

    Note for stateful predicates (`FrameStability` is one): the predicate is
    NOT called when `dump_fn` returns None, so a predicate that compares
    successive samples never learns that a sample was skipped. A caller whose
    samples cannot legitimately be None should refuse None at the source rather
    than rely on this loop to notice.
    """
    deadline = clock() + timeout
    polls = 0
    while True:
        polls += 1
        hierarchy = dump_fn()
        if hierarchy is not None and predicate(hierarchy):
            return
        if clock() >= deadline:
            raise UiConditionTimeout(
                f"timed out after {timeout:.1f}s ({polls} polls) waiting for {description}"
            )
        sleep_fn(interval)


def wait_for_node(
    ctx: AdbContext,
    *,
    cls: str | None = None,
    text: str | None = None,
    present: bool = True,
    timeout: float = 10.0,
    interval: float = 0.25,
) -> None:
    """Wait for a matching node to appear (present=True) or vanish (present=False).

    For present=False an unreadable dump keeps polling rather than counting as
    "gone" -- the conservative reading, since a failed dump is ambiguous.
    """
    goal = "appear" if present else "disappear"
    wait_until(
        lambda: dump_ui(ctx),
        lambda h: (find_node(h, cls=cls, text=text) is not None) is present,
        timeout=timeout,
        interval=interval,
        description=f"node(class={cls!r}, text={text!r}) to {goal}",
    )


# --- Pixel stability (the Unity-surface wait) ------------------------------
#
# `wait_for_node` reads `uiautomator`, and the Unity game surface is opaque to
# it -- the same blindness `assert_app_in_foreground` hit one layer up. So the
# two waits in front of that surface (`after_load`, `after_render_load`) cannot
# be polled by hierarchy, and pixels are the only channel left. On 2026-08-23
# the opening certified control was refused at white_frac 0.660 -- a loading
# screen the fixed sleep had expired into -- and `probe_plate_membership.py`
# has no resume path, so that cost the whole campaign.
#
# SCOPE, stated because the obvious reading is wrong: "the picture stopped
# moving" is NOT "the course has loaded". A splash screen is perfectly still.
# This answers a *necessary* condition, never a sufficient one, and it earns
# its place by composing with the two guards that already exist rather than by
# replacing either:
#
#   assert_app_in_foreground  -- is the right APPLICATION in front?   (s23)
#   frame_white_fraction      -- is this a near-white splash?         (2026-08-07)
#   FrameStability            -- has the surface stopped ANIMATING?   (here)
#
# Three axes, and what remains uncovered is the intersection none of them sees:
# a still, non-near-white screen owned by GraviTrax that is not the render.
# Named rather than left to look like coverage.
#
# THE TOLERANCE IS MEASURED (s58-t12), from frames on disk, in the metric below
# (`frame_difference` at `FRAME_STABILITY_DOWNSCALE`, BOX):
#
#   a settled course: `rendered.png` vs `before.png`,          224 of 227 pairs 0.0
#     the load's capture and the capture before play,          the other 3: 1.43, 1.64,
#     seconds apart with no tap between                         3.12, one change each
#   the main menu animating, frames 10-14 s apart               2.13 - 2.97 (n=7)
#   the link's confirm dialog over the menu, ~2.5 s apart       1.52 - 2.08 (n=28)
#
# Folders: `screenshots/finish_frames/*/{rendered,before}.png` (the three that
# moved: 8D9CU5AEY3, a change in the top-right corner; 8NN7VNHLIA and 5H5NQ7HT7D,
# in the piece toolbar), `screenshots/diag_s32/cold_t50..t120.png`, and
# `screenshots/share_link/{W8IEN7MG92,I4BA3N5V6Y}/from_menu_*.png`.
#
# A settled editor is bit-exact, so 0.05 passes it, and refuses the slowest
# menu motion seen by 30x. 0.05 is also `PLAY_QUIET_LIMIT`, the "unchanged"
# line every finish run since s42 has stopped on, on the same frames. Strict on
# purpose (observations #17): a camera still easing into place reads as
# moving, and the control render has to hash byte for byte (D115). The cost of
# strict is a timeout, which invents nothing.
#
# Not measured: menu frames closer than 2.5 s apart. Polls here run about a
# second apart, where the menu may move less. It is refused anyway when the
# wait also refuses near-white frames (the menu is 0.674-0.683 near-white,
# against `FRAME_MAX_WHITE_FRACTION` 0.50), which is how `load_course` calls it.
#
# The required count and the timeout are still declared, not measured.

FRAME_STABILITY_DOWNSCALE = 4

# The resampling filter is NOT a taste choice, and the default is wrong here.
# Measured on a 16x12 frame downscaled to 4x3, comparing a dark frame against
# the same frame with one bright row (the honest area-average is 21.33), and
# mirrored bright halves (the honest answer is 80.0):
#
#   NEAREST    halves 80.000   one-row  0.000   <- the moving row VANISHES
#   BOX        halves 80.000   one-row 21.333   <- exact area average
#   BILINEAR   halves 70.000   one-row 15.333
#   BICUBIC    halves 74.500   one-row 16.667   <- Pillow's default
#   LANCZOS    halves 75.500   one-row 18.000
#
# Every filter but BOX *attenuates* motion, and BICUBIC -- what `Image.resize`
# picks when nobody says otherwise -- under-reports a real change by 22%. An
# attenuated difference is a difference that slips under the tolerance, i.e. a
# moving screen called still, which is the direction that invents data
# (observations #17). BOX is the only filter whose output is the mean of the
# pixels it covers, which is the one property this comparison rests on.
#
# Broken window, named rather than fixed: `frame_white_fraction` above does the
# same `.resize()` with the same silent default. It is a global brightness
# statistic rather than a difference, so the attenuation matters far less --
# but its 0.942-vs-0.014 calibration was measured through BICUBIC, and changing
# the filter would invalidate those numbers. It belongs with the frame guard's
# own calibration, not smuggled into this change.
#
# Deliberately not a module constant: it is a correctness choice rather than a
# tuning knob (unlike the three below), and naming it here as a bare int would
# be one more claim about PIL's enum that nothing checks. It is read off
# `Image.Resampling.BOX` at the point of use, where `Image` is already in scope.
FRAME_STABILITY_REQUIRED_SAMPLES = 3
FRAME_STABILITY_TOLERANCE = 0.05
FRAME_STABILITY_TIMEOUT = 30.0
FRAME_STABILITY_INTERVAL = 0.5


class FrameFingerprint(NamedTuple):
    """A frame reduced to the form two frames are compared in."""

    width: int
    height: int
    channels: bytes


def frame_fingerprint(png_bytes: bytes) -> FrameFingerprint:
    """Reduce a screencap PNG to downscaled RGB channel data.

    RGB rather than greyscale on purpose: a luminance-preserving colour change
    is invisible to greyscale, and missing a change is the direction that
    invents stability. The downscale is for cost -- a full 2400x1080 frame is
    7.8M channel values per comparison, which does not fit inside a poll.

    What the tests do and do not say about the downscale, stated precisely
    because the loose version was wrong. Changing or removing it DOES fail the
    suite: `test_the_difference_is_a_mean_and_not_a_worst_pixel` computes its
    expected value through the 4x4 block this factor produces, so 4 is pinned.
    But pinned is not validated -- that test shows only that the constant is
    the one currently in force, never that it is the right one. Nothing here
    measures how small a moving region may get before area-averaging hides it,
    because that depends on a real frame and no real frame has been sampled.
    The number is a cost-versus-sensitivity guess awaiting the first live run,
    and a change-detector test is the most an offline suite can honestly be.
    """
    from PIL import Image

    image = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    if FRAME_STABILITY_DOWNSCALE > 1:
        image = image.resize(
            (
                max(1, image.width // FRAME_STABILITY_DOWNSCALE),
                max(1, image.height // FRAME_STABILITY_DOWNSCALE),
            ),
            Image.Resampling.BOX,
        )
    return FrameFingerprint(image.width, image.height, image.tobytes())


def frame_difference(before: FrameFingerprint, after: FrameFingerprint) -> float:
    """Mean absolute channel difference between two frames, 0.0 to 255.0.

    Frames of different geometry are infinitely different rather than compared
    elementwise: a resolution change is never "the same picture", and averaging
    past the shorter buffer would read as stability.
    """
    if (before.width, before.height) != (after.width, after.height):
        return float("inf")
    total = sum(abs(a - b) for a, b in zip(before.channels, after.channels, strict=True))
    return total / float(len(before.channels))


class FrameStability:
    """Stateful predicate: true once N consecutive samples differ by <= tolerance.

    Stateful by necessity, not by taste. Stability is a property of a *sequence*
    and `wait_until`'s predicate only ever sees one sample, so the history has
    to live somewhere. Build a fresh one per wait -- reusing one carries the
    previous wait's streak into the next.

    Also the instrument that calibrates its own threshold: `differences` holds
    every delta observed, so a live run reports the noise floor rather than the
    declared constant standing unexamined.
    """

    def __init__(
        self,
        *,
        required: int = FRAME_STABILITY_REQUIRED_SAMPLES,
        tolerance: float = FRAME_STABILITY_TOLERANCE,
    ) -> None:
        if required < 2:
            raise ValueError("required must be at least 2 -- one sample is not a comparison")
        if tolerance < 0.0:
            raise ValueError("tolerance must not be negative")
        self.required = required
        self.tolerance = tolerance
        self.differences: list[float] = []
        self._previous: FrameFingerprint | None = None
        self._quiet = 0

    def __call__(self, sample: FrameFingerprint) -> bool:
        if self._previous is None:
            self._previous = sample
            self._quiet = 1
            return False
        difference = frame_difference(self._previous, sample)
        self.differences.append(difference)
        self._previous = sample
        # Reset rather than decrement: 'quiet, quiet, MOVED, quiet' must not
        # count as three of four. A run of motion restarts the streak at the
        # sample that moved.
        self._quiet = self._quiet + 1 if difference <= self.tolerance else 1
        return self._quiet >= self.required

    def restart(self) -> None:
        """Forget the streak: a frame was missed or cannot count, so the next one starts afresh.

        `wait_until` never calls the predicate on a skipped sample, so without
        this the frames either side of a gap would count as consecutive.
        """
        self._previous = None
        self._quiet = 0


class _MissedLooks:
    """A polling wait's unreadable frames: each is a missed look, until too many arrive empty.

    A truncated PNG is a frame that started arriving, so the device answered
    (s37). Empty or non-PNG bytes are no frame at all, and `limit` of those in
    a row mean the device stopped answering, which ends the wait on the spot.
    Shared by every wait that polls screencaps, so they agree on what a dead
    device looks like.
    """

    def __init__(self, limit: int, wait: str) -> None:
        self.limit = limit
        self.wait = wait
        self.messages: list[str] = []
        self._run = 0

    def miss(self, exc: FrameUnreadableError) -> None:
        """Count one unreadable frame; raise if it makes `limit` frameless ones in a row."""
        self.messages.append(str(exc))
        self._run = 0 if exc.truncated else self._run + 1
        if self._run >= self.limit:
            raise FrameUnreadableError(
                f"{self._run} screencaps in a row came back with no frame -- the device "
                f"stopped answering during {self.wait}: "
                f"{'; '.join(self.messages[-self._run :])}",
                truncated=False,
            ) from exc

    def seen(self) -> None:
        """A whole frame arrived, which ends any run of frameless ones."""
        self._run = 0


def wait_for_stable_frame(
    ctx: AdbContext | None = None,
    *,
    timeout: float = FRAME_STABILITY_TIMEOUT,
    interval: float = FRAME_STABILITY_INTERVAL,
    required: int = FRAME_STABILITY_REQUIRED_SAMPLES,
    tolerance: float = FRAME_STABILITY_TOLERANCE,
    refuse_near_white: bool = False,
    step: str = "the screen",
    max_no_frame_run: int = MENU_WAIT_MAX_NO_FRAME_RUN,
    timeout_frame_dir: Path | None = None,
    keep: Path | None = None,
    sample_fn: Callable[[], bytes | None] | None = None,
    sleep_fn: Callable[[float], None] | None = None,
    clock: Callable[[], float] | None = None,
    on_step: Callable[[PolledStep], None] | None = None,
) -> FrameStability:
    """Poll the screen until it stops changing; return the predicate that watched it.

    Returns rather than discards the `FrameStability` so the caller can record
    `differences`, the data the tolerance was set from. With `keep`, the frame
    that completed the still run is written there (s58-t63), so the frame a
    caller keeps is one this wait compared; a timed-out wait writes nothing.

    With `refuse_near_white`, a mostly near-white frame (a splash or loading
    screen, `FRAME_MAX_WHITE_FRACTION`) restarts the streak: a still loading
    screen is not a loaded course (2026-08-23). On the device, a truncated
    frame is a missed look and also restarts the streak; `max_no_frame_run`
    frames in a row with nothing in them raise `FrameUnreadableError`
    (`_MissedLooks`). An injected `sample_fn` gets no such tolerance: an empty
    sample from it raises at once.

    Raises `UiConditionTimeout` if the screen never settles, naming `step`, the
    last differences, and where the last frame was saved (`timeout_frame_dir`).
    """
    if sample_fn is None and ctx is None:
        raise ValueError("wait_for_stable_frame needs an AdbContext or a sample_fn")
    sleep_fn = sleep_fn or (ctx.sleep if ctx is not None else time.sleep)
    clock = clock or (ctx.clock if ctx is not None else time.monotonic)
    stability = FrameStability(required=required, tolerance=tolerance)
    looks = _MissedLooks(max_no_frame_run, f"the wait for {step} to stop changing")
    last_frame: bytes | None = None
    near_white = 0
    polls = 0
    start = clock()

    def grab() -> bytes | None:
        nonlocal polls
        polls += 1
        if sample_fn is not None:
            raw = sample_fn()
            if not raw:
                raise FrameUnreadableError(
                    "frame sample came back empty; screencap has no 'not readable yet' state",
                    truncated=False,
                )
            return raw
        assert ctx is not None
        try:
            raw = capture_png(ctx, what=f"{step}: stable-frame sample")
        except FrameUnreadableError as exc:
            looks.miss(exc)
            return None
        looks.seen()
        return raw

    def sample() -> FrameFingerprint | None:
        nonlocal last_frame, near_white
        raw = grab()
        if raw is None:
            stability.restart()
            return None
        last_frame = raw
        if refuse_near_white and frame_white_fraction(io.BytesIO(raw)) >= FRAME_MAX_WHITE_FRACTION:
            near_white += 1
            stability.restart()
            return None
        return frame_fingerprint(raw)

    try:
        wait_until(
            sample,
            stability,
            timeout=timeout,
            interval=interval,
            description=(
                f"{step} to stop changing ({required} consecutive samples "
                f"within {tolerance})"
            ),
            sleep_fn=sleep_fn,
            clock=clock,
        )
    except UiConditionTimeout as exc:
        _report_step(on_step, step, clock() - start, polls, "timeout")
        recent = ", ".join(f"{d:.3f}" for d in stability.differences[-5:]) or "none"
        detail = f"; last differences: {recent}"
        if refuse_near_white:
            detail += f"; near-white frames: {near_white}"
        if looks.messages:
            detail += f"; unreadable frames: {len(looks.messages)}"
        if timeout_frame_dir is not None:
            detail += _save_timeout_frame(last_frame, timeout_frame_dir, stem="stable_wait_timeout")
        raise UiConditionTimeout(f"{exc}{detail}") from exc
    except FrameUnreadableError:
        _report_step(on_step, step, clock() - start, polls, "device_silent")
        raise
    _report_step(on_step, step, clock() - start, polls, "settled")
    if keep is not None:
        assert last_frame is not None  # the run ended on a frame, or it would not have ended
        keep.parent.mkdir(parents=True, exist_ok=True)
        keep.write_bytes(last_frame)
    return stability


# --- Refused screens: a fourth axis, and a signature rather than a mode ------
#
# The three guards above answer three questions and the module already named
# what none of them sees: "a still, non-near-white screen owned by GraviTrax
# that is not the render." On 2026-08-25 that screen showed up and cost a
# campaign. Two of seven renders in the #17 2x2 ended on the app's **build
# tutorial** -- an empty course in the editor, "Drag a launch pad onto the base
# plate", play button greyed. GraviTrax was in the foreground (guard 1 passes),
# the frame is dark (guard 2 passes), the screen is static (guard 3 would pass),
# and the oracle read the greyed button and returned a well-formed `inactive`
# about a screen that was not the experiment. One of the two was a *control*,
# which is the only reason the run was voided rather than believed -- the
# 2026-08-07 both-ends lock earning its keep against a failure nobody had
# imagined, for the second time (observations #17).
#
# WHAT IS MEASURED, and what is not. Measured: both failed frames show the same
# screen -- 2.262 apart -- despite belonging to a one-plate course and a
# two-plate course, so neither frame reflects its own course and neither course
# was loaded. The app was showing a finished, correctly drawn empty editor.
#
# NOT measured: why. The first version of this comment asserted the mechanism --
# that `loaded_track_hex` was tapped after a fixed `WAITS["after_load"]`, landed
# on an empty slot, and opened a new empty course. That is still the leading
# explanation and it is an explanation, not a finding. It was written as a
# finding, and corrected the same day (observations #12) once the emulator's own
# log showed a second candidate: the graphics backend was shedding colour
# buffers in that window, and the log covering the failed run was truncated by a
# reboot before anyone could check. So the question is not open, it is
# unanswerable for that run.
#
# The guard does not depend on the answer. It recognises the screen.
#
# SCOPE, stated rather than implied, because this is exactly the shape
# observations #17 widened on: THIS IS A SIGNATURE GUARD, NOT A MODE GUARD. It
# recognises the build-tutorial screen. It says nothing about the next
# GraviTrax screen that is still, dark, in the foreground, and not a render.
# The structure concedes that rather than hiding it -- the reference is a *set*
# loaded from files, so the next dead screen discovered is a fixture to add,
# not a function to write. What would close the mode rather than the signature
# is a POSITIVE test ("this frame contains a course"), and no such test exists.
#
# The distance is measured, not declared. Fixture geometry 150x67, BOX, mean
# absolute channel difference, from the seven frames of the 2026-08-25 run:
#
#   build_tutorial vs the run's OTHER tutorial frame     2.262
#   build_tutorial vs certified_open   (real render)    25.890
#   build_tutorial vs arm2_E_on_home   (real render)    26.542
#   build_tutorial vs arm1_SW          (real render)    26.585
#
# The separation is structural, not fine detail: the same ratio (11.4x) holds
# from 1200x540 down to 100x45 and only starts to degrade at 60x27, which is
# why a 13KB fixture can carry it. `tests/fixtures/frames/` holds the other
# four so that table is a re-runnable claim rather than a sentence
# (observations #24).
#
# The RESAMPLING FILTER is load-bearing here too, and more sharply than it is
# for `frame_fingerprint` above -- found by mutation rather than by review.
# Downscaling the real 2400x1080 dead frame to the reference geometry:
#
#   BOX      2.262   <- what this code does
#   BICUBIC  3.929   <- Pillow's silent default
#   BILINEAR 4.114
#   NEAREST 10.298   <- ABOVE the threshold below: the guard MISSES
#
# So the filter and the threshold are coupled, and the careless default would
# have let through the exact frame this guard was built from. The committed
# 300x135 fixture demonstrates that the filters disagree; it cannot demonstrate
# the 10.298, because that needs the full capture and render screenshots are
# not committed. Conceded in the test docstring rather than papered over.
#
# The THRESHOLD is declared, inside a measured gap: 10.0 sits 4.4x above the
# observed dead-to-dead maximum and 2.6x below the observed dead-to-real
# minimum. It is a declaration because n=2 for the refused class -- one pair
# barely samples its spread. Erring high is the right side per observations
# #17: too high refuses a real render, which costs a re-run and invents
# nothing; too low passes a dead screen to the oracle, which invents a verdict.
# Every comparison's distance is reported (on the exception, and by
# `match_refused_screen`'s return) so the distribution grows with every render.
#
# THE TWO DIALOGS (s57-t6, plan item 18). On 2026-10-09 (s41-t3) `render_course`
# returned success and the oracle `inactive` on two more screens the set did not
# know: the typed route's "Load track" dialog, its code field reading `II4`, and
# the "Track not found" dialog. Both sit over the main menu. Their signatures
# are those two frames (`failed_typing/I4BA3N5V6Y` and `failed_typing/8I8EVU4NCU`
# `rendered.png`), at the same 150x67 BOX geometry. Measured against all 3,252
# screenshots on disk on 2026-12-07:
#
#   load_track vs its own run's 20 other frames                 0.649 - 1.877
#   track_not_found vs 41 other frames, two sessions            0.503 - 1.817
#   load_track vs track_not_found (the two signatures)          4.826
#   the share link's confirm dialog vs the nearer signature     2.875 - 4.712
#   nearest non-dialog: the keyboard over the Load-track dialog 38.242
#   main menu                                                   48.3 - 49.0
#   build tutorial                                              75.8
#   the control render, KN6F459ZR3                              91.1 - 91.3
#
# So 10.0 holds here too: 2.1x above the widest dialog-to-signature distance
# and 3.8x below the nearest screen that is not a dialog. Nearest-match names
# every typed Load-track frame and every Track-not-found frame correctly (21 and
# 42 frames). The share link's confirm dialog falls between them and is named as
# either. At 150x67 these are one screen, "a dialog over the main menu", and
# the name is a hint about which.
#
# WHERE THIS APPLIES, because the confirm dialog is not a failure everywhere.
# Right after `open_share_link` the "Load track" confirm dialog is the screen
# the flow expects, and `load_track_button` is the tap that answers it. The set
# is checked in one place only: `load_course`'s captured frame, after every tap
# in the load sequence has landed. A dialog still on screen there means the
# load did not happen -- a code that was garbled, a track the server did not
# find, or a confirm tap that missed -- whichever dialog it is.

REFUSED_SCREEN_DIR = Path(__file__).parent / "data" / "refused_screens"
REFUSED_SCREEN_DISTANCE = 10.0


class RefusedScreen(NamedTuple):
    """A screen known not to be a render, reduced to comparison form.

    Carries its own geometry rather than trusting a module constant. The live
    frame is resampled to *this* size at comparison time, so the fixture file
    is self-describing and replacing it with a different size needs no code
    change -- unlike `FRAME_STABILITY_DOWNSCALE`, where the constant and the
    data have to agree and nothing but a test says so.
    """

    name: str
    width: int
    height: int
    channels: bytes


def load_refused_screens(directory: Path = REFUSED_SCREEN_DIR) -> tuple[RefusedScreen, ...]:
    """Load every PNG in `directory` as a refused screen, named by stem.

    Sorted by name so the order a match is reported in is not a function of the
    filesystem's listing order (observations #30 -- a generated collection's
    order is part of its content).
    """
    from PIL import Image

    screens = []
    for path in sorted(directory.glob("*.png")):
        image = Image.open(path).convert("RGB")
        screens.append(RefusedScreen(path.stem, image.width, image.height, image.tobytes()))
    return tuple(screens)


_REFUSED_SCREENS_CACHE: tuple[RefusedScreen, ...] | None = None


def default_refused_screens() -> tuple[RefusedScreen, ...]:
    """The shipped refused-screen set, decoded once per process."""
    global _REFUSED_SCREENS_CACHE
    if _REFUSED_SCREENS_CACHE is None:
        _REFUSED_SCREENS_CACHE = load_refused_screens()
    return _REFUSED_SCREENS_CACHE


def screen_distance(png_bytes: bytes, reference: RefusedScreen) -> float:
    """Mean absolute channel difference after matching the reference's geometry.

    Raises `ValueError` when the frame is smaller than the reference in either
    axis, rather than upscaling it. A frame that small means the device profile
    changed, and every tap coordinate in this module is wrong too -- answering
    "no match" there would silently retire the guard at exactly the moment the
    harness needs shouting at.
    """
    from PIL import Image

    image = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    if image.width < reference.width or image.height < reference.height:
        raise ValueError(
            f"frame is {image.width}x{image.height}, smaller than the refused-screen "
            f"reference {reference.name} at {reference.width}x{reference.height}; the "
            "device profile has changed and the tap coordinates are stale too"
        )
    if (image.width, image.height) != (reference.width, reference.height):
        image = image.resize((reference.width, reference.height), Image.Resampling.BOX)
    live = image.tobytes()
    total = sum(abs(a - b) for a, b in zip(live, reference.channels, strict=True))
    return total / float(len(reference.channels))


def match_refused_screen(
    png_bytes: bytes,
    references: Sequence[RefusedScreen],
    *,
    threshold: float = REFUSED_SCREEN_DISTANCE,
) -> tuple[RefusedScreen, float] | None:
    """The nearest reference within `threshold`, with its distance, or None.

    Nearest rather than first-under-threshold: with several references the
    first match would depend on load order, and reporting the wrong dead screen
    sends a human to the wrong diagnosis.
    """
    best: tuple[RefusedScreen, float] | None = None
    for reference in references:
        distance = screen_distance(png_bytes, reference)
        if distance <= threshold and (best is None or distance < best[1]):
            best = (reference, distance)
    return best


# --- Known screens: the positive test ---------------------------------------
#
# Everything above recognises screens we have been burned by. This recognises
# the one screen every render needs to START from, which is the check the
# module said (above) did not exist. Same comparison form, same metric, same
# threshold as the refused set -- so the name `RefusedScreen` is now just the
# type's history, and `ScreenSignature` is the honest alias.
#
# Why a signature and not `frame_white_fraction`: the main menu is 68%
# near-white by that measure (0.674-0.684 across 70s of its own animation), the
# splash is 94% and the blank frame before it 100%. A white-fraction threshold
# would have to sit inside a 0.26 gap on two samples of each class. The
# signature separates by more than an order of magnitude and the menu's own
# animation stays inside the threshold.
#
# Measured 2026-09-07, cold boot, app 2.8, 150x67 BOX, mean absolute channel
# difference from `data/known_screens/main_menu.png` (the t=50s frame):
#
#   main_menu vs t=60/70/90/120s frames (the menu animating)   2.84 - 3.04
#   main_menu vs splash (t=40s)                                22.035
#   main_menu vs blank white frame (t=10s)                     21.712
#   main_menu vs the Load-track dialog                         48.584
#   main_menu vs build_tutorial (the refused screen)           98.509
#
# The threshold is `REFUSED_SCREEN_DISTANCE` reused, not a second constant:
# 10.0 sits 3.3x above the menu-to-menu maximum and 2.2x below the nearest
# non-menu. `tests/fixtures/frames/` holds the four comparison frames so the
# table is re-runnable (observations #24).

ScreenSignature = RefusedScreen

KNOWN_SCREEN_DIR = Path(__file__).parent / "data" / "known_screens"
KNOWN_SCREEN_DISTANCE = REFUSED_SCREEN_DISTANCE


def load_known_screen(name: str, directory: Path = KNOWN_SCREEN_DIR) -> ScreenSignature:
    """One known screen by fixture stem, in comparison form."""
    from PIL import Image

    image = Image.open(directory / f"{name}.png").convert("RGB")
    return ScreenSignature(name, image.width, image.height, image.tobytes())


_MAIN_MENU_CACHE: ScreenSignature | None = None


def main_menu_signature() -> ScreenSignature:
    """The shipped main-menu signature, decoded once per process."""
    global _MAIN_MENU_CACHE
    if _MAIN_MENU_CACHE is None:
        _MAIN_MENU_CACHE = load_known_screen("main_menu")
    return _MAIN_MENU_CACHE


class MenuArrival(NamedTuple):
    """What `wait_for_main_menu` measured: how long, how many frames, how close."""

    elapsed: float
    polls: int
    distance: float
    # One message per poll whose frame came back unreadable and was skipped, as
    # `_require_png` worded it (poll number, byte count, which end failed). The
    # empty tuple is reported too: plan #20 asks how often a cold boot loses a
    # frame, and that needs the boots that lost none.
    unreadable: tuple[str, ...]

    def line(self) -> str:
        """One log line: when the menu came up, and what the wait had to skip."""
        skipped = f"unreadable frames skipped: {len(self.unreadable)}"
        if self.unreadable:
            skipped += f" ({'; '.join(self.unreadable)})"
        return (
            f"main menu after {self.elapsed:.1f}s ({self.polls} polls, "
            f"distance {self.distance:.3f}); {skipped}"
        )


def wait_for_main_menu(
    ctx: AdbContext,
    *,
    reference: ScreenSignature | None = None,
    threshold: float = KNOWN_SCREEN_DISTANCE,
    timeout: float = MENU_WAIT_TIMEOUT,
    interval: float = MENU_WAIT_INTERVAL,
    max_no_frame_run: int = MENU_WAIT_MAX_NO_FRAME_RUN,
    clock: Callable[[], float] | None = None,
    timeout_frame_dir: Path | None = None,
) -> MenuArrival:
    """Poll screencaps until one matches the main-menu signature.

    A mode guard, not a signature guard, in the module's own terms: it asks
    whether the screen is the one the flow needs, not whether it is one the
    flow has been burned by. Bounded by `timeout`; every poll is one screencap.

    On timeout it says *which* failure this was, because the two need different
    hands: if `ctx.package` is not in front, the relaunch did not take and that
    is `WrongForegroundAppError`, same as the foreground guard raises; if the
    app is in front but never matched, that is `UiConditionTimeout` carrying the
    last distance, so a menu that has been redesigned (the fixture is stale) is
    distinguishable from an app that never got past its splash.

    Either way, the last readable frame is saved under `timeout_frame_dir`
    (default `MENU_TIMEOUT_FRAME_DIR`, read at call time) and
    its path is in the message (s57-t6, plan item 18): a distance alone cannot
    say what the screen was. With no readable frame, the message says so.

    An unreadable frame is a missed look, not a failed run (s37, plan item
    17(d)): it is skipped and counted into `MenuArrival.unreadable`. A device
    that has stopped answering is not waited out -- `max_no_frame_run`
    screencaps in a row with no frame in them (empty, or not a PNG at all)
    raise `FrameUnreadableError` on the spot, with every one in the message. A
    truncated frame breaks that run: it is a frame that started arriving.
    """
    return wait_for_screen(
        ctx,
        reference or main_menu_signature(),
        threshold=threshold,
        timeout=timeout,
        interval=interval,
        max_no_frame_run=max_no_frame_run,
        clock=clock,
        timeout_frame_dir=timeout_frame_dir or MENU_TIMEOUT_FRAME_DIR,
        name="main-menu",
        explain="a splash that never cleared, or a menu the fixture no longer describes",
        frame_stem="menu_wait_timeout",
    )


def wait_for_screen(
    ctx: AdbContext,
    reference: ScreenSignature,
    *,
    threshold: float,
    timeout: float,
    interval: float,
    max_no_frame_run: int = MENU_WAIT_MAX_NO_FRAME_RUN,
    clock: Callable[[], float] | None = None,
    timeout_frame_dir: Path,
    name: str,
    explain: str,
    frame_stem: str,
    on_step: Callable[[PolledStep], None] | None = None,
) -> MenuArrival:
    """Poll screencaps until one is within `threshold` of `reference`.

    `wait_for_main_menu`'s body, shared with the share link's dialog wait
    (s58-t12). `name` labels the polls and the wait in its messages, `explain`
    says what a frame that never matched probably was, and `frame_stem` names
    the saved timeout frame. See `wait_for_main_menu` for the failure modes.
    `on_step`, when given, is told how the wait ended before it returns or
    raises (s58-t32), so a failed run still names its step.
    """
    clock = clock or ctx.clock
    start = clock()
    polls = 0
    last: float | None = None
    last_frame: bytes | None = None
    looks = _MissedLooks(max_no_frame_run, f"the {name} wait")
    unreadable = looks.messages

    def sample() -> bytes | None:
        nonlocal polls
        polls += 1
        try:
            frame = capture_png(ctx, what=f"{name} poll {polls}")
        except FrameUnreadableError as exc:
            looks.miss(exc)
            return None
        looks.seen()
        return frame

    def matches(frame: bytes) -> bool:
        nonlocal last, last_frame
        last = screen_distance(frame, reference)
        last_frame = frame
        return last <= threshold

    try:
        wait_until(
            sample,
            matches,
            timeout=timeout,
            interval=interval,
            description=f"the {reference.name} screen",
            sleep_fn=ctx.sleep,
            clock=clock,
        )
    except UiConditionTimeout as exc:
        _report_step(on_step, name, clock() - start, polls, "timeout")
        skipped = f"; {len(unreadable)} of {polls} frames unreadable" if unreadable else ""
        skipped += _save_timeout_frame(last_frame, timeout_frame_dir, stem=frame_stem)
        in_front = read_foreground_package(ctx)
        if in_front != ctx.package:
            wrong_app = WrongForegroundAppError(
                expected=ctx.package, found=in_front or "unreadable"
            )
            # The class's message is about taps. What this wait saw before the app
            # left the front is what a reader of the failed run needs (s37).
            wrong_app.add_note(f"{name} wait: {exc}{skipped}")
            raise wrong_app from exc
        if last is None:
            raise UiConditionTimeout(
                f"{exc}; {ctx.package} is in front but no frame was readable{skipped}"
            ) from exc
        raise UiConditionTimeout(
            f"{exc}; {ctx.package} is in front but the last frame was {last:.3f} from "
            f"{reference.name} (threshold {threshold}) -- {explain}{skipped}"
        ) from exc
    except FrameUnreadableError:
        _report_step(on_step, name, clock() - start, polls, "device_silent")
        raise
    assert last is not None
    _report_step(on_step, name, clock() - start, polls, "matched")
    return MenuArrival(
        elapsed=clock() - start, polls=polls, distance=last, unreadable=tuple(unreadable)
    )


class PolledStep(NamedTuple):
    """How one polled step ended: its name, seconds waited, polls taken, outcome.

    `outcome` is `matched` (or `settled`), `timeout`, or `device_silent` (the
    screencaps stopped returning frames). Written to the render's sidecar
    (s58-t32) so a slow or timed-out step can be seen afterwards.
    """

    step: str
    seconds: float
    polls: int
    outcome: str


def _report_step(
    on_step: Callable[[PolledStep], None] | None,
    step: str,
    seconds: float,
    polls: int,
    outcome: str,
) -> None:
    if on_step is not None:
        on_step(PolledStep(step, round(seconds, 3), polls, outcome))


def _save_timeout_frame(frame: bytes | None, directory: Path, *, stem: str) -> str:
    """Write a timed-out wait's last frame to `directory`; the message clause naming it."""
    if frame is None:
        return "; no frame to save"
    directory.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = directory / f"{stem}_{stamp}.png"
    n = 1
    while path.exists():
        n += 1
        path = directory / f"{stem}_{stamp}_{n}.png"
    path.write_bytes(frame)
    return f"; last frame saved: {path}"


# --- High-level flow -------------------------------------------------------

class PlayClock(NamedTuple):
    """When a play run happened, in `probe_finish_frames`' terms (s55-t59, s58-t49).

    Seconds on the context's clock from the moment the before-play capture
    returned: `tap_time` when the play tap returned, `frame_times[n]` when frame
    n's capture returned.
    """

    tap_time: float
    frame_times: tuple[float, ...]


class RenderResult(NamedTuple):
    """Result of a render_course call: screenshot, placement reading, finish reading."""

    screenshot: Path
    # The play button's reading: 'active' | 'inactive' | None (when not detected).
    # It says every piece is placed legally, not that the marble finishes (#57);
    # a valid course passes this and `finish` (D092). Called `validity` until s57-t12.
    placement: str | None
    finish: FinishReading | None = None  # the burst; None when not detected
    trail: TrailReading | None = None  # None when not detected or no course given
    # The frame before play and the last frame after it, saved beside the
    # screenshot so a verdict can be re-read (s55-t5); None when play never ran.
    play_frames: tuple[Path, Path] | None = None
    # When play was tapped and each frame taken (s58-t49); None when play never ran.
    play_clock: PlayClock | None = None


PLACEMENT_KEY = "placement"
# Old name for the same reading. Sidecars and manifests written before s57-t12
# carry it, so readers accept it; nothing writes it any more (#57).
OLD_PLACEMENT_KEY = "validity"


def placement_of(record: object, key: str = PLACEMENT_KEY) -> str | None:
    """The play-button reading in a record read from disk, under its new or old key.

    `key` names the new key; the old one is the same name with `placement`
    spelled `validity` (`final_control_placement` -> `final_control_validity`).
    Records written before s57-t12 carry only the old key. Anything that is not
    a string reads as None, as a missing reading does.
    """
    if not isinstance(record, dict):
        return None
    old = key.replace(PLACEMENT_KEY, OLD_PLACEMENT_KEY)
    value = record[key] if key in record else record.get(old)
    return value if isinstance(value, str) else None


# Known control renders: share code -> md5 of the screenshot a good render
# produces on this AVD, app 2.8, `-gpu host`. `KN6F459ZR3` (Phase 1's course)
# hashed the same in s36, s37, s39 and s53-t2. A control that hashes otherwise
# did not render what it always renders, so the run failed, whatever the play
# button said (plan item 18). A new entry needs the same hash from two renders.
CONTROLS: dict[str, str] = {
    "KN6F459ZR3": "6a0e12a33937ef1d1366ab6843e6c9f6",
}


def check_control(code: str, result: RenderResult) -> list[str]:
    """What is wrong with a control render; empty when it is right or `code` is no control.

    Two checks, both needed: the hash says the frame is the known one, and a
    placement reading of `inactive` on a course that is known to be placed
    legally says the run measured something else (item 18 (b)). Either alone
    has let a non-render pass as a result (s39's empty editor, s52-t19's
    loading frame).
    """
    expected = CONTROLS.get(code)
    if expected is None:
        return []
    problems = []
    if not result.screenshot.exists():
        problems.append(f"no screenshot at {result.screenshot}")
    elif (found := hashlib.md5(result.screenshot.read_bytes()).hexdigest()) != expected:
        problems.append(f"screenshot md5 {found}, expected {expected}")
    if result.placement == "inactive":
        problems.append("play button inactive on a control that is placed legally")
    return problems


def load_course(
    ctx: AdbContext,
    code: str,
    out_path: Path,
    *,
    by_link: bool = False,
    expect_disclaimer: bool = True,
    refused_screens: Sequence[RefusedScreen] | None = None,
    refused_screen_distance: float = REFUSED_SCREEN_DISTANCE,
    on_step: Callable[[PolledStep], None] | None = None,
) -> Path:
    """Open a course from the main menu, capture it to `out_path`, refuse a frame with no course.

    The one copy of the load steps (s48-t1). `probe_finish_frames` once had its
    own, which skipped every guard below and recorded the build tutorial as a
    result (#68); a path that opens a course goes through here or it does not
    ship. Assumes the main menu is in front; it checks the app half of that.

    Raises, in the order they are checked:
    - `WrongForegroundAppError` before the first action and again after the
      capture (the launcher, s21);
    - `UiConditionTimeout` when a poll runs out (s58-t12): the share link's
      dialog never appeared, or the course never held still on a frame that
      is not near-white. Each names its step and saves its last frame beside
      `out_path`, and nothing is written to `out_path` (s58-t63);
    - `OracleFrameError` on a mostly near-white frame (a splash or loading
      screen, 2026-08-07), whether or not the caller wants a placement reading;
    - `RefusedScreenError` on a known dead screen: the build tutorial
      (2026-08-25), or a "Load track" or "Track not found" dialog still up
      after the load (s41-t3, s57-t6). Only the captured frame is checked,
      after the last tap, so the link's confirm dialog that `load_track_button`
      answers is never refused on its way past. After the tutorial the editor
      is still open and the caller cleans up. After a dialog no editor opened,
      so cleanup's taps land on the dialog or the menu, untested live; reset
      to the main menu before a retry.

    Each failure leaves the frame on disk for diagnosis. An unknown dead screen
    passes all three: these recognise known ones (see the refused-screens section).
    """
    # Before the first action. After it, a tap has already landed on whatever
    # was in front, and the run is spending renders on the wrong surface.
    assert_app_in_foreground(ctx)

    if by_link:
        open_share_link(ctx, code, timeout_frame_dir=out_path.parent, on_step=on_step)
    else:
        # Fixed waits still: the IME steps can be polled with `wait_for_node`,
        # but the offline fakes answer no `uiautomator dump`, so wiring it here
        # needs their fake to serve one first (s58-t12).
        tap(ctx, "share_code_hex")
        if expect_disclaimer:
            tap(ctx, "load_track_now")
        tap(ctx, "code_input_field")
        type_text(ctx, code)
        tap(ctx, "ime_ok")
    tap(ctx, "load_track_button")
    # Fixed: the main menu comes back showing the loaded track, and the menu
    # animates, so only a signature of that screen could say when (see `WAITS`).
    ctx.sleep(WAITS["after_load"])
    tap(ctx, "loaded_track_hex")
    # The editor is bit-exact once drawn; a loading screen is near-white and the
    # main menu is too (`FRAME_STABILITY_TOLERANCE`), so neither can end this.
    # The frame kept is the one that ends the still run (s58-t63). Until then a
    # separate screencap followed three still samples and nothing compared it: on
    # 2026-12-08 it caught the build tutorial's banner sliding beside the crane
    # button, and the control hashed wrong. Asking for one sample more keeps the
    # frame where that screencap was, now required to agree with the three before
    # it; a frame that moved restarts the run, inside the same bound.
    wait_for_stable_frame(
        ctx,
        required=FRAME_STABILITY_REQUIRED_SAMPLES + 1,
        refuse_near_white=True,
        step="the course after loaded_track_hex",
        timeout_frame_dir=out_path.parent,
        keep=out_path,
        on_step=on_step,
    )

    # The closing bracket: the app was in front immediately after the frame was
    # taken. It is not proof of what the frame contains, and nothing here can be.
    assert_app_in_foreground(ctx)

    assert_not_near_white(out_path)

    # Checked before any reading, because on a refused screen a reading is
    # well-formed and wrong: the greyed play button of an empty editor reads
    # exactly like a dark course.
    refusal = match_refused_screen(
        out_path.read_bytes(),
        default_refused_screens() if refused_screens is None else refused_screens,
        threshold=refused_screen_distance,
    )
    if refusal:
        screen, distance = refusal
        raise RefusedScreenError(
            screen=screen.name, distance=distance, threshold=refused_screen_distance, path=out_path
        )
    return out_path


def render_course(
    code: str,
    *,
    ctx: AdbContext | None = None,
    screenshot_dir: Path = DEFAULT_SCREENSHOT_DIR,
    screenshot_name: str | None = None,
    cleanup: bool = True,
    expect_disclaimer: bool = True,
    detect_placement: bool = False,
    reset_first: bool = False,
    menu_timeout: float = MENU_WAIT_TIMEOUT,
    on_menu: Callable[[MenuArrival], None] | None = None,
    refused_screens: Sequence[RefusedScreen] | None = None,
    refused_screen_distance: float = REFUSED_SCREEN_DISTANCE,
    by_link: bool = False,
    detect_finish: bool = False,
    course: Course | None = None,
    on_step: Callable[[PolledStep], None] | None = None,
) -> RenderResult:
    """Drive the app: main menu -> render share code -> screenshot [-> play].

    LOADING. `by_link=True` opens the course from its share link
    (`open_share_link`, s41-t4), so nothing is typed: the typed route garbled
    codes in s41-t3. It is opt-in here, the library default until a live sweep
    has run on links (D094); every campaign script passes it since s59-t20 and
    t21, and `scripts/render_course.py` defaults to it. `expect_disclaimer`
    only applies to the typed route.

    FINISH. With `detect_finish=True`, after the frame is captured and has
    passed both the closing foreground check and the refused-screen check, play
    is pressed and `watch_play_run` captures frames back to back until the run
    has ended and the screen is still; `judge_finish` reads them (D093). The
    "before" frame is captured just before play, never reused from the
    screenshot, so it is the same screen the burst is drawn over. The app is
    checked again before cleanup, since the play run adds taps and a minute of
    time after the closing check. If the watch ended with the stop square still
    up, the stop button is tapped first so cleanup does not start on a running
    marble. If the watch raises, cleanup still runs and the error is re-raised
    after it, as with a refused screen. Placement and finish are separate
    readings: a white triangle never implies a finish (#57), and play is pressed
    whatever the placement reading says. Given the parsed `course`, the trail is
    read too (`trail.judge_trail`, s53-t7): it is the reading that decides, by
    `trail.decide_finish`, and the burst is a second opinion.

    PRECONDITION, now enforced. This function's first action -- a blind
    coordinate tap on the typed route, `am start` on a share link with
    `by_link=True` -- assumes GraviTrax is open and on the main menu. The app
    half of that is checked before that first action, and again immediately
    after the frame is captured. Same reasoning as the both-ends control locked
    2026-08-07 -- an opening check proves the app was in front at tap one and
    says nothing about 40 seconds later. With `detect_finish` a third check
    follows the play run.

    What the last check brackets is the *frame* (or the play run), not the
    whole function. On the default `cleanup=True` path four more taps follow
    it (back, dont-save, trash, delete-confirm) and nothing re-checks after
    those. They sit directly behind the last check, so a foreground change
    would have to land inside that window to matter -- but the guarantee is
    "checked immediately before cleanup", not "cleanup is guarded". Two of
    those taps are destructive, which is the reason to state the gap rather
    than round it off.

    The menu half cannot be read from `dumpsys window` (splash and main menu
    are byte-identical there), so `reset_first=True` force-stops, relaunches,
    and then **waits until a screencap matches the main-menu signature**
    (`wait_for_main_menu`, bounded by `menu_timeout`) rather than sleeping a
    fixed settle -- the fixed settle is what put renders on the build tutorial
    (2026-08-25, 2026-09-06). Opt-in, so existing callers keep their current
    cost; `run_sweep_queue.py` already resets before every sweep. What the wait
    measured goes to `on_menu` the moment it is known (s37), so a caller can log
    it even when a later step fails -- which is when it matters most. A wait
    that times out leaves its last frame in `screenshot_dir` (s57-t6).

    The captured frame is then checked against the refused-screen set and
    `RefusedScreenError` is raised if it matches one -- after cleanup, so the
    app is back at the main menu and the caller can retry. See the
    refused-screens section above for what that closes and, more importantly,
    what it does not: it recognises known dead screens by signature and cannot
    recognise an unknown one.
    """
    ctx = ctx or resolve_context()
    assert_emulator_ready(ctx)

    if reset_first:
        arrival = reset_to_main_menu(
            ctx, timeout=menu_timeout, timeout_frame_dir=screenshot_dir
        )
        if on_menu is not None:
            on_menu(arrival)

    name = screenshot_name or f"rendered_{code}"
    out_path = screenshot_dir / f"{name}.png"

    # The load and its three guards are `load_course`'s, shared with every other
    # path that opens a course (s48-t1, #68). A refused screen is caught here
    # only so cleanup can run before it is re-raised.
    refusal: RefusedScreenError | None = None
    try:
        load_course(
            ctx,
            code,
            out_path,
            by_link=by_link,
            expect_disclaimer=expect_disclaimer,
            refused_screens=refused_screens,
            refused_screen_distance=refused_screen_distance,
            on_step=on_step,
        )
    except RefusedScreenError as exc:
        refusal = exc

    placement = detect_play_button_state(out_path) if detect_placement and not refusal else None

    # Play only on a frame that passed both guards: on a refused screen there
    # is no course to run, and a reading from it would be about nothing.
    finish = None
    trail_reading = None
    play_frames: tuple[Path, Path] | None = None
    play_clock: PlayClock | None = None
    watch_error: AndroidAutomationError | None = None
    if detect_finish and not refusal:
        try:
            before, frames, play_clock = watch_play_run_timed(ctx)
        except AndroidAutomationError as exc:
            watch_error = exc
        else:
            if frames:
                play_frames = (
                    screenshot_dir / f"{name}_before_play.png",
                    screenshot_dir / f"{name}_last.png",
                )
                play_frames[0].write_bytes(before)
                play_frames[1].write_bytes(frames[-1])
            finish = judge_finish(before, frames)
            if course is not None and finish.status is not FinishStatus.UNJUDGED:
                trail_reading = _read_trail(before, frames[-1], course)
            if frames and button_shows_stop(frames[-1]):
                tap(ctx, PLAY_BUTTON_SAMPLE_CENTER)  # stop the marble before cleanup
        assert_app_in_foreground(ctx)

    # Cleanup runs whether or not the frame was refused, and the raise comes
    # after it. Measured rather than assumed: in the 2026-08-25 run the two
    # renders that landed on the build tutorial were followed by three that
    # rendered normally, so this tap sequence does return to the main menu from
    # the empty editor. Raising before cleanup would leave a course open and
    # turn one bad render into a cascade -- the caller's retry would start from
    # the wrong screen, which is the failure this guard exists to catch.
    if cleanup:
        tap(ctx, "back_save_icon")
        ctx.sleep(WAITS["after_back"])
        tap(ctx, "dont_save")
        tap(ctx, "trash_icon")
        ctx.sleep(WAITS["after_delete"])
        tap(ctx, "delete_confirm")
        ctx.sleep(WAITS["after_delete"])

    if watch_error is not None:
        raise watch_error

    if refusal is not None:
        raise refusal

    return RenderResult(
        screenshot=out_path,
        placement=placement,
        finish=finish,
        trail=trail_reading,
        play_frames=play_frames,
        play_clock=play_clock,
    )


def _read_trail(before: bytes, last: bytes, course: Course) -> TrailReading:
    """The trail's reading of one run, or a reading that says why there is none."""
    from traxgen.trail import TrailReading, TrailUnreadableError, judge_trail, trail_layout

    try:
        layout = trail_layout(course)
    except TrailUnreadableError as exc:
        return TrailReading(None, f"trail not read: {exc}")
    return judge_trail(before, last, layout)


SHARE_LINK = "https://gravitrax.link.ravensburger.com/code/{code}"


# The share link's confirm dialog is the "Load track" dialog the typed route
# also ends on, so its signature is the refused set's `load_track` (s57-t6),
# used here the other way round: the screen this step needs, not one to refuse.
# Measured (s58-t12): every frame of the link's dialog on disk, 30 over two
# codes (`screenshots/share_link/*/from_menu_*.png`), sits 2.87 - 4.71 from it,
# while the dialog's own frames move 1.52 - 2.08 apart as the menu behind them
# animates. So a signature can tell when the dialog is up and stillness cannot.
LINK_DIALOG = "load_track"
LINK_DIALOG_TIMEOUT = 30.0
LINK_DIALOG_INTERVAL = 0.5


def link_dialog_signature() -> ScreenSignature:
    """The share link's confirm dialog, from the shipped refused-screen set."""
    return next(s for s in default_refused_screens() if s.name == LINK_DIALOG)


def open_share_link(
    ctx: AdbContext,
    code: str,
    *,
    timeout: float = LINK_DIALOG_TIMEOUT,
    timeout_frame_dir: Path | None = None,
    on_step: Callable[[PolledStep], None] | None = None,
) -> MenuArrival:
    """Open a course by share link and wait until its load-confirm dialog is on screen (s41-t4).

    The package is named so Android cannot hand the link to a browser. Until
    s58-t12 this slept 3 s and the next tap hoped; a tap that fires before the
    dialog lands on the main menu's centre hex, which opens the tutorial. Now it
    returns once a frame matches the dialog, and raises `UiConditionTimeout`
    (or `WrongForegroundAppError` if the app left the front) when none does.
    """
    _run_adb(
        ctx, "shell", "am", "start", "-W", "-a", "android.intent.action.VIEW",
        "-d", SHARE_LINK.format(code=code), ctx.package, timeout=60.0,
    )
    return wait_for_screen(
        ctx,
        link_dialog_signature(),
        threshold=REFUSED_SCREEN_DISTANCE,
        timeout=timeout,
        interval=LINK_DIALOG_INTERVAL,
        timeout_frame_dir=timeout_frame_dir or DEFAULT_SCREENSHOT_DIR,
        name="link-dialog",
        explain="the share link did not bring up its confirm dialog",
        frame_stem="link_dialog_timeout",
        on_step=on_step,
    )


def reset_to_main_menu(
    ctx: AdbContext | None = None,
    *,
    timeout: float = MENU_WAIT_TIMEOUT,
    clock: Callable[[], float] | None = None,
    timeout_frame_dir: Path | None = None,
) -> MenuArrival:
    """Force-stop and relaunch the app, then wait until the main menu is on screen.

    Returns what the wait measured, so a caller can log how long the app took
    to come up -- the number that `SETTLE_SECONDS` used to guess.
    """
    ctx = ctx or resolve_context()
    force_stop(ctx)
    ctx.sleep(1.0)
    launch(ctx)
    return wait_for_main_menu(
        ctx, timeout=timeout, clock=clock, timeout_frame_dir=timeout_frame_dir
    )


# --- Placement check (not a finish check): play-button color sampling ------

# Sampling region for the play button's interior triangle. Mapped from the
# valid/invalid screenshot pair captured 2026-04-25:
#   valid (white triangle):  R=247 G=250 B=234, min_channel=234
#   invalid (pale-green):    R=207 G=222 B=124, min_channel=124
# Threshold of 220 leaves a wide margin on both sides.
PLAY_BUTTON_SAMPLE_CENTER = (2190, 980)
PLAY_BUTTON_SAMPLE_HALF = 6
PLAY_BUTTON_ACTIVE_MIN_CHANNEL = 220.0

# --- Frame guard -----------------------------------------------------------
#
# The sample above is a BRIGHTNESS test, not a reading of the triangle. On 2026-08-07 it
# returned 'active' for a GraviTrax splash screen -- a near-white frame with the
# logo on it -- because the sampled box happened to be white. That manufactured
# a second active rotation in the goal-rotation sweep, which by the sweep's own
# pre-declared conditions read as MODEL_WRONG. A false 'inactive' produces a null
# result; a false 'active' produces a finding, so this is the worse direction.
#
# Guard: refuse to classify a frame that is mostly near-white. Measured on the
# four screencaps that survived the 2026-08-07 run (see
# scripts/calibrate_frame_guard.py):
#
#   splash screen (false 'active')     white_frac 0.942
#   real render, control, active       white_frac 0.014
#   real render, E rot 1, active       white_frac 0.014
#   real render, bracket, inactive     white_frac 0.013
#
# ~70x of daylight, so 0.50 sits mid-gap with ~35x margin either side. `mean`
# separates too (248 vs 124-146); `stddev` does NOT (29.6 vs 41.5-51.7) and was
# rejected for that reason.
FRAME_WHITE_MIN_CHANNEL = 235
FRAME_MAX_WHITE_FRACTION = 0.50
FRAME_GUARD_DOWNSCALE = 8


def frame_white_fraction(screenshot_path: Path | io.BytesIO) -> float:
    """Fraction of the frame whose dimmest RGB channel clears FRAME_WHITE_MIN_CHANNEL."""
    from PIL import Image, ImageChops

    img = Image.open(screenshot_path).convert("RGB")
    small = img.resize(
        (
            max(1, img.width // FRAME_GUARD_DOWNSCALE),
            max(1, img.height // FRAME_GUARD_DOWNSCALE),
        )
    )
    red, green, blue = small.split()
    min_channel = ImageChops.darker(ImageChops.darker(red, green), blue)
    mask = min_channel.point(lambda v: 255 if v >= FRAME_WHITE_MIN_CHANNEL else 0)
    return mask.histogram()[255] / float(small.width * small.height)


def assert_not_near_white(screenshot_path: Path) -> None:
    """Raise `OracleFrameError` if the frame is mostly near-white: a splash or loading screen."""
    white = frame_white_fraction(screenshot_path)
    if white >= FRAME_MAX_WHITE_FRACTION:
        raise OracleFrameError(
            f"{Path(screenshot_path).name}: {white:.3f} of the frame is near-white "
            f"(limit {FRAME_MAX_WHITE_FRACTION}) -- this looks like a splash or "
            "loading screen, not a rendered course; refusing to classify it"
        )


def detect_play_button_state(screenshot_path: Path, *, guard_frame: bool = True) -> str:
    """Sample the play-button triangle and return 'active' or 'inactive'.

    Active (every piece placed legally, #57): triangle is white -> all RGB
    channels near 255. Inactive (a piece placed illegally): triangle is pale-green-tinted
    -> blue channel drops markedly.

    Raises `OracleFrameError` when the frame is mostly near-white, i.e. a splash
    or loading screen rather than a rendered course. Callers that record render
    errors separately from placement verdicts (as the sweeps do) then get "no
    reading" instead of a confident wrong one. Pass guard_frame=False only for
    calibration, where classifying a known-bad frame is the point.

    Importing PIL here (not at module top) keeps Pillow optional for callers
    that only want the automation flow without placement classification.
    """
    from PIL import Image, ImageStat

    if guard_frame:
        assert_not_near_white(screenshot_path)

    img = Image.open(screenshot_path).convert("RGB")
    cx, cy = PLAY_BUTTON_SAMPLE_CENTER
    h = PLAY_BUTTON_SAMPLE_HALF
    box = img.crop((cx - h, cy - h, cx + h, cy + h))
    # ImageStat.mean is the per-band mean -- identical arithmetic to the previous
    # hand-rolled sum over getdata(), which Pillow 14 removes.
    avg_r, avg_g, avg_b = ImageStat.Stat(box).mean
    min_channel = min(avg_r, avg_g, avg_b)
    return "active" if min_channel >= PLAY_BUTTON_ACTIVE_MIN_CHANNEL else "inactive"


# --- Finish check: the app's sparkle burst ---------------------------------
#
# The white triangle checks placement, not the finish (#57). When the marble
# reaches the goal, the app throws a burst of white sparkles for about a second;
# it is gone by the time the run settles, which is why comparing only the frame
# before play with the last frame saw nothing (s41-t5). Measured in s42-t4 with a
# 1 s sleep plus the capture, ~1.5 s a frame on the frames on disk, as the most
# near-white pixels any after-play frame adds over the frame before play (board
# area only):
#
#   finish (goal rail, 4 runs)                     62, 830, 1000, 1176
#   marble stopped against the rail's outer end    11
#   miss (8 runs) / no goal piece that played (1)   <= 11
#
# 30 sits ~2.7x above the highest non-finish and ~2x below the lowest finish,
# and that lowest finish caught only the burst's tail. Two notes on rerunning
# this table: s42-t5's probe overwrote THIIEUH35Z's frames with a back-to-back
# run (peak 581), so the 62 is no longer on disk; and the second no-goal run,
# 4DLUQKGRKN, never played (UNJUDGED, 0), so it says nothing about the threshold.
# Measured on the goal rail only: whether the other goal pieces burst too is unmeasured.
#
# The pixel count is reported, and no longer decides (s49-t1, plan item 23): a
# switch's lever swings as a marble passes and uncovers white plastic, 432 to 976
# new near-white pixels on goal-less boards (#66). What decides is the number of
# separate sparkles -- spots of new white, 8-connected, of SPARKLE_AREA pixels,
# filling at least SPARKLE_MIN_FILL of their bounding box and no longer than
# SPARKLE_MAX_ASPECT to one. A lever's white is 3 to 5 thin streaks of 100 to 330
# px. Most sparkles in any frame after play, on the runs on disk:
#
#   finish (goal rail, 4 runs)            18, 24, 30, 33
#   finish (30-goal ring board, 1 run)    102
#   switch boards, goal-less (5 runs)     0, 0, 0, 1, 2
#   misses, no-goal and other runs        0
#
# 6 sits 3x above the highest non-finish and 3x below the lowest finish. Timing
# does not separate them: with two marbles per switch the second swings the lever
# back, so the lever's white can last one frame, as a burst does (8WL7RXS9H4).
#
# The app has a second celebration (s52-t20, X6XXWZV7FS): pastel fireworks,
# see-through and haloed, which tint the board rather than whiten it, so they
# make 1 sparkle. What both celebrations share is light that comes and goes:
# board pixels brighter than before play by more than GLOW_MIN_RISE in some
# frame, and not in the last one (the trail stays to the end and is not
# counted). Most such pixels in any frame after play, on the runs on disk (s53-t5):
#
#   finish, white or pastel (14 runs)     8,950 to 60,677  (X6XXWZV7FS 15,690)
#   misses and switch boards (25 runs)    92 to 2,564
#
# 5,000 sits ~2x above the highest non-finish and ~1.8x below the lowest finish.
# It is a second way to read a finish, not a replacement: either one decides.
FINISH_BURST_MIN_PIXELS = 30
FINISH_GLOW_MIN_PIXELS = 5000
GLOW_MIN_RISE = 30
FINISH_SPARKLES_MIN = 6
SPARKLE_AREA = range(15, 81)
SPARKLE_MIN_FILL = 0.5
SPARKLE_MAX_ASPECT = 2.0
FINISH_BURST_BOARD = (200, 0, 2400, 880)  # x0, y0, x1, y1: clear of the back icon and toolbar

# A corner of the stop square that the play triangle does not cover (s41-t1):
# mean blue here read 161 while the marble ran and 50 before and after.
STOP_SQUARE_CORNER = (2200, 964, 2212, 976)
STOP_SQUARE_MIN_BLUE = 105.0


def button_shows_stop(png_bytes: bytes) -> bool:
    """True while the play button is the stop square, i.e. a marble is still running."""
    from PIL import Image, ImageStat

    corner = Image.open(io.BytesIO(png_bytes)).convert("RGB").crop(STOP_SQUARE_CORNER)
    return ImageStat.Stat(corner).mean[2] > STOP_SQUARE_MIN_BLUE


def _near_white_mask(png_bytes: bytes) -> Any:
    from PIL import Image, ImageChops

    board = Image.open(io.BytesIO(png_bytes)).convert("RGB").crop(FINISH_BURST_BOARD)
    red, green, blue = board.split()
    darkest = ImageChops.darker(ImageChops.darker(red, green), blue)
    return darkest.point(lambda v: 255 if v > FRAME_WHITE_MIN_CHANNEL else 0)


def _added_white(before_png: bytes, frame_png: bytes) -> Any:
    from PIL import ImageChops

    return ImageChops.subtract(_near_white_mask(frame_png), _near_white_mask(before_png))


def new_white_pixels(before_png: bytes, frame_png: bytes) -> int:
    """Board pixels near-white in `frame_png` that were not near-white before play."""
    return _added_white(before_png, frame_png).histogram()[255]


def _count_sparkles(added: Any) -> int:
    width = added.width
    todo = {m.start() for m in re.finditer(b"\xff", added.tobytes())}
    sparkles = 0
    while todo:
        stack = [todo.pop()]
        xs: list[int] = []
        ys: list[int] = []
        while stack:
            i = stack.pop()
            y, x = divmod(i, width)
            xs.append(x)
            ys.append(y)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    nx = x + dx
                    j = i + dy * width + dx
                    if 0 <= nx < width and j in todo:
                        todo.remove(j)
                        stack.append(j)
        area = len(xs)
        w = max(xs) - min(xs) + 1
        h = max(ys) - min(ys) + 1
        if (
            area in SPARKLE_AREA
            and area >= SPARKLE_MIN_FILL * w * h
            and max(w, h) <= SPARKLE_MAX_ASPECT * min(w, h)
        ):
            sparkles += 1
    return sparkles


def new_sparkles(before_png: bytes, frame_png: bytes) -> int:
    """Separate sparkle-sized spots of white in `frame_png` that were not white before play."""
    return _count_sparkles(_added_white(before_png, frame_png))


def _board_luminance(png_bytes: bytes) -> Any:
    from PIL import Image

    return Image.open(io.BytesIO(png_bytes)).convert("L").crop(FINISH_BURST_BOARD)


def _brightened(before: Any, frame: Any) -> Any:
    from PIL import ImageChops

    return ImageChops.subtract(frame, before).point(lambda v: 255 if v > GLOW_MIN_RISE else 0)


def peak_glow(before_png: bytes, frames: Sequence[bytes]) -> int:
    """Most board pixels, in any frame but the last, brighter than before play and
    not still brighter in the last frame: light that came and went."""
    from PIL import ImageChops

    if len(frames) < 2:
        return 0
    before = _board_luminance(before_png)
    stays = _brightened(before, _board_luminance(frames[-1]))
    return max(
        ImageChops.subtract(_brightened(before, _board_luminance(f)), stays).histogram()[255]
        for f in frames[:-1]
    )


class FinishStatus(StrEnum):
    FINISHED = "finished"
    NOT_FINISHED = "not_finished"
    UNJUDGED = "unjudged"


@dataclass(frozen=True)
class FinishReading:
    status: FinishStatus
    peak_new_white: int
    frames: int
    reason: str
    peak_sparkles: int = 0
    peak_glow: int = 0
    # False only when the stop square showed in no frame: play never started (s59-t34).
    started: bool = True


def judge_finish(before_png: bytes, frames: Sequence[bytes]) -> FinishReading:
    """Judge one play run from the frame before play and the frames captured after it.

    UNJUDGED, never NOT_FINISHED, when the stop square never showed (play never
    started, and `started` is False) or still shows on the last frame (the run had
    not ended): a run that did not happen is not a miss. The burst is judged by its
    sparkle count, not its white pixels, which a switch's lever also adds (s49-t1),
    or by light that comes and goes, which the pastel celebration makes (s53-t5).
    """
    stops = [button_shows_stop(f) for f in frames]
    added = [_added_white(before_png, f) for f in frames]
    peak = max((a.histogram()[255] for a in added), default=0)
    n = len(frames)
    if not any(stops):
        return FinishReading(
            FinishStatus.UNJUDGED, peak, n, "the stop square never showed", started=False
        )
    if stops[-1]:
        return FinishReading(FinishStatus.UNJUDGED, peak, n, "the run had not ended")
    sparkles = max(_count_sparkles(a) for a in added)
    glow = peak_glow(before_png, frames)
    if sparkles >= FINISH_SPARKLES_MIN:
        return FinishReading(FinishStatus.FINISHED, peak, n, "sparkle burst", sparkles, glow)
    if glow >= FINISH_GLOW_MIN_PIXELS:
        return FinishReading(FinishStatus.FINISHED, peak, n, "glow burst", sparkles, glow)
    return FinishReading(FinishStatus.NOT_FINISHED, peak, n, "no burst", sparkles, glow)


# How the play run is watched. Frames are captured back to back (a capture
# alone takes ~0.5-1.3 s on this AVD, s42-t5), so the ~1 s burst is caught near
# its peak rather than by its tail. The run counts as over once the stop square
# has shown and then PLAY_QUIET_FRAMES frames in a row show no stop square and
# no change from the frame before. Quiet frames before the square first shows
# do not count, so a slow start cannot end the watch; a run whose square never
# shows within PLAY_START_FRAMES frames ends there, and `judge_finish` calls it
# UNJUDGED. The time bound stops a marble that rolls forever from hanging the
# harness; a run cut off by it is usually UNJUDGED, since its last frame still
# shows the stop square, but if the square had cleared it is judged normally.
# The frame cap is a second bound that does not depend on the clock moving: 60 s
# at the fastest capture rate seen is ~130 frames.
PLAY_QUIET_FRAMES = 3
PLAY_QUIET_LIMIT = 0.05  # mean channel difference (0-255) below which two frames are "unchanged"
PLAY_MAX_SECONDS = 60.0
PLAY_MAX_FRAMES = 150
# Every live run so far showed the square from the first frame (s42-t5).
PLAY_START_FRAMES = 5


def watch_play_run(
    ctx: AdbContext,
    *,
    max_seconds: float = PLAY_MAX_SECONDS,
    max_frames: int = PLAY_MAX_FRAMES,
) -> tuple[bytes, list[bytes]]:
    """Capture the frame before play, press play, and capture until the run is over.

    Returns (before, frames) for `judge_finish`. `watch_play_run_timed` also
    returns the clock.
    """
    before, frames, _ = watch_play_run_timed(ctx, max_seconds=max_seconds, max_frames=max_frames)
    return before, frames


def watch_play_run_timed(
    ctx: AdbContext,
    *,
    max_seconds: float = PLAY_MAX_SECONDS,
    max_frames: int = PLAY_MAX_FRAMES,
) -> tuple[bytes, list[bytes], PlayClock]:
    """`watch_play_run`, and when the play tap and each frame happened (s58-t49).

    The clock is `probe_finish_frames.watch`'s (s55-t59): seconds on `ctx.clock`
    from the moment the before-play capture returned; `tap_time` is when the
    play tap returned and `frame_times[n]` when frame n's capture returned, one
    per frame in the list.
    """
    before = capture_png(ctx, what="before play")
    origin = ctx.clock()
    tap(ctx, PLAY_BUTTON_SAMPLE_CENTER)
    start = ctx.clock()
    last = frame_fingerprint(before)
    frames: list[bytes] = []
    stamps: list[float] = []
    quiet = 0
    started = False
    while ctx.clock() - start < max_seconds and len(frames) < max_frames:
        png = capture_png(ctx, what=f"after play {len(frames)}")
        stamps.append(ctx.clock())
        frames.append(png)
        fingerprint = frame_fingerprint(png)
        stop = button_shows_stop(png)
        started = started or stop
        # Counted only once the stop square has shown and cleared: the square
        # itself is too small a change to break a run of "still" frames, so a
        # count kept across it would end the watch on the first frame after.
        still = frame_difference(last, fingerprint) < PLAY_QUIET_LIMIT
        quiet = quiet + 1 if started and still and not stop else 0
        last = fingerprint
        if quiet >= PLAY_QUIET_FRAMES or (not started and len(frames) >= PLAY_START_FRAMES):
            break
    clock = PlayClock(
        tap_time=round(start - origin, 3),
        frame_times=tuple(round(t - origin, 3) for t in stamps),
    )
    return before, frames, clock
