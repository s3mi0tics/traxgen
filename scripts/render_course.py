"""CLI: drive the GraviTrax app to render a share code and screenshot the result.

Usage:

    uv run python -m scripts.render_course X3WEQ6F296
    uv run python -m scripts.render_course MT756NLLMI --name invalid_disconnected_rail
    uv run python -m scripts.render_course HKN3ZZYUI7 --no-cleanup --typed --no-disclaimer
    uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-placement
    uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-placement --detect-finish

The course opens from its share link (s43); `--typed` uses the old route that
types the code into the app's share-code field.

Preconditions (without --fresh):
    - Android emulator (AVD: traxgen_m6c) is running and booted
    - GraviTrax app is launched and showing the main menu

`--fresh` removes both preconditions: it kills any running emulator, cold-boots
the AVD, relaunches the app and waits until the main menu is recognised on
screen, renders, and tears the emulator down again on every exit route. That is
the end-to-end unit -- one run, from nothing to nothing (s32, 2026-09-07).
`--reset-first` is the middle of that on an emulator you keep up yourself.

Either way the app is reset before the render, so a failed first attempt gets
a second one in the same boot, from a fresh relaunch (s53-t1). The first launch
after a cold boot failed 7 of 7 times on 2026-11-24 while a same-boot retry
worked 3 of 3 (#21); `probe_finish_frames` has retried this way since s41.
Without a reset there is one attempt: a retry would start from whatever screen
the failure left.

Output:
    - stdout: the screenshot path, newline-terminated
    - stderr: progress messages
    - a JSON sidecar, `<name>.json` beside the screenshot (s57-t5, plan item 16):
      the share code, the course file and its sha256, the app version, the
      play-button reading, the finish verdict with its trail ends and burst, the
      label (verified / unverified valid / rejected, s57-t21) and its
      goal-hidden and switch-one-marble marks (s59-t27), the menu arrivals,
      every failed attempt, timestamps, the exit code and, on a failure, why.
      Every run with a well-formed code writes one, failures included, so a
      share code no longer lives only in terminal output (#52). Its path comes
      from --screenshot-dir, resolved, never from the working directory. Path
      printed to stderr as `sidecar saved:`.
    - with --fresh, a run that fails also leaves the phone's memory report and
      log in screenshots/device_evidence/, saved before the teardown wipes them
      (the path is printed to stderr as `device evidence saved: ...`)

Exit codes:
    0  success
    1  bad arguments / missing emulator
    2  reserved by argparse
    3  automation failure during the render flow (every attempt failed)
    4  a known control code rendered, but not as it always does (plan item 18):
       its screenshot hash differs, or its play button read inactive

Path: traxgen/scripts/render_course.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from scripts.chime import chime
from scripts.emulator import menu_arrival_record
from scripts.night_coverage import GOAL_HIDDEN, SWITCH_ONE_MARBLE
from traxgen.android import (
    DEFAULT_SCREENSHOT_DIR,
    AdbContext,
    AndroidAutomationError,
    MenuArrival,
    PolledStep,
    RenderResult,
    check_control,
    read_app_version,
    render_course,
    resolve_context,
)
from traxgen.domain import Course
from traxgen.parser import parse_course
from traxgen.track_graph import check_course
from traxgen.trail import RunLabel, TrailReading, decide_finish, label_run, read_run

# Tries per render when the app is reset first: one, plus a same-boot retry (#21).
ATTEMPTS = 2

# Bumped when a sidecar field changes meaning or goes away; adding one does not.
SIDECAR_VERSION = 1

# What a reader of the sidecar might want and `render_course` does not hand
# back, so this script cannot record it (tap_time and frame_times were here
# until s58-t49). Named in every sidecar so an absent field reads as "never
# measured", not as "nothing happened".
NOT_EXPOSED = (
    "frame of a failed attempt: only a refused screen's error carries its path",
)


def _now() -> str:
    """The current time, UTC, ISO 8601 to the millisecond."""
    return datetime.now(UTC).isoformat(timespec="milliseconds")


@dataclass
class RunRecord:
    """Everything one run of this script measured; written as its JSON sidecar."""

    code: str
    name: str
    route: str  # "link" | "typed"
    fresh: bool
    reset_first: bool
    detect_placement: bool
    detect_finish: bool
    started_at: str
    course: dict[str, object] | None = None  # path, sha256, bytes; None without --course
    app_version: str | None = None
    app_version_error: str | None = None  # why app_version is None, when it is
    menu_arrivals: list[dict[str, object]] = field(default_factory=list)
    failed_attempts: list[dict[str, object]] = field(default_factory=list)
    # One entry per polled step of the load, in order, each written as it ends,
    # success or timeout (s58-t32): step, seconds waited, polls, outcome. Sidecars
    # written before s58-t32 lack the key; read it with `.get("polled_steps", [])`.
    polled_steps: list[dict[str, object]] = field(default_factory=list)
    screenshot: str | None = None
    play_frames: list[str] | None = None
    # When play was tapped and each frame after it was taken (s58-t49), seconds
    # from the before-play capture, the clock `probe_finish_frames` uses. Null and
    # empty when play never ran; sidecars before s58-t49 lack both keys, so read
    # them with `.get("tap_time")` and `.get("frame_times", [])`.
    tap_time: float | None = None
    frame_times: list[float] = field(default_factory=list)
    play_button: str | None = None
    finish: dict[str, object] | None = None
    control_problems: list[str] = field(default_factory=list)
    exit_code: int | None = None  # None only when a bug escaped the run
    failure: str | None = None
    finished_at: str | None = None
    sidecar_version: int = SIDECAR_VERSION
    not_exposed: list[str] = field(default_factory=lambda: list(NOT_EXPOSED))

    def write(self, path: Path) -> None:
        """Write the record as indented JSON, creating the directory if needed."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=2) + "\n")


