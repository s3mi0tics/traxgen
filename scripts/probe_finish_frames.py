"""Probe: what the screen shows after play is pressed, for courses that finish and that miss.

Item 19 (s41-t1). One cold emulator session; for each share code: render it,
leave it open, save the frame before play, tap play, then save a frame every
second until the screen stops changing (or a bound runs out), then clean up.
Nothing is classified here -- the frames are the raw material the finish check
is written from.

    uv run python -m scripts.probe_finish_frames KN6F459ZR3 THIIEUH35Z W8IEN7MG92
    uv run python -m scripts.probe_finish_frames --link I4BA3N5V6Y 8I8EVU4NCU   # s41-t5
    uv run python -m scripts.probe_finish_frames --link --runs 3 I4BA3N5V6Y 8I8EVU4NCU   # s42-t1

Output: screenshots/finish_frames/<code>/before.png, after_NN.png, frames.json.
With --runs N, each run goes to <code>/run_<k>/ and the codes alternate round by
round, so a drift within one boot does not line up with one code (#23). A folder
that already holds frames is never written into: the run goes to the next
unused <code>/run_<n>/ instead, and the folder is printed (s47-t3; s46-t3 lost a
good reference to a later run of the same code).

Path: traxgen/scripts/probe_finish_frames.py
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Callable
from itertools import pairwise
from pathlib import Path

from scripts.boot_cause import error_fields
from traxgen.android import (
    DEFAULT_SCREENSHOT_DIR,
    PLAY_BUTTON_SAMPLE_CENTER,
    WAITS,
    AdbContext,
    RefusedScreenError,
    button_shows_stop,
    capture_png,
    detect_play_button_state,
    frame_difference,
    frame_fingerprint,
    judge_finish,
    load_course,
    render_course,
    reset_to_main_menu,
    tap,
)

OUT = DEFAULT_SCREENSHOT_DIR / "finish_frames"
INTERVAL = 0.0  # seconds slept between frames after play; a capture alone takes ~1 s (s42-t5)
QUIET_FRAMES = 3  # this many unchanged frames in a row counts as settled
QUIET_LIMIT = 0.05  # mean channel difference (0-255) below which two frames are "unchanged"
MAX_SECONDS = 60.0  # bound on the wait; a marble that rolls forever must not hang the probe


def load_by_link(ctx: AdbContext, code: str, folder: Path) -> str:
    """Open the course by share link (s41-t4) instead of typing; return the oracle's reading.

    Main menu first, so the first-launch death (#21) happens before the link is spent.
    The load and its guards are `load_course`'s (s48-t1): until then this function
    had its own copy of the steps, which recorded the build tutorial as `inactive` (#68).
    On a refused screen the editor is left before the error goes up.
    """
    print(reset_to_main_menu(ctx).line(), file=sys.stderr)
    shot = folder / "rendered.png"
    try:
        load_course(ctx, code, shot, by_link=True)
    except RefusedScreenError:
        clean_up(ctx)
        raise
    return detect_play_button_state(shot)


def watch(
    ctx: AdbContext, folder: Path, clock: Callable[[], float] = time.monotonic
) -> dict[str, object]:
    """Tap play, then save frames until the screen settles or the bound runs out.

    Times (s55-t59) are seconds on `clock` from the moment the before-play capture
    returned: `before_time` is 0.0, `tap_time` when the play tap returned, and
    `frame_times[n]` when `after_NN.png`'s capture returned. Until then a run's start
    was known only to ~1.3 s, from file times (s55-t45).
    """
    for old in folder.glob("after_*.png"):  # a longer earlier run must not leave extras (s42-t4)
        old.unlink()
    before = capture_png(ctx, what="before play")
    origin = clock()
    (folder / "before.png").write_bytes(before)
    frames: list[bytes] = []
    stamps: list[float] = []
    tap(ctx, PLAY_BUTTON_SAMPLE_CENTER)
    start = clock()
    last = frame_fingerprint(before)
    diffs: list[float] = []
    stop: list[bool] = []
    quiet = 0
    n = 0
    while clock() - start < MAX_SECONDS:
        time.sleep(INTERVAL)
        png = capture_png(ctx, what=f"after play {n}")
        stamps.append(clock())
        frames.append(png)
        (folder / f"after_{n:02d}.png").write_bytes(png)
        stop.append(button_shows_stop(png))
        fp = frame_fingerprint(png)
        d = frame_difference(last, fp)
        diffs.append(round(d, 4))
        last = fp
        n += 1
        quiet = quiet + 1 if d < QUIET_LIMIT else 0
        if quiet >= QUIET_FRAMES and not stop[-1]:  # still AND the run has ended
            break
    reading = judge_finish(before, frames)
    gaps = sorted(b - a for a, b in pairwise(stamps))
    return {
        "finish": reading.status.value,
        "finish_peak": reading.peak_new_white,
        "finish_sparkles": reading.peak_sparkles,
        "finish_reason": reading.reason,
        "median_interval": round(gaps[len(gaps) // 2], 2) if gaps else None,
        "settled": quiet >= QUIET_FRAMES and not stop[-1],
        "frames": n,
        "seconds": round(clock() - start, 1),
        "diffs": diffs,
        "stop_square": stop,
        "first_vs_last": round(frame_difference(frame_fingerprint(before), last), 4),
        "before_time": 0.0,
        "tap_time": round(start - origin, 3),
        "frame_times": [round(t - origin, 3) for t in stamps],
    }


def clean_up(ctx: AdbContext) -> None:
    """The same taps render_course's own cleanup makes: back, don't save, delete the track."""
    tap(ctx, "back_save_icon")
    ctx.sleep(WAITS["after_back"])
    tap(ctx, "dont_save")
    tap(ctx, "trash_icon")
    ctx.sleep(WAITS["after_delete"])
    tap(ctx, "delete_confirm")
    ctx.sleep(WAITS["after_delete"])


def keep_evidence(ctx: AdbContext, reason: str, error: BaseException | None = None) -> str:
    """Save the phone's memory report and log now, before the next attempt resets the app.

    The session only saves evidence when the whole body raises, and this loop
    catches per attempt, so without this a failed attempt kept nothing (s41-t3,
    s42-t1). A failed save is reported in the record, never raised. `error`'s fields
    go into the file's header (s59-t33).
    """
    from scripts.emulator import save_device_evidence

    try:
        path = str(save_device_evidence(ctx, reason=reason, error=error))
    except Exception as exc:
        path = f"NOT saved: {type(exc).__name__}: {exc}"
    print(f"device evidence: {path}", file=sys.stderr)
    return path


def two_tries(ctx: AdbContext, code: str,
              play: Callable[[int], dict[str, object]]) -> dict[str, object]:
    """`play(attempt)` up to twice in this boot: the first launch after a cold boot died
    in 4 of 7 s41 sessions, and no later launch in the same boot did (#21).

    The record is the try that played, else the last that failed (`error`, `notes`,
    `evidence`, as before s59-t33). Every failed try, one that a retry recovered
    included, is in `failed_attempts`, with its evidence and its error's fields
    (`boot_cause.error_fields`): the night reads a boot's first failure from it.
    """
    failed: list[dict[str, object]] = []
    record: dict[str, object] = {}
    for attempt in (1, 2):
        try:
            record = {"attempt": attempt, **play(attempt)}
            break
        except Exception as exc:  # one bad course must not cost the others
            error = f"{type(exc).__name__}: {exc}"
            evidence = keep_evidence(ctx, f"{code} attempt {attempt}: {error}", exc)
            failed.append({"attempt": attempt, **error_fields(exc), "evidence": evidence})
            record = {"attempt": attempt, "error": error,
                      "notes": " | ".join(getattr(exc, "__notes__", ())), "evidence": evidence}
            print(f"{code}: attempt {attempt} failed: {error}", file=sys.stderr)
    if failed:
        record["failed_attempts"] = failed
    return record


def holds_frames(folder: Path) -> bool:
    return (folder / "before.png").exists() or (folder / "frames.json").exists()


def frame_folder(out: Path, code: str, runs: int) -> Path:
    """Where the next run of `code` goes: `<code>/` for a single run if it holds no frames,
    else the lowest-numbered `<code>/run_<n>/` that holds none."""
    if runs == 1 and not holds_frames(out / code):
        return out / code
    n = 1
    while holds_frames(out / code / f"run_{n}"):
        n += 1
    return out / code / f"run_{n}"


def main(codes: list[str], runs: int = 1) -> int:
    from scripts.emulator import session

    plan = [(code, k) for k in range(1, runs + 1) for code in codes]
    results: dict[str, object] = {}
    with session(out=lambda line: print(line, file=sys.stderr)) as ctx:
        for code, _round in plan:
            folder = frame_folder(OUT, code, runs)
            folder.mkdir(parents=True, exist_ok=True)
            print(f"{code}: frames -> {folder}", file=sys.stderr)

            def play(attempt: int, code: str = code, folder: Path = folder) -> dict[str, object]:
                print(f"{code}: rendering, attempt {attempt}", file=sys.stderr)
                if BY_LINK:
                    placement = load_by_link(ctx, code, folder)
                else:
                    placement = render_course(
                        code, ctx=ctx, screenshot_dir=folder, screenshot_name="rendered",
                        cleanup=False, detect_placement=True, reset_first=True, by_link=False,
                        on_menu=lambda a: print(a.line(), file=sys.stderr),
                    ).placement
                played = {"by_link": BY_LINK, "placement": placement, **watch(ctx, folder)}
                clean_up(ctx)
                return played

            record = two_tries(ctx, code, play)
            (folder / "frames.json").write_text(json.dumps(record, indent=2))
            label = str(folder.relative_to(OUT))
            print(f"{label}: {json.dumps(record)}", file=sys.stderr)
            results[label] = record
    print(json.dumps(results, indent=2))
    return 0 if all("error" not in r for r in results.values()) else 3


BY_LINK = "--link" in sys.argv

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--link"]
    runs = 1
    if "--runs" in args:
        i = args.index("--runs")
        runs = int(args[i + 1])
        del args[i : i + 2]
    sys.exit(main(args, runs))
