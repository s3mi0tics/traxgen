"""Does waiting out the emulator's post-boot overlay change stop GraviTrax closing itself? (s59-t35)

    uv run python -m scripts.probe_launch_settle --per-arm 5 --dry-run
    caffeinate -di uv run python -m scripts.probe_launch_settle --per-arm 5
    uv run python -m scripts.probe_launch_settle --census screenshots/device_evidence

A few seconds after boot, the emulator enables its Pixel 6 overlays over adb
(`cmd overlay enable-exclusive ... emulation.pixel_6`). Android then changes
the global configuration's asset paths (`Config changes=80000000`) and
relaunches every activity alive at that moment. GraviTrax's manifest does not
cover that change (its `configChanges` is 0x40003fff), and the app closes
itself when relaunched (cause A1,
`allostatik/knowledge/docs/s59-dead-boot-causes.md`). The account, the
settle condition and the declared outcomes are in
`allostatik/knowledge/docs/s59-launch-settle.md`.

Each boot runs in `scripts.emulator.session()`: kill, cold boot, device checks,
and a kill at the end. The "today" arm then launches as the harness does
(`reset_to_main_menu`). The "settled" arm first polls the phone's log until the
asset-path change has followed the emulator's overlay requests. Every boot
saves the phone's log and counts, from its lines, GraviTrax's relaunch and its
self-close. `--census` runs the same counting over saved evidence files.

The probe kills any running emulator, so it refuses while `scripts.night` runs.
It never rotates the display; its only adb calls of its own are `logcat -d`.

Path: traxgen/scripts/probe_launch_settle.py
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import time
from collections.abc import Callable, Iterable
from contextlib import AbstractContextManager
from dataclasses import asdict, dataclass
from datetime import datetime
from functools import partial
from pathlib import Path

from scripts.emulator import EmulatorLifecycleError, session
from traxgen.android import (
    DEFAULT_PACKAGE,
    DEFAULT_SCREENSHOT_DIR,
    AdbContext,
    AndroidAutomationError,
    _run_adb_binary,
    reset_to_main_menu,
)

TODAY = "today"
SETTLED = "settled"
ARMS = (TODAY, SETTLED)

DEFAULT_OUT = DEFAULT_SCREENSHOT_DIR / "launch_settle"
# The settle poll reads only the two tags it needs, so a poll stays small at
# the moment the phone is busiest. The full dump is the one evidence files hold.
SETTLE_LOG_ARGS = ("logcat", "-d", "-s", "adbd:I", "ActivityTaskManager:I")
FULL_LOG_ARGS = ("logcat", "-d", "-b", "all")
LOG_TIMEOUT = 30.0
SETTLE_INTERVAL = 1.0
# The slowest change on record came 68 s after the boot checks (20261124-064416).
SETTLE_TIMEOUT = 120.0
MINUTES_PER_BOOT = 1.5
NIGHT_PATTERN = r"scripts\.night( |$)"

OVERLAY_REQUEST = "cmd overlay enable-exclusive"
ASSETS_PATHS = 0x80000000  # ActivityInfo.CONFIG_ASSETS_PATHS
RELAUNCH_LINE = "com.unity3d.player.UnityPlayerActivity,handleRelaunchActivity"
LAUNCH_REQUEST = f"monkey -p {DEFAULT_PACKAGE} "

_LINE = re.compile(r"^(\d\d-\d\d \d\d:\d\d:\d\d\.\d{3})\s+(\d+)\s+\d+\s+[VDIWEF]\s+(.*)$")
_CONFIG = re.compile(r"ActivityTaskManager: Config changes=([0-9a-f]+) ")
_PROC_START = re.compile(r"am_proc_start: \[\d+,(\d+),\d+," + re.escape(DEFAULT_PACKAGE) + ",")
_ACTIVITY_START = re.compile(r"wm_restart_activity: \[[^\]]*" + re.escape(DEFAULT_PACKAGE) + "/")
_SIGNAL = re.compile(r"Process\s*: Sending signal\. PID: (\d+) SIG: 9")


@dataclass(frozen=True, slots=True)
class LogLine:
    index: int  # line number in the dump; the dump's order, not the phone's clock
    stamp: str  # "MM-DD HH:MM:SS.mmm"
    pid: int
    text: str


@dataclass(frozen=True, slots=True)
class LaunchCount:
    """What one boot's phone log says about GraviTrax's launch."""

    relaunches: int  # `UnityPlayerActivity,handleRelaunchActivity` lines
    self_closes: int  # `SIG: 9` lines a GraviTrax process sent to itself
    # Did GraviTrax's activity start before the asset-path change that follows
    # the emulator's overlay requests? None when the log lacks either line.
    activity_before_change: bool | None
    # Seconds from the harness's `monkey` launch request to that change.
    change_after_launch_request: float | None


@dataclass(frozen=True, slots=True)
class SettleWait:
    seconds: float
    timed_out: bool
    polls: int
    read_failures: int


@dataclass(frozen=True, slots=True)
class BootResult:
    boot: int
    arm: str
    settle: SettleWait | None  # None in the today arm, or when the boot failed first
    menu: bool  # the main menu came
    error: str | None
    log: str | None  # the saved phone log
    count: LaunchCount | None  # None when the log could not be read


def parse_log(text: str) -> list[LogLine]:
    """The logcat lines of `text`, in dump order; an evidence file's other lines are skipped."""
    lines = []
    for index, raw in enumerate(text.splitlines(), 1):
        if match := _LINE.match(raw):
            lines.append(LogLine(index, match.group(1), int(match.group(2)), match.group(3)))
    return lines


