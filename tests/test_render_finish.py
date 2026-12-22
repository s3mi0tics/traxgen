"""render_course loads by share link and, when asked, reads the finish (s43-t1).

The device is faked: these pin the order of the adb calls render_course makes
and what it returns, not the app's behaviour. A fake serves one scripted frame
per screencap, so the play-watch loop's exits are exercised directly.

Path: traxgen/tests/test_render_finish.py
"""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import scripts.render_course as script
from tests.test_android_foreground import (
    IS_FOREGROUND_CHECK,
    IS_SCREENCAP,
    IS_TAP,
    FakeAdb,
    ctx_with,
)
from tests.test_refused_screens import DEAD_FRAME
from tests.test_trail import ROUTE, course
from traxgen.android import (
    COORDS,
    FINISH_BURST_MIN_PIXELS,
    FINISH_SPARKLES_MIN,
    FRAME_STABILITY_REQUIRED_SAMPLES,
    PLAY_BUTTON_SAMPLE_CENTER,
    PLAY_MAX_FRAMES,
    PLAY_START_FRAMES,
    SHARE_LINK,
    STOP_SQUARE_CORNER,
    STOP_SQUARE_MIN_BLUE,
    AdbContext,
    AndroidAutomationError,
    FinishReading,
    FinishStatus,
    RefusedScreenError,
    RenderResult,
    judge_finish,
    render_course,
    watch_play_run,
    watch_play_run_timed,
)

CODE = "KN6F459ZR3"


@pytest.fixture
def sidecars_in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The CLI writes a sidecar per run (s57-t5): keep it out of the repo, fake the version."""
    out = tmp_path / "shots"
    monkeypatch.setattr(script, "DEFAULT_SCREENSHOT_DIR", out)
    monkeypatch.setattr(script, "read_app_version", lambda ctx: "2.8")
    return out
IS_LINK = lambda c: "android.intent.action.VIEW" in c  # noqa: E731
IS_TYPING = lambda c: "input text" in c  # noqa: E731
PLAY_TAP = "input tap {} {}".format(*PLAY_BUTTON_SAMPLE_CENTER)
IS_PLAY = lambda c: PLAY_TAP in c  # noqa: E731
TYPED_TAPS = ["input tap {} {}".format(*xy) for xy in ((265, 970), (1200, 630))]
IS_TYPED_TAP = lambda c: any(t in c for t in TYPED_TAPS)  # noqa: E731
LOAD_CONFIRM_TAP = "input tap {} {}".format(*COORDS["load_track_button"])
IS_LOAD_CONFIRM = lambda c: LOAD_CONFIRM_TAP in c  # noqa: E731


def frame(*, stop: bool = False, sparkles: int = 0) -> bytes:
    """A dark board, the play button's corner (stop or idle), and `sparkles` separate
    5x5 white dots, 10 px apart: the finish burst's shape (s49-t1)."""
    img = Image.new("RGB", (2400, 1080), (20, 110, 170))
    draw = ImageDraw.Draw(img)
    draw.rectangle(STOP_SQUARE_CORNER, fill=(221, 232, 161) if stop else (180, 204, 50))
    for i in range(sparkles):
        x, y = 1400 + 10 * (i % 40), 300 + 10 * (i // 40)
        draw.rectangle((x, y, x + 4, y + 4), fill=(250, 250, 250))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


IDLE = frame()
# The load polls until the course holds still before it takes the screenshot
# (s58-t12): a scripted run starts with the frames that poll reads.
SETTLED = [IDLE] * FRAME_STABILITY_REQUIRED_SAMPLES
# rendered screenshot, before play, the run with its burst, then a still screen
FINISHING_RUN = SETTLED + [IDLE, IDLE, frame(stop=True), frame(stop=True, sparkles=20)] + [IDLE] * 4
FRAMES = Path(__file__).parent / "fixtures" / "frames"
# Real frames: the share link's confirm dialog, and the main menu without it.
LINK_DIALOG = (FRAMES / "load_track_link_dialog.png").read_bytes()
MENU = (FRAMES / "main_menu_t120.png").read_bytes()


def indices(fake: FakeAdb, predicate) -> list[int]:
    return [i for i, argv in enumerate(fake.calls) if predicate(" ".join(argv))]


# --- loading -----------------------------------------------------------------


def test_the_link_route_opens_the_share_link_and_types_nothing(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=[LINK_DIALOG, IDLE])
    render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, cleanup=False, by_link=True)
    [link] = indices(fake, IS_LINK)
    argv = fake.calls[link]
    assert SHARE_LINK.format(code=CODE) in argv
    assert argv[-1] == ctx_with(fake).package  # named, so no browser can take the link
    assert not fake.has(IS_TYPING)
    assert not fake.has(IS_TYPED_TAP)  # rules out both routes running
    assert indices(fake, IS_FOREGROUND_CHECK)[0] < link < indices(fake, IS_TAP)[0]
    # the load-confirm dialog the link opens is confirmed
    assert indices(fake, IS_LOAD_CONFIRM)[0] > link