def sidecar_path(screenshot_dir: Path, name: str) -> Path:
    """Where a run's sidecar goes: beside its screenshot, whatever the working directory."""
    return screenshot_dir.resolve() / f"{name}.json"


def _error_record(exc: BaseException) -> dict[str, object]:
    """An exception as the sidecar records it: type, message, notes, and what it carries.

    A refused screen carries the frame it refused, which screen it matched and
    how close (`RefusedScreenError`); those are kept, so the frame can be found
    and the threshold's calibration data is not lost.
    """
    record: dict[str, object] = {
        "type": type(exc).__name__,
        "message": str(exc),
        "notes": list(getattr(exc, "__notes__", ())),
    }
    for key in ("path", "screen", "distance", "threshold"):
        value = getattr(exc, key, None)
        if value is not None:
            record[key] = str(value) if isinstance(value, Path) else value
    return record


def _trail_of(result: RenderResult, course: Course | None) -> TrailReading | None:
    """The run's trail reading: re-read from the saved before and last frames with the
    course (`trail.read_run`, so a goal drawn under the route reads 'cannot tell' rather
    than refused), else the one the render returned. Only those two frames are kept,
    so the earlier-frames check has nothing to read here (s57-t21)."""
    if course is None or result.play_frames is None:
        return result.trail
    before, last = result.play_frames
    try:
        return read_run(before.read_bytes(), [last.read_bytes()], course)
    except OSError:
        return result.trail


def _label(result: RenderResult, course: Course | None) -> RunLabel | None:
    """Verified, unverified valid or rejected (`trail.label_run`); None if not read."""
    if result.finish is None:
        return None
    rules = check_course(course) if course is not None else None
    return label_run(
        _trail_of(result, course), result.finish, placement=result.placement, rules=rules
    )


def _finish_record(
    result: RenderResult, course: Course | None = None
) -> dict[str, object] | None:
    """The finish verdict, where it came from, the label and its marks, the trail ends
    and the burst; None if not read.

    The marks are read as `deliver.judge` reads them (s59-t27): `goal_hidden` from the
    label, `switch_one_marble` from the track rules' verdict, null when no course file
    was given and so no rules ran. Sidecars before s59-t27 lack both keys."""
    if result.finish is None:
        return None
    burst = result.finish
    trail = _trail_of(result, course)
    status, source = decide_finish(trail, burst)
    rules = check_course(course) if course is not None else None
    labelled = label_run(trail, burst, placement=result.placement, rules=rules)
    return {
        "status": status.value,
        "source": source,
        "label": labelled.label.value,
        "label_reason": labelled.reason,
        "label_burst": labelled.burst,
        GOAL_HIDDEN: labelled.goal_hidden,
        SWITCH_ONE_MARBLE: None if rules is None else rules.switch_one_marble,
        "burst_disagrees": status is not burst.status,
        "burst": {
            "status": burst.status.value,
            "reason": burst.reason,
            "frames": burst.frames,
            "peak_sparkles": burst.peak_sparkles,
            "peak_glow": burst.peak_glow,
            "peak_new_white": burst.peak_new_white,
        },
        "trail": None if trail is None else {
            "finished": trail.finished,
            "reason": trail.reason,
            "ends": [
                {
                    "pad": e.pad,
                    "end": None if e.end is None else list(e.end),
                    "goal": None if e.goal is None else list(e.goal),
                    "distance_px": e.distance_px,
                    "in_goal": e.in_goal,
                    "pixels": e.pixels,
                    "heading": e.heading,
                }
                for e in trail.ends
            ],
        },
    }