def _is_assets_change(line: LogLine) -> bool:
    match = _CONFIG.search(line.text)
    return match is not None and bool(int(match.group(1), 16) & ASSETS_PATHS)


def settle_line(lines: list[LogLine]) -> LogLine | None:
    """The asset-path change after the emulator's first overlay request, or None."""
    request = next((line for line in lines if OVERLAY_REQUEST in line.text), None)
    if request is None:
        return None
    return next((ln for ln in lines if ln.index > request.index and _is_assets_change(ln)), None)


def _seconds(start: str, end: str) -> float:
    # Year 2000 is a leap year, so a 02-29 stamp parses.
    fmt = "%Y-%m-%d %H:%M:%S.%f"
    delta = datetime.strptime(f"2000-{end}", fmt) - datetime.strptime(f"2000-{start}", fmt)
    return delta.total_seconds()


def count_launch(lines: list[LogLine]) -> LaunchCount:
    """Count GraviTrax's relaunches and self-closes; place its activity start against the change."""
    app_pids = {int(m.group(1)) for line in lines if (m := _PROC_START.search(line.text))}
    self_closes = 0
    for line in lines:
        match = _SIGNAL.search(line.text)
        # Only a kill the app sends itself: a force-stop's kill comes from system_server.
        if match and int(match.group(1)) == line.pid and line.pid in app_pids:
            self_closes += 1
    change = settle_line(lines)
    activity = next((line for line in lines if _ACTIVITY_START.search(line.text)), None)
    request = next((line for line in lines if LAUNCH_REQUEST in line.text), None)
    return LaunchCount(
        relaunches=sum(RELAUNCH_LINE in line.text for line in lines),
        self_closes=self_closes,
        activity_before_change=(
            None if change is None or activity is None else activity.index < change.index
        ),
        change_after_launch_request=(
            None if change is None or request is None else _seconds(request.stamp, change.stamp)
        ),
    )


# --- The settle wait ----------------------------------------------------------


