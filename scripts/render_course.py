"""CLI: drive the GraviTrax app to render a share code and screenshot the result.

Usage:

    uv run python -m scripts.render_course X3WEQ6F296
    uv run python -m scripts.render_course MT756NLLMI --name invalid_disconnected_rail
    uv run python -m scripts.render_course HKN3ZZYUI7 --no-cleanup --typed --no-disclaimer
    uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-validity
    uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-validity --detect-finish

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
import sys
from collections.abc import Callable
from pathlib import Path

from scripts.chime import chime
from traxgen.android import (
    DEFAULT_SCREENSHOT_DIR,
    AdbContext,
    AndroidAutomationError,
    RenderResult,
    check_control,
    render_course,
    resolve_context,
)
from traxgen.parser import parse_course
from traxgen.trail import decide_finish

# Tries per render when the app is reset first: one, plus a same-boot retry (#21).
ATTEMPTS = 2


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
        "--detect-validity",
        action="store_true",
        help="After capture, classify the play button as active/inactive (placement check).",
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
    """Render one code. Returns a process exit code."""
    code = args.code.strip()
    if len(code) != 10 or not code.isalnum():
        print(
            f"error: expected 10-char alphanumeric code, got {args.code!r}",
            file=sys.stderr,
        )
        return 1

    course = None
    if args.course is not None:
        try:
            course = parse_course(args.course.read_bytes())
        except Exception as exc:  # a file that does not parse must stop the run before boot
            print(f"error: cannot read --course {args.course}: {exc}", file=sys.stderr)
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
            detect_validity=args.detect_validity,
            detect_finish=args.detect_finish,
            course=course,
            by_link=not args.typed,
            reset_first=args.reset_first or args.fresh,
            # Printed as the menu arrives, not with the result: a render that
            # fails after the wait must not take the wait's numbers with it (s37).
            on_menu=lambda arrival: print(arrival.line(), file=sys.stderr),
        )

    attempts = ATTEMPTS if (args.reset_first or args.fresh) else 1
    try:
        if args.fresh:
            # Imported here so a plain render never loads the emulator lifecycle.
            from scripts.emulator import EmulatorLifecycleError, session

            try:
                with session(out=lambda line: print(line, file=sys.stderr)) as ctx:
                    result = _attempt(render, ctx, attempts, keep_evidence=_keep_evidence)
            except EmulatorLifecycleError as exc:
                print(f"emulator lifecycle failed: {exc}", file=sys.stderr)
                return 1
        else:
            result = _attempt(render, resolve_context(), attempts)
    except AndroidAutomationError as exc:
        print(f"render failed: {exc}", file=sys.stderr)
        for note in getattr(exc, "__notes__", ()):
            print(f"  {note}", file=sys.stderr)
        return 3

    print(f"screenshot saved: {result.screenshot}", file=sys.stderr)
    if result.play_frames is not None:
        before, last = result.play_frames
        print(f"play frames saved: {before} {last}", file=sys.stderr)
    if result.validity is not None:
        print(f"play button: {result.validity}", file=sys.stderr)
    if result.finish is not None:
        f = result.finish
        status, source = decide_finish(result.trail, f)
        print(f"finish: {status.value} ({source})", file=sys.stderr)
        for end in result.trail.ends if result.trail is not None else ():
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
    return 4 if problems else 0


def _attempt(
    render: Callable[[AdbContext], RenderResult],
    ctx: AdbContext,
    attempts: int,
    *,
    keep_evidence: Callable[[AdbContext, str], None] = lambda ctx, reason: None,
) -> RenderResult:
    """Render up to `attempts` times on one device; the last failure propagates.

    Only `AndroidAutomationError` is retried: anything else is a bug, and a
    retry would hide it. A failed attempt that is not the last prints its
    error and notes, and `keep_evidence` saves the phone's account before the
    next attempt's relaunch overwrites it. The last failure is left to the
    caller, and under `--fresh` to the session, which saves its own.
    """
    for attempt in range(1, attempts + 1):
        if attempts > 1:
            print(f"attempt {attempt} of {attempts}", file=sys.stderr)
        try:
            result = render(ctx)
        except AndroidAutomationError as exc:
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