def _read_version(ctx: AdbContext, record: RunRecord) -> None:
    """Record the installed app version; a failed read is recorded, never raised."""
    try:
        record.app_version = read_app_version(ctx)
    except Exception as exc:  # the sidecar must survive a device that does not answer
        record.app_version_error = f"{type(exc).__name__}: {exc}"
        return
    if record.app_version is None:
        record.app_version_error = "dumpsys package carried no versionName"


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        prog="render_course",
        description=(
            "Drive the Android emulator's GraviTrax app to render a share code "
            "and capture a screenshot. Without --fresh, requires the emulator to be "
            "running with the app at the main menu."
        ),
    )
    parser.add_argument(
        "code",
        help="10-character GraviTrax share code (e.g., HKN3ZZYUI7).",
    )
    parser.add_argument(
        "--name",
        default=None,
        help="Screenshot filename stem (no extension). Defaults to rendered_<code>.",
    )
    parser.add_argument(
        "--screenshot-dir",
        type=Path,
        default=DEFAULT_SCREENSHOT_DIR,
        help=f"Output directory (default: {DEFAULT_SCREENSHOT_DIR}).",
    )
    parser.add_argument(
        "--no-cleanup",
        action="store_true",
        help="Skip the back-out + delete-track cleanup. Leaves app at render screen.",
    )
    parser.add_argument(
        "--no-disclaimer",
        action="store_true",
        help=(
            "Skip the Load tracks disclaimer tap (with --typed only). Use after dismissed "
            "in current session."
        ),
    )
    parser.add_argument(
        "--detect-placement",
        # Deprecated alias, kept because the render door's Mac-side checkout is
        # updated only by a human (D090) and older watchers pass the old name.
        "--detect-validity",
        dest="detect_placement",
        action="store_true",
        help=(
            "After capture, classify the play button as active/inactive: every piece "
            "placed legally, not a finish (#57). --detect-validity is a deprecated alias."
        ),
    )
    parser.add_argument(
        "--detect-finish",
        action="store_true",
        help=(
            "After capture, press play and judge whether the marble finished "
            "(finished / not_finished / unjudged): by where each trail ends when "
            "--course is given and the course is on the standard square, else by the "
            "app's finish burst, which is a guess."
        ),
    )
    parser.add_argument(
        "--course",
        type=Path,
        help=(
            "The .course file the code was uploaded from. With --detect-finish, its "
            "launch pads and goals are where the trails are read (s53-t7)."
        ),
    )
    parser.add_argument(
        "--typed",
        action="store_true",
        help="Type the code into the share-code field instead of opening its share link.",
    )
    parser.add_argument(
        "--reset-first",
        action="store_true",
        help=(
            "Force-stop and relaunch the app, then wait until the main menu is recognised "
            "on screen before the first tap (bounded; no fixed settle)."
        ),
    )
    parser.add_argument(
        "--fresh",
        action="store_true",
        help=(
            "Kill any running emulator, cold-boot, render, and tear the emulator down "
            "afterwards whatever happens. Implies --reset-first."
        ),
    )
    parser.add_argument(
        "--no-sound",
        action="store_true",
        help="suppress the completion chime (for queues and unattended runs).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None, *, chime_fn: Callable[..., str] = chime) -> int:
    """Parse, render, then say out loud how it went. Returns a process exit code.

    The chime sits out here rather than inside `_run` so it fires on every exit
    path. A render that *failed* is the one most worth hearing about from the
    next room, so chiming on success alone would be silent exactly then.

    The teardown note is here for the same reason. `--fresh` owns the whole
    lifecycle and kills the emulator in `finally` (D072, "a render run ... ends
    with the emulator down"); every other mode runs on an emulator it did not
    boot, so it must not take one down that someone else is using. What it can
    do is stop the forgetting being anyone's job to remember.
    """
    args = _parse_args(argv)
    status = _run(args)
    if not args.fresh:
        print(
            "NOTE: the emulator is still up -- this run did not boot it, so it does not "
            "own the teardown. Bring it down with:\n"
            "  uv run python -m scripts.emulator kill",
            file=sys.stderr,
        )
    chime_fn(status == 0, enabled=not args.no_sound)
    return status


def _run(args: argparse.Namespace) -> int:
    """Render one code and write its sidecar on every exit. Returns a process exit code.

    A malformed code writes no sidecar: there is no code to record, and the
    file would be named after whatever the caller typed. A bug that escapes
    the run still leaves its record, with no exit code, before it propagates.
    """
    code = args.code.strip()
    if len(code) != 10 or not code.isalnum():
        print(
            f"error: expected 10-char alphanumeric code, got {args.code!r}",
            file=sys.stderr,
        )
        return 1

    name = args.name or f"rendered_{code}"
    record = RunRecord(
        code=code,
        name=name,
        route="typed" if args.typed else "link",
        fresh=args.fresh,
        reset_first=args.reset_first or args.fresh,
        detect_placement=args.detect_placement,
        detect_finish=args.detect_finish,
        started_at=_now(),
    )
    path = sidecar_path(args.screenshot_dir, name)
    try:
        status = _render(args, code, record)
    except BaseException as exc:
        record.failure = f"uncaught {type(exc).__name__}: {exc}"
        _save(record, path)
        raise
    record.exit_code = status
    _save(record, path)
    return status


def _save(record: RunRecord, path: Path) -> None:
    """Stamp the end time and write the sidecar; a failed write is printed, never raised."""
    record.finished_at = _now()
    try:
        record.write(path)
    except OSError as exc:
        print(f"sidecar NOT saved: {type(exc).__name__}: {exc}", file=sys.stderr)
        return
    print(f"sidecar saved: {path}", file=sys.stderr)


def _render(args: argparse.Namespace, code: str, record: RunRecord) -> int:
    """The render itself, filling `record` as it goes. Returns a process exit code."""
    course = None
    if args.course is not None:
        course_path = args.course.resolve()
        record.course = {"path": str(course_path), "sha256": None, "bytes": None}
        try:
            data = course_path.read_bytes()
            record.course["sha256"] = hashlib.sha256(data).hexdigest()
            record.course["bytes"] = len(data)
            course = parse_course(data)
        except Exception as exc:  # a file that does not parse must stop the run before boot
            print(f"error: cannot read --course {args.course}: {exc}", file=sys.stderr)
            record.failure = f"cannot read --course: {type(exc).__name__}: {exc}"
            return 1

    route = "typed into the share-code field" if args.typed else "opened by share link"
    print(f"rendering {code} via emulator, {route}...", file=sys.stderr)

    def render(ctx: AdbContext) -> RenderResult:
        return render_course(
            code,
            ctx=ctx,
            screenshot_dir=args.screenshot_dir,
            screenshot_name=args.name,
            cleanup=not args.no_cleanup,
            expect_disclaimer=not args.no_disclaimer,
            detect_placement=args.detect_placement,
            detect_finish=args.detect_finish,
            course=course,
            by_link=not args.typed,
            reset_first=args.reset_first or args.fresh,
            # Printed as the menu arrives, not with the result: a render that
            # fails after the wait must not take the wait's numbers with it (s37).
            on_menu=on_menu,
            on_step=on_step,
        )

    def on_step(step: PolledStep) -> None:
        record.polled_steps.append(step._asdict())

    def on_menu(arrival: MenuArrival) -> None:
        print(arrival.line(), file=sys.stderr)
        record.menu_arrivals.append(menu_arrival_record(arrival))

    def on_fail(attempt: int, exc: AndroidAutomationError) -> None:
        record.failed_attempts.append({"attempt": attempt, **_error_record(exc)})

    attempts = ATTEMPTS if (args.reset_first or args.fresh) else 1
    try:
        if args.fresh:
            # Imported here so a plain render never loads the emulator lifecycle.
            from scripts.emulator import EmulatorLifecycleError, session

            try:
                with session(out=lambda line: print(line, file=sys.stderr)) as ctx:
                    _read_version(ctx, record)
                    result = _attempt(
                        render, ctx, attempts, keep_evidence=_keep_evidence, on_fail=on_fail
                    )
            except EmulatorLifecycleError as exc:
                print(f"emulator lifecycle failed: {exc}", file=sys.stderr)
                record.failure = f"emulator lifecycle failed: {exc}"
                return 1
        else:
            ctx = resolve_context()
            _read_version(ctx, record)
            result = _attempt(render, ctx, attempts, on_fail=on_fail)
    except AndroidAutomationError as exc:
        print(f"render failed: {exc}", file=sys.stderr)
        for note in getattr(exc, "__notes__", ()):
            print(f"  {note}", file=sys.stderr)
        record.failure = f"render failed: {type(exc).__name__}: {exc}"
        return 3

    record.screenshot = str(result.screenshot)
    if result.play_frames is not None:
        record.play_frames = [str(p) for p in result.play_frames]
    if result.play_clock is not None:
        record.tap_time = result.play_clock.tap_time
        record.frame_times = list(result.play_clock.frame_times)
    record.play_button = result.placement
    record.finish = _finish_record(result, course)

    print(f"screenshot saved: {result.screenshot}", file=sys.stderr)
    if result.play_frames is not None:
        before, last = result.play_frames
        print(f"play frames saved: {before} {last}", file=sys.stderr)
    if result.placement is not None:
        print(f"play button: {result.placement}", file=sys.stderr)
    if result.finish is not None:
        f = result.finish
        trail = _trail_of(result, course)
        status, source = decide_finish(trail, f)
        print(f"finish: {status.value} ({source})", file=sys.stderr)
        labelled = _label(result, course)
        assert labelled is not None
        print(f"label: {labelled.line()}", file=sys.stderr)
        for end in trail.ends if trail is not None else ():
            where = (
                "no trail" if end.end is None
                else f"ends {end.distance_px} px from goal {end.goal}"
                + (", in goal" if end.in_goal else ", not in goal")
            )
            print(f"  trail, {end.pad}: {where}", file=sys.stderr)
        disagrees = status is not f.status
        print(
            f"  burst{' (disagrees)' if disagrees else ''}: {f.status.value}"
            f" ({f.peak_sparkles} sparkles, {f.peak_glow} glow px,"
            f" {f.peak_new_white} new white px, {f.frames} frames, {f.reason})",
            file=sys.stderr,
        )
    print(result.screenshot)
    problems = check_control(code, result)
    for problem in problems:
        print(f"CONTROL FAILED: {problem}", file=sys.stderr)
    record.control_problems = problems
    if problems:
        record.failure = "control failed: " + "; ".join(problems)
    return 4 if problems else 0


def _attempt(
    render: Callable[[AdbContext], RenderResult],
    ctx: AdbContext,
    attempts: int,
    *,
    keep_evidence: Callable[[AdbContext, str], None] = lambda ctx, reason: None,
    on_fail: Callable[[int, AndroidAutomationError], None] = lambda attempt, exc: None,
) -> RenderResult:
    """Render up to `attempts` times on one device; the last failure propagates.

    Only `AndroidAutomationError` is retried: anything else is a bug, and a
    retry would hide it. A failed attempt that is not the last prints its
    error and notes, and `keep_evidence` saves the phone's account before the
    next attempt's relaunch overwrites it. The last failure is left to the
    caller, and under `--fresh` to the session, which saves its own. Every
    failed attempt, the last included, goes to `on_fail` first.
    """
    for attempt in range(1, attempts + 1):
        if attempts > 1:
            print(f"attempt {attempt} of {attempts}", file=sys.stderr)
        try:
            result = render(ctx)
        except AndroidAutomationError as exc:
            on_fail(attempt, exc)
            if attempt == attempts:
                raise
            print(f"attempt {attempt} failed: {exc}", file=sys.stderr)
            for note in getattr(exc, "__notes__", ()):
                print(f"  {note}", file=sys.stderr)
            keep_evidence(ctx, f"render attempt {attempt}: {type(exc).__name__}: {exc}")
            continue
        if attempt > 1:
            print(f"passed on attempt {attempt}", file=sys.stderr)
        return result
    raise AssertionError("unreachable: attempts must be at least 1")


def _keep_evidence(ctx: AdbContext, reason: str) -> None:
    """Save the phone's memory report and log; a failed save is printed, never raised."""
    from scripts.emulator import save_device_evidence

    try:
        path = save_device_evidence(ctx, reason=reason)
    except Exception as exc:
        print(f"device evidence NOT saved: {type(exc).__name__}: {exc}", file=sys.stderr)
        return
    print(f"device evidence saved: {path}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