def test_the_link_route_waits_for_the_dialog(tmp_path: Path) -> None:
    """The confirm tap waits until a frame shows the dialog (s58-t12), not a fixed 3 s.
    Two menu frames first: the tap comes after the third frame, and before the fourth."""
    fake = FakeAdb(screencap_pngs=[MENU, MENU, LINK_DIALOG, IDLE])
    render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, cleanup=False, by_link=True)
    shots = indices(fake, IS_SCREENCAP)
    assert indices(fake, IS_LINK)[0] < shots[0]
    assert shots[2] < indices(fake, IS_LOAD_CONFIRM)[0] < shots[3]


def test_the_library_default_is_still_the_typed_route(tmp_path: Path) -> None:
    """Opt-in, so the campaign scripts keep the route their records were measured on."""
    fake = FakeAdb()
    render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, cleanup=False)
    assert fake.has(IS_TYPING)
    assert fake.has(IS_TYPED_TAP)
    assert not fake.has(IS_LINK)


# --- finish ------------------------------------------------------------------


def test_without_detect_finish_play_is_never_pressed(tmp_path: Path) -> None:
    fake = FakeAdb()
    result = render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, cleanup=False)
    assert not fake.has(IS_PLAY)
    assert result.finish is None


def test_a_finishing_run_is_read_and_play_comes_after_both_guards(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=FINISHING_RUN)
    result = render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, detect_finish=True)
    assert isinstance(result.finish, FinishReading)
    assert result.finish.status is FinishStatus.FINISHED
    assert result.finish.peak_sparkles == 20
    assert result.finish.peak_new_white == 500

    [play] = indices(fake, IS_PLAY)
    checks = indices(fake, IS_FOREGROUND_CHECK)
    shots = indices(fake, IS_SCREENCAP)
    # the still frames, the rendered frame, then its closing check, then the
    # before-play frame, then play
    rendered = len(SETTLED)
    assert shots[rendered] < checks[1] < shots[rendered + 1] < play
    # the app is checked again after the run and before the four cleanup taps
    taps = indices(fake, IS_TAP)
    assert checks[-1] > shots[-1]
    assert [t for t in taps if t > checks[-1]] == taps[-4:]


def test_the_play_frames_are_kept_beside_the_screenshot(tmp_path: Path) -> None:
    """s55-t5: the before-play and last frames, byte for byte, so a verdict can be re-read."""
    trail_end = frame(sparkles=1)  # a still last screen unlike the one before play
    run = SETTLED + [IDLE, IDLE, frame(stop=True), frame(stop=True, sparkles=20)] + [trail_end] * 4
    fake = FakeAdb(screencap_pngs=run)
    result = render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, detect_finish=True)
    assert result.play_frames is not None
    before, last = result.play_frames
    assert before.parent == last.parent == result.screenshot.parent
    assert before.read_bytes() == IDLE
    assert last.read_bytes() == trail_end


def test_without_detect_finish_no_play_frames_are_kept(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=FINISHING_RUN)
    result = render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, cleanup=False)
    assert result.play_frames is None
    assert sorted(p.name for p in tmp_path.iterdir()) == [f"rendered_{CODE}.png"]