def wait_for_settle(
    read: Callable[[], str],
    *,
    timeout: float = SETTLE_TIMEOUT,
    interval: float = SETTLE_INTERVAL,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> SettleWait:
    """Poll the phone's log until the asset-path change follows the overlay requests."""
    start = clock()
    polls = failures = 0
    while True:
        polls += 1
        try:
            text = read()
        except AndroidAutomationError:
            # A phone too busy to answer is not settled; the bound still holds.
            failures += 1
            text = ""
        if settle_line(parse_log(text)) is not None:
            return SettleWait(clock() - start, False, polls, failures)
        if clock() - start >= timeout:
            return SettleWait(clock() - start, True, polls, failures)
        sleep(interval)


# --- The live probe -----------------------------------------------------------


def plan(per_arm: int) -> list[str]:
    """ABBA order (today, settled, settled, today, ...): a drift hits both arms alike."""
    order: list[str] = []
    for i in range(per_arm):
        order += [TODAY, SETTLED] if i % 2 == 0 else [SETTLED, TODAY]
    return order


def read_log(ctx: AdbContext, args: tuple[str, ...]) -> bytes:
    """The phone's log through the pinned serial."""
    return _run_adb_binary(ctx, *args, timeout=LOG_TIMEOUT)


def _describe(exc: BaseException) -> str:
    notes = getattr(exc, "__notes__", ())
    return "; ".join([f"{type(exc).__name__}: {exc}", *notes])[:400]


def run_boot(
    index: int,
    arm: str,
    *,
    session_fn: Callable[[], AbstractContextManager[AdbContext]],
    launch_fn: Callable[[AdbContext], object],
    read: Callable[[AdbContext, tuple[str, ...]], bytes],
    out_dir: Path,
    settle_timeout: float = SETTLE_TIMEOUT,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> BootResult:
    """One cold boot: settle (settled arm only), launch, then save and count the phone's log."""
    settle = None
    try:
        with session_fn() as ctx:
            if arm == SETTLED:
                settle = wait_for_settle(
                    lambda: read(ctx, SETTLE_LOG_ARGS).decode("utf-8", "replace"),
                    timeout=settle_timeout,
                    clock=clock,
                    sleep=sleep,
                )
            error = None
            try:
                launch_fn(ctx)
            except AndroidAutomationError as exc:
                error = _describe(exc)
            try:
                raw = read(ctx, FULL_LOG_ARGS)
            except AndroidAutomationError as exc:
                both = "; ".join(filter(None, [error, f"log not read: {_describe(exc)}"]))
                return BootResult(index, arm, settle, error is None, both, None, None)
            path = out_dir / f"boot{index:02d}-{arm}.log"
            path.write_bytes(raw)
            count = count_launch(parse_log(raw.decode("utf-8", "replace")))
            return BootResult(index, arm, settle, error is None, error, str(path), count)
    except EmulatorLifecycleError as exc:
        return BootResult(index, arm, settle, False, f"boot: {_describe(exc)}", None, None)


def result_line(result: BootResult) -> str:
    """One printed line per boot."""
    settle = "-"
    if result.settle is not None:
        settle = f"{result.settle.seconds:.1f}s" + (" TIMED OUT" if result.settle.timed_out else "")
    count = result.count
    counted = (
        f"relaunches {count.relaunches}  self-closes {count.self_closes}  "
        f"activity before change: {count.activity_before_change}"
        if count
        else "no log"
    )
    return (
        f"boot {result.boot:02d} {result.arm:8} settle {settle}  "
        f"menu {'yes' if result.menu else 'NO'}  {counted}"
        + (f"  error: {result.error}" if result.error else "")
    )


def run_probe(
    order: list[str],
    boot_fn: Callable[[int, str], BootResult],
    *,
    out_dir: Path,
    out: Callable[[str], None] = print,
) -> list[BootResult]:
    """Run the boots in `order`; `probe.json` is rewritten after each one."""
    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[BootResult] = []
    for index, arm in enumerate(order, 1):
        out(f"boot {index:02d} of {len(order)}: {arm}")
        result = boot_fn(index, arm)
        results.append(result)
        out(result_line(result))
        payload = {"order": order, "boots": [asdict(r) for r in results]}
        (out_dir / "probe.json").write_text(json.dumps(payload, indent=2))
    return results


def summarize(results: list[BootResult]) -> list[str]:
    """Per arm: boots, relaunched, closed itself, menu came, and the settle times."""
    lines = []
    for arm in ARMS:
        boots = [r for r in results if r.arm == arm]
        counted = [r.count for r in boots if r.count is not None]
        line = (
            f"{arm:8} boots {len(boots)}  "
            f"relaunched {sum(c.relaunches > 0 for c in counted)}/{len(counted)}  "
            f"closed itself {sum(c.self_closes > 0 for c in counted)}/{len(counted)}  "
            f"menu came {sum(r.menu for r in boots)}/{len(boots)}"
        )
        waits = [r.settle for r in boots if r.settle is not None]
        if waits:
            seconds = [w.seconds for w in waits]
            line += (
                f"  settle median {statistics.median(seconds):.1f}s max {max(seconds):.1f}s"
                f"  timed out {sum(w.timed_out for w in waits)}"
            )
        lines.append(line)
    return lines


def verdict(results: list[BootResult]) -> str:
    """The outcome the launch-settle doc declared before any run, read off the counts."""
    timed_out = [r.boot for r in results if r.settle is not None and r.settle.timed_out]
    if timed_out:
        return f"PROBE BROKEN: the settle wait timed out in boots {timed_out}; fix the log read"
    counted = [(r.boot, r.arm, r.count) for r in results if r.count is not None]
    today = [c for _, arm, c in counted if arm == TODAY]
    settled = [(boot, c) for boot, arm, c in counted if arm == SETTLED]
    if not today or not settled:
        return "INCONCLUSIVE: an arm has no boot with a readable log"
    settled_hit = [(boot, c.activity_before_change) for boot, c in settled if c.relaunches]
    if settled_hit:
        return (
            f"FIX FAILS: {len(settled_hit)}/{len(settled)} settled boots relaunched "
            f"(boot, activity before change): {settled_hit}"
        )
    disagree = [
        boot
        for boot, _, c in counted
        if c.activity_before_change is not None and (c.relaunches > 0) != c.activity_before_change
    ]
    if disagree:
        return f"MECHANISM DISAGREES: relaunch and start order differ in boots {disagree}"
    today_hit = sum(c.relaunches > 0 for c in today)
    if not today_hit:
        return f"INCONCLUSIVE: no today boot relaunched (0/{len(today)}); the race did not happen"
    return f"FIX HOLDS: today relaunched {today_hit}/{len(today)}, settled 0/{len(settled)}"


def night_running(run: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run) -> bool:
    """True when `scripts.night` runs: the probe's first kill would end the night's emulator."""
    found = run(["pgrep", "-f", NIGHT_PATTERN], capture_output=True, text=True, check=False)
    return bool(found.stdout.strip())


def dry_run_lines(order: list[str], out_dir: Path, settle_timeout: float) -> list[str]:
    """The plan and its estimated time, printed before a run and alone by --dry-run."""
    per_arm = order.count(TODAY)
    return [
        f"plan: {len(order)} cold boots, {per_arm} per arm, in this order: {' '.join(order)}",
        "each boot: kill, cold boot and device checks (scripts.emulator.session); "
        "settled arm only: wait for the settle; force-stop, launch and main-menu wait "
        "(reset_to_main_menu); save the phone log; kill",
        f"settle: poll `adb {' '.join(SETTLE_LOG_ARGS)}` every {SETTLE_INTERVAL:.0f} s until a "
        f"`Config changes=` line with bit 0x{ASSETS_PATHS:08x} follows the emulator's "
        f"`{OVERLAY_REQUEST}` requests; after {settle_timeout:.0f} s, launch anyway and record it",
        f"estimated time: {len(order) * MINUTES_PER_BOOT:.0f} min "
        f"({MINUTES_PER_BOOT} min per boot); "
        "a boot whose menu never comes adds about 1 min (the 90 s menu wait)",
        "it kills any running emulator first: never while a night or a render is running",
        f"output: {out_dir}/",
    ]


# --- The census over saved evidence -------------------------------------------


@dataclass(frozen=True, slots=True)
class CensusBoot:
    file: str  # the boot's last evidence file, which holds its longest log
    files: int
    count: LaunchCount


def census(paths: Iterable[Path]) -> tuple[list[CensusBoot], list[str]]:
    """One count per boot across evidence files, and the files whose log holds no GraviTrax launch.

    A boot is keyed by its first GraviTrax `am_proc_start` line, which every
    file of the same boot repeats.
    """
    files: dict[str, list[str]] = {}
    counts: dict[str, LaunchCount] = {}
    no_launch: list[str] = []
    for path in sorted(paths):
        lines = parse_log(path.read_bytes().decode("utf-8", "replace"))
        start = next((line for line in lines if _PROC_START.search(line.text)), None)
        if start is None:
            no_launch.append(path.name)
            continue
        key = f"{start.stamp} {start.text}"
        files.setdefault(key, []).append(path.name)
        counts[key] = count_launch(lines)  # files sort by time, so the last one wins
    rows = [CensusBoot(names[-1], len(names), counts[key]) for key, names in files.items()]
    return rows, no_launch


def census_lines(rows: list[CensusBoot], no_launch: list[str]) -> list[str]:
    """Relaunches and self-closes, split by whether the activity started before the change."""
    lines = [
        f"boots with a GraviTrax launch in the log: {len(rows)} "
        f"(files with no launch in the log: {len(no_launch)})"
    ]
    for side, label in (
        (True, "activity started before the change"),
        (False, "activity started after the change"),
        (None, "change or overlay requests not in the log"),
    ):
        group = [r for r in rows if r.count.activity_before_change is side]
        lines.append(
            f"{label}: {len(group)} boots; "
            f"relaunched {sum(r.count.relaunches > 0 for r in group)}; "
            f"closed itself {sum(r.count.self_closes > 0 for r in group)}"
        )
    waits = sorted(
        r.count.change_after_launch_request
        for r in rows
        if r.count.change_after_launch_request is not None
    )
    if waits:
        lines.append(
            f"change came after the launch request: median {statistics.median(waits):+.1f} s, "
            f"range {waits[0]:+.1f} to {waits[-1]:+.1f} s, over {len(waits)} boots"
        )
    for row in rows:
        c = row.count
        lines.append(
            f"  {row.file} ({row.files} files): relaunches {c.relaunches}, self-closes "
            f"{c.self_closes}, activity before change {c.activity_before_change}, change after "
            f"launch request {c.change_after_launch_request}"
        )
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--per-arm", type=int, default=5, help="cold boots per arm (default 5)")
    parser.add_argument("--dry-run", action="store_true", help="print the plan and the time only")
    parser.add_argument("--out", type=Path, help="default: screenshots/launch_settle/<stamp>")
    parser.add_argument("--settle-timeout", type=float, default=SETTLE_TIMEOUT)
    parser.add_argument("--census", type=Path, metavar="DIR", help="count saved evidence files")
    args = parser.parse_args(argv)

    if args.census:
        rows, no_launch = census(args.census.glob("*.txt"))
        for line in census_lines(rows, no_launch):
            print(line)
        return 0

    order = plan(args.per_arm)
    out_dir = args.out or DEFAULT_OUT / datetime.now().strftime("%Y%m%d-%H%M%S")
    for line in dry_run_lines(order, out_dir, args.settle_timeout):
        print(line)
    if args.dry_run:
        return 0
    if night_running():
        print("REFUSED: scripts.night is running; this probe's first kill would end its emulator")
        return 2
    boot_fn = partial(
        run_boot,
        session_fn=session,
        launch_fn=partial(reset_to_main_menu, timeout_frame_dir=out_dir),
        read=read_log,
        out_dir=out_dir,
        settle_timeout=args.settle_timeout,
    )
    results = run_probe(order, boot_fn, out_dir=out_dir)
    for line in summarize(results):
        print(line)
    print(verdict(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