def test_the_before_frame_is_captured_after_the_screenshot_not_reused(tmp_path: Path) -> None:
    """The burst is counted against the screen just before play, not the screenshot.

    The screenshot carries the same white pixels as the burst, so a `before`
    reused from it would cancel the burst out and read NOT_FINISHED.
    """
    sparkly = [frame(sparkles=20)] * (len(SETTLED) + 1)  # the still frames and the screenshot
    sparkly_screenshot = sparkly + [IDLE, frame(stop=True, sparkles=20)] + [IDLE] * 4
    fake = FakeAdb(screencap_pngs=sparkly_screenshot)
    result = render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, detect_finish=True)
    assert result.finish is not None
    assert result.finish.status is FinishStatus.FINISHED


def test_a_run_that_never_plays_is_unjudged_not_a_miss(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_png=IDLE)
    result = render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, detect_finish=True)
    assert result.finish is not None
    assert result.finish.status is FinishStatus.UNJUDGED
    assert result.finish.reason == "the stop square never showed"


def test_a_refused_screen_is_never_played(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_png=DEAD_FRAME)
    with pytest.raises(RefusedScreenError):
        render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, detect_finish=True)
    assert not fake.has(IS_PLAY)
    assert not list(tmp_path.glob("*_last.png"))


# --- the watch loop's exits ----------------------------------------------------


def test_the_watch_stops_once_the_run_is_over_and_the_screen_is_still() -> None:
    fake = FakeAdb(screencap_pngs=[IDLE, frame(stop=True), IDLE, IDLE, IDLE, IDLE, IDLE])
    before, frames = watch_play_run(ctx_with(fake))
    assert before == IDLE
    assert len(frames) == 4  # the stop frame, then three still idle frames


def test_a_marble_that_never_stops_is_bounded_and_unjudged() -> None:
    """The stop square never clears and the clock never moves: the frame cap ends it."""
    fake = FakeAdb(screencap_pngs=[IDLE, frame(stop=True)])
    before, frames = watch_play_run(ctx_with(fake))
    assert len(frames) == PLAY_MAX_FRAMES
    assert judge_finish(before, frames).status is FinishStatus.UNJUDGED


def test_the_time_bound_ends_a_run_on_a_moving_clock() -> None:
    """Each adb call costs a second of fake time, so 10 s runs out long before the cap."""
    fake = FakeAdb(screencap_pngs=[IDLE, frame(stop=True)])
    now = [0.0]

    def tick() -> float:
        now[0] += 1.0
        return now[0]

    ctx = AdbContext(
        adb_path=Path("/nonexistent/adb"), runner=fake, sleep=lambda _: None, clock=tick
    )
    _, frames = watch_play_run(ctx, max_seconds=10.0)
    assert 0 < len(frames) < 10


def test_a_slow_start_does_not_end_the_watch() -> None:
    """Still frames before the stop square first shows are not the end of a run."""
    slow = [IDLE, IDLE, IDLE, IDLE, frame(stop=True), IDLE, IDLE, IDLE, IDLE]
    fake = FakeAdb(screencap_pngs=slow)
    before, frames = watch_play_run(ctx_with(fake))
    assert len(frames) == 7  # three idle, the stop frame, three idle
    assert judge_finish(before, frames).status is FinishStatus.NOT_FINISHED


def test_a_run_that_never_starts_ends_at_the_start_bound() -> None:
    fake = FakeAdb(screencap_png=IDLE)
    _, frames = watch_play_run(ctx_with(fake))
    assert len(frames) == PLAY_START_FRAMES


def test_a_failure_during_the_watch_still_cleans_up_then_raises(tmp_path: Path) -> None:
    """A course left open would put the next render on the wrong screen."""
    fake = FakeAdb(screencap_pngs=[*SETTLED, IDLE, IDLE, frame(stop=True), b"not a png"])
    with pytest.raises(AndroidAutomationError):
        render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, detect_finish=True)
    play = indices(fake, IS_PLAY)[0]
    assert len([t for t in indices(fake, IS_TAP) if t > play]) == 4  # the cleanup taps


def test_a_marble_still_running_is_stopped_before_cleanup(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=[*SETTLED, IDLE, IDLE, frame(stop=True)])
    result = render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, detect_finish=True)
    assert result.finish is not None and result.finish.reason == "the run had not ended"
    plays = indices(fake, IS_PLAY)
    assert len(plays) == 2  # play, then stop
    assert len([t for t in indices(fake, IS_TAP) if t > plays[1]]) == 4


def test_a_finished_run_is_not_tapped_again(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=FINISHING_RUN)
    render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, detect_finish=True)
    assert len(indices(fake, IS_PLAY)) == 1


def test_the_still_screen_alone_does_not_end_a_running_marble() -> None:
    """A still frame with the stop square up means the run is still going."""
    still_running = [IDLE] + [frame(stop=True)] * 5 + [IDLE] * 3
    fake = FakeAdb(screencap_pngs=still_running)
    _, frames = watch_play_run(ctx_with(fake))
    assert len(frames) == 8  # ran through the five stop frames, then three idle


# --- the trail (s53-t7) --------------------------------------------------------


def test_given_the_course_the_run_is_read_by_trail_too(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=FINISHING_RUN)
    result = render_course(
        CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, detect_finish=True,
        course=course(ROUTE),
    )
    # The drawn frames carry no trail, so the trail has no verdict, but it was read.
    assert result.trail is not None and result.trail.reason == "no trail beside any launch pad"


def test_no_trail_is_read_from_a_run_that_had_not_ended(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=[*SETTLED, IDLE, IDLE, frame(stop=True)])
    result = render_course(
        CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, detect_finish=True,
        course=course(ROUTE),
    )
    assert result.finish is not None and result.finish.status is FinishStatus.UNJUDGED
    assert result.trail is None


# --- the CLI ------------------------------------------------------------------


def test_the_cli_passes_both_flags_and_prints_the_finish(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], sidecars_in_tmp: Path
) -> None:
    seen: dict[str, object] = {}

    def render(code: str, **kwargs: object) -> RenderResult:
        seen.update(kwargs)
        reading = FinishReading(FinishStatus.FINISHED, 1115, 11, "sparkle burst", 33)
        return RenderResult(Path("s.png"), "active", reading)

    monkeypatch.setattr(script, "resolve_context", lambda: object())
    monkeypatch.setattr(script, "render_course", render)
    # Not CODE: that is the control, whose screenshot render_course now checks (s53-t3).
    argv = ["ABC1234567", "--detect-placement", "--detect-finish"]
    assert script.main(argv, chime_fn=lambda ok, **_: "") == 0
    assert seen["detect_finish"] is True and seen["by_link"] is True
    err = capsys.readouterr().err
    assert "play button: active" in err
    assert "finish: finished (by burst, a guess (no course file given))" in err
    assert "  burst: finished (33 sparkles, 0 glow px, 1115 new white px," in err

    script.main(["ABC1234567", "--typed"], chime_fn=lambda ok, **_: "")
    assert seen["by_link"] is False and seen["detect_finish"] is False


def test_the_cli_prints_the_trails_verdict_over_a_disagreeing_burst(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    sidecars_in_tmp: Path,
) -> None:
    """X6XXWZV7FS in s53-t6: the burst said not finished, the trail ended in the goal."""
    from traxgen.serializer import serialize_course
    from traxgen.trail import TrailEnd, TrailReading

    seen: dict[str, object] = {}
    end = TrailEnd("pad -6,4", (1623, 573), (-4, 2), 26.5, 2719)

    def render(code: str, **kwargs: object) -> RenderResult:
        seen.update(kwargs)
        burst = FinishReading(FinishStatus.NOT_FINISHED, 67, 10, "no burst", 5, 4765)
        trail = TrailReading(True, "1 of 1 trails end in a goal", (end,))
        return RenderResult(Path("s.png"), "active", burst, trail)

    path = tmp_path / "route.course"
    path.write_bytes(serialize_course(course(ROUTE)))
    monkeypatch.setattr(script, "resolve_context", lambda: object())
    monkeypatch.setattr(script, "render_course", render)
    argv = ["X6XXWZV7FS", "--detect-finish", "--course", str(path)]
    assert script.main(argv, chime_fn=lambda ok, **_: "") == 0
    assert seen["course"] is not None
    err = capsys.readouterr().err
    assert "finish: finished (by trail: 1 of 1 trails end in a goal)" in err
    assert "  trail, pad -6,4: ends 26.5 px from goal (-4, 2), in goal" in err
    assert "  burst (disagrees): not_finished (5 sparkles, 4765 glow px," in err


def test_a_finish_run_writes_the_verdict_trail_ends_and_burst_to_its_sidecar(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, sidecars_in_tmp: Path
) -> None:
    """The same X6XXWZV7FS run as above, read back from its sidecar (s57-t5)."""
    import hashlib
    import json

    from traxgen.serializer import serialize_course
    from traxgen.trail import TrailEnd, TrailReading

    end = TrailEnd("pad -6,4", (1623, 573), (-4, 2), 26.5, 2719, 3)
    before, last = tmp_path / "b.png", tmp_path / "l.png"

    def render(code: str, **kwargs: object) -> RenderResult:
        burst = FinishReading(FinishStatus.NOT_FINISHED, 67, 10, "no burst", 5, 4765)
        trail = TrailReading(True, "1 of 1 trails end in a goal", (end,))
        return RenderResult(Path("s.png"), "active", burst, trail, (before, last))

    path = tmp_path / "route.course"
    data = serialize_course(course(ROUTE))
    path.write_bytes(data)
    monkeypatch.setattr(script, "resolve_context", lambda: object())
    monkeypatch.setattr(script, "render_course", render)
    argv = ["X6XXWZV7FS", "--detect-placement", "--detect-finish", "--course", str(path)]
    assert script.main(argv, chime_fn=lambda ok, **_: "") == 0

    record = json.loads((sidecars_in_tmp / "rendered_X6XXWZV7FS.json").read_text())
    assert record["code"] == "X6XXWZV7FS" and record["exit_code"] == 0
    assert record["failure"] is None
    assert record["course"] == {
        "path": str(path.resolve()),
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
    }
    assert record["app_version"] == "2.8"
    assert record["play_button"] == "active"
    assert record["play_frames"] == [str(before), str(last)]
    finish = record["finish"]
    assert finish["status"] == "finished"
    assert finish["source"] == "by trail: 1 of 1 trails end in a goal"
    assert finish["burst_disagrees"] is True
    assert finish["burst"] == {
        "status": "not_finished",
        "reason": "no burst",
        "frames": 10,
        "peak_sparkles": 5,
        "peak_glow": 4765,
        "peak_new_white": 67,
    }
    assert finish["trail"]["finished"] is True
    assert finish["trail"]["ends"] == [
        {
            "pad": "pad -6,4",
            "end": [1623, 573],
            "goal": [-4, 2],
            "distance_px": 26.5,
            "in_goal": True,
            "pixels": 2719,
            "heading": 3,
        }
    ]


def test_an_unjudged_run_with_no_trail_writes_null_trail(
    monkeypatch: pytest.MonkeyPatch, sidecars_in_tmp: Path
) -> None:
    """No course file and a run that never played: the burst's word, no trail, and the
    label `not played`. The reading is the one `judge_finish` returns for it (s59-t34)."""
    import json

    def render(code: str, **kwargs: object) -> RenderResult:
        reading = FinishReading(
            FinishStatus.UNJUDGED, 0, 5, "the stop square never showed", started=False
        )
        return RenderResult(Path("s.png"), "active", reading)

    monkeypatch.setattr(script, "resolve_context", lambda: object())
    monkeypatch.setattr(script, "render_course", render)
    assert script.main(["ABC1234567", "--detect-finish"], chime_fn=lambda ok, **_: "") == 0
    finish = json.loads((sidecars_in_tmp / "rendered_ABC1234567.json").read_text())["finish"]
    assert finish["status"] == "unjudged"
    assert finish["source"] == "run not judged: the stop square never showed"
    assert finish["trail"] is None and finish["burst_disagrees"] is False
    assert finish["label"] == "not played"
    assert finish["label_reason"] == "play never started: the stop square never showed"


def test_the_cli_stops_before_boot_on_a_course_file_it_cannot_read(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, sidecars_in_tmp: Path
) -> None:
    bad = tmp_path / "bad.course"
    bad.write_bytes(b"not a course")
    argv = ["X6XXWZV7FS", "--detect-finish", "--course", str(bad)]
    assert script.main(argv, chime_fn=lambda ok, **_: "") == 1
    assert "cannot read --course" in capsys.readouterr().err


# --- pins the mutation lens asked for ------------------------------------------


def test_a_burst_on_the_last_frame_counts() -> None:
    """The burst can land as the stop square clears; the last frame is read too."""
    reading = judge_finish(IDLE, [frame(stop=True), frame(sparkles=20)])
    assert reading.status is FinishStatus.FINISHED


def test_a_changing_screen_after_the_run_keeps_the_watch_going() -> None:
    """Stillness is measured against the previous frame, not assumed."""
    trail_a, trail_b = frame(sparkles=200), frame(sparkles=400)
    moving = [IDLE, frame(stop=True), trail_a, trail_b, trail_a, trail_b] + [trail_b] * 3
    fake = FakeAdb(screencap_pngs=moving)
    _, frames = watch_play_run(ctx_with(fake))
    assert len(frames) == 8  # the stop frame, four changing frames, then three still


def test_the_finish_and_stop_thresholds_are_the_recorded_numbers() -> None:
    """Literal, so a moved constant fails here: D093 sets 30 px, now reported only;
    s49-t1 sets 6 sparkles; s41-t1 measured 161 vs 50 blue."""
    assert FINISH_BURST_MIN_PIXELS == 30
    assert FINISH_SPARKLES_MIN == 6
    assert STOP_SQUARE_MIN_BLUE == 105.0
    def at(n: int) -> FinishStatus:
        return judge_finish(IDLE, [frame(stop=True, sparkles=n), IDLE]).status

    assert at(5) is FinishStatus.NOT_FINISHED
    assert at(6) is FinishStatus.FINISHED


def test_a_link_render_reports_both_polled_steps_in_order(tmp_path: Path) -> None:
    """The dialog wait, then the still-course wait, each with its waits (s58-t32)."""
    steps: list = []
    fake = FakeAdb(screencap_pngs=[MENU, LINK_DIALOG, *SETTLED])
    render_course(
        CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path, cleanup=False, by_link=True,
        on_step=steps.append,
    )
    assert [(s.step, s.outcome) for s in steps] == [
        ("link-dialog", "matched"),
        ("the course after loaded_track_hex", "settled"),
    ]
    # the course wait asks one sample more and keeps it (s58-t63)
    assert steps[0].polls == 2 and steps[1].polls == FRAME_STABILITY_REQUIRED_SAMPLES + 1


# --- the play clock (s58-t49) --------------------------------------------------


def ticking_ctx(fake: FakeAdb, step: float = 0.5) -> AdbContext:
    """A context whose clock advances `step` per reading, so every reading is distinct."""
    now = [0.0]

    def tick() -> float:
        now[0] += step
        return now[0]

    return AdbContext(
        adb_path=Path("/nonexistent/adb"), runner=fake, sleep=lambda _: None, clock=tick
    )


def test_the_watch_times_the_tap_and_every_frame_it_keeps() -> None:
    """One time per frame, rising, on `probe_finish_frames.watch`'s clock: seconds
    from the before-play capture, the tap's time first, then each capture's."""
    fake = FakeAdb(screencap_pngs=[IDLE, frame(stop=True), IDLE, IDLE, IDLE, IDLE, IDLE])
    before, frames, clock = watch_play_run_timed(ticking_ctx(fake))
    assert len(clock.frame_times) == len(frames) == 4
    # origin read 1 (0.5), start read 2 (1.0): tap_time 0.5; each loop pass reads the
    # clock for its bound check and its stamp, so stamps step 1.0 apart from 1.5 s on.
    assert clock.tap_time == 0.5
    assert list(clock.frame_times) == sorted(clock.frame_times)
    assert clock.frame_times[0] > clock.tap_time
    assert watch_play_run(ticking_ctx(fake))[0] == before  # the 2-tuple form still works


def test_render_course_returns_the_clock_only_when_play_ran(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=FINISHING_RUN)
    played = render_course(CODE, ctx=ticking_ctx(fake), screenshot_dir=tmp_path, detect_finish=True)
    assert played.play_clock is not None
    assert played.play_clock.tap_time > 0 and played.play_clock.frame_times
    fake = FakeAdb(screencap_pngs=SETTLED)
    unplayed = render_course(CODE, ctx=ctx_with(fake), screenshot_dir=tmp_path)
    assert unplayed.play_clock is None
