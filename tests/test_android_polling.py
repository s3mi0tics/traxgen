"""Tests for the harness's UI-state polling (generation-two synchronization).

All offline. The fixture is a real `uiautomator dump` captured from the AVD on
2026-08-07, at the exact moment the goal-rotation sweep's positive control
failed -- the fullscreen extract-mode IME with the share code typed and the OK
button never tapped. Because that hierarchy is just text, everything below runs
with no emulator, and `wait_until` takes injectable clock and sleep functions so
the polling logic costs no real elapsed time either.

The case worth caring about most is `dump_fn` returning None. `uiautomator
dump` fails while a view is animating, which is precisely when a poller is
running, and mistaking that for an error would reintroduce the flakiness
polling exists to remove.

Path: traxgen/tests/test_android_polling.py
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.test_android_foreground import LAUNCHER_DUMP, FakeAdb, ctx_with
from traxgen.android import (
    COORDS,
    FRAME_STABILITY_REQUIRED_SAMPLES,
    FRAME_STABILITY_TOLERANCE,
    MENU_WAIT_MAX_NO_FRAME_RUN,
    WAITS,
    Bounds,
    FrameStability,
    FrameUnreadableError,
    UiConditionTimeout,
    WrongForegroundAppError,
    find_node,
    frame_fingerprint,
    open_share_link,
    parse_bounds,
    wait_for_stable_frame,
    wait_until,
)

FIXTURE = (
    Path(__file__).parent / "fixtures" / "uiautomator_ime_extract_view.xml"
).read_text()

OK_BUTTON = "android.widget.Button"
EDIT_TEXT = "android.widget.EditText"


class FakeClock:
    """A clock that only advances when someone sleeps on it."""

    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


# --- Bounds parsing --------------------------------------------------------


def test_parse_bounds_reads_uiautomator_format() -> None:
    """`[left,top][right,bottom]` -> Bounds."""
    assert parse_bounds("[2216,252][2384,378]") == Bounds(2216, 252, 2384, 378)


def test_parse_bounds_handles_negative_and_zero_origins() -> None:
    """Bounds can start at the screen edge, or off it when a view is part-scrolled."""
    assert parse_bounds("[0,0][2400,1080]") == Bounds(0, 0, 2400, 1080)
    assert parse_bounds("[-48,-12][120,60]") == Bounds(-48, -12, 120, 60)


def test_parse_bounds_rejects_garbage() -> None:
    """A malformed bounds string is a bug, not a soft failure."""
    with pytest.raises(ValueError, match="unparseable bounds"):
        parse_bounds("not-bounds")


def test_bounds_center_and_containment() -> None:
    """Center is tap-ready; contains answers 'would this tap land here'."""
    b = Bounds(2216, 252, 2384, 378)
    assert b.center == (2300, 315)
    assert b.contains(2300, 315)
    assert not b.contains(2215, 315)
    assert not b.contains(2300, 251)


# --- Node lookup against the captured hierarchy ----------------------------


def test_finds_the_ok_button_in_the_real_dump() -> None:
    """The fixture's OK button is where the live dump said it was."""
    assert find_node(FIXTURE, cls=OK_BUTTON, text="OK") == Bounds(2216, 252, 2384, 378)


def test_calibrated_ime_ok_coordinate_falls_inside_the_real_button() -> None:
    """Regression for 2026-08-07: that failure was timing, not geometry.

    When `ime_ok` stopped working the obvious suspect was a stale tap
    coordinate. It wasn't -- the calibrated point sits inside the button's
    real bounds. Pinning that here means the next person to see this step
    fail doesn't re-derive it, and it fails loudly if the app's layout
    genuinely does move.
    """
    bounds = find_node(FIXTURE, cls=OK_BUTTON, text="OK")
    assert bounds is not None
    assert bounds.contains(*COORDS["ime_ok"])


def test_finds_a_node_by_text_alone() -> None:
    """The typed share code identifies the edit field without a class filter."""
    assert find_node(FIXTURE, text="KN6F459ZR3") == Bounds(144, 264, 2216, 366)


def test_finds_a_node_by_class_alone() -> None:
    """Class-only lookup returns the first match in document order."""
    assert find_node(FIXTURE, cls=EDIT_TEXT) == Bounds(144, 264, 2216, 366)


def test_absent_node_is_none_not_an_error() -> None:
    """'Not there' is a normal answer -- it's how disappearance is detected."""
    assert find_node(FIXTURE, cls=OK_BUTTON, text="Cancel") is None


def test_malformed_xml_is_none_not_an_exception() -> None:
    """A truncated dump reads as 'nothing found', so a poller just polls again."""
    assert find_node("<hierarchy><node bounds=", cls=OK_BUTTON) is None


def test_find_node_requires_a_criterion() -> None:
    """Matching on nothing would return the root and silently succeed forever."""
    with pytest.raises(ValueError, match="at least one"):
        find_node(FIXTURE)


# --- Polling loop ----------------------------------------------------------


def test_returns_without_sleeping_when_the_condition_already_holds() -> None:
    """The fast path costs one poll and no wait."""
    clock = FakeClock()
    calls = []

    def dump() -> str:
        calls.append(1)
        return FIXTURE

    wait_until(
        dump,
        lambda h: find_node(h, cls=OK_BUTTON) is not None,
        clock=clock,
        sleep_fn=clock.sleep,
    )
    assert len(calls) == 1
    assert clock.sleeps == []


def test_unreadable_dumps_are_not_ready_rather_than_errors() -> None:
    """The case this whole design exists for.

    `uiautomator dump` fails while a view animates. Two failures then a good
    read must resolve to success, not to an exception and not to a false
    'condition met'.
    """
    clock = FakeClock()
    responses: list[str | None] = [None, None, FIXTURE]

    wait_until(
        lambda: responses.pop(0),
        lambda h: find_node(h, cls=OK_BUTTON) is not None,
        clock=clock,
        sleep_fn=clock.sleep,
    )
    assert responses == []
    assert clock.sleeps == [0.25, 0.25]


def test_predicate_is_never_called_with_none() -> None:
    """Guards the branch above: a None dump must short-circuit before the predicate."""
    clock = FakeClock()
    responses: list[str | None] = [None, FIXTURE]

    def predicate(hierarchy: str) -> bool:
        assert hierarchy is not None
        return True

    wait_until(
        lambda: responses.pop(0), predicate, clock=clock, sleep_fn=clock.sleep
    )


def test_timeout_raises_with_the_poll_count_and_description() -> None:
    """A timeout must say what it was waiting for -- that's the whole gain over a sleep."""
    clock = FakeClock()
    with pytest.raises(UiConditionTimeout) as excinfo:
        wait_until(
            lambda: None,
            lambda h: True,
            timeout=1.0,
            interval=0.25,
            description="the OK button to appear",
            clock=clock,
            sleep_fn=clock.sleep,
        )
    message = str(excinfo.value)
    assert "the OK button to appear" in message
    assert "5 polls" in message


def test_a_condition_that_never_holds_still_times_out() -> None:
    """Readable dumps that never satisfy the predicate must not loop forever."""
    clock = FakeClock()
    with pytest.raises(UiConditionTimeout):
        wait_until(
            lambda: FIXTURE,
            lambda h: find_node(h, text="Nonexistent") is not None,
            timeout=0.5,
            clock=clock,
            sleep_fn=clock.sleep,
        )


# --- The load's polls on the device (s58-t12, plan item 3) ------------------
#
# `wait_for_stable_frame` on a fake device: the fake adb serves one frame per
# screencap (its last one repeating), and `ctx_with` wires a clock that moves
# only when the wait sleeps, so every bound below runs out in fake time.

FRAMES = Path(__file__).parent / "fixtures" / "frames"
LINK_DIALOG = (FRAMES / "load_track_link_dialog.png").read_bytes()
MENU = (FRAMES / "main_menu_t120.png").read_bytes()


def _png(colour: tuple[int, int, int]) -> bytes:
    """A small solid frame: the waits read pixels, not geometry."""
    import io

    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", (16, 12), colour).save(buffer, format="PNG")
    return buffer.getvalue()


STILL = _png((40, 44, 52))
MOVED = _png((60, 44, 52))  # 6.67 from STILL
LOADING = _png((250, 250, 250))  # every pixel near-white
TRUNCATED = STILL[:-12]  # a PNG cut off before its IEND chunk


def test_a_still_course_ends_the_wait_after_the_required_samples() -> None:
    fake = FakeAdb(screencap_pngs=[MOVED, STILL])
    stability = wait_for_stable_frame(ctx_with(fake))
    assert fake.screencaps_served == 1 + FRAME_STABILITY_REQUIRED_SAMPLES
    assert stability.differences[0] > FRAME_STABILITY_TOLERANCE


def test_a_screen_that_keeps_moving_is_bounded_and_names_its_step(tmp_path: Path) -> None:
    """No frame is taken as settled, the wait ends at its bound, and the last frame is kept."""
    fake = FakeAdb(screencap_pngs=[STILL, MOVED] * 50)
    with pytest.raises(UiConditionTimeout) as caught:
        wait_for_stable_frame(
            ctx_with(fake), timeout=5.0, interval=0.5, step="the course", timeout_frame_dir=tmp_path
        )
    message = str(caught.value)
    assert "the course to stop changing" in message
    assert "last differences: 6.667" in message
    assert fake.screencaps_served == 11  # t = 0, 0.5 ... 5.0
    [saved] = tmp_path.iterdir()
    assert saved.read_bytes() == STILL  # the eleventh frame


def test_the_measured_tolerance_passes_a_bit_exact_course_and_refuses_menu_motion() -> None:
    """Calibrated on frames on disk: a settled course differs by 0.0 in 224 of 227
    pairs, and the slowest menu motion measured is 1.52. A difference of 1.0 must
    still read as moving, and the tolerance must not be the unmeasured 0.0."""
    assert 0.0 < FRAME_STABILITY_TOLERANCE < 1.0
    still = FrameStability()
    assert [still(frame_fingerprint(STILL)) for _ in range(3)] == [False, False, True]
    menu = FrameStability()
    a, b = frame_fingerprint(_png((40, 40, 40))), frame_fingerprint(_png((41, 41, 41)))
    assert [menu(f) for f in (a, b, a, b, a, b)] == [False] * 6


def test_a_truncated_frame_restarts_the_streak_rather_than_bridging_it() -> None:
    """The two still frames before the gap do not count with the ones after it."""
    fake = FakeAdb(screencap_pngs=[STILL, STILL, TRUNCATED, STILL])
    wait_for_stable_frame(ctx_with(fake))
    assert fake.screencaps_served == 3 + FRAME_STABILITY_REQUIRED_SAMPLES


def test_three_truncated_frames_in_a_row_are_not_a_dead_device() -> None:
    """s37 saw three in a row while the app started: a frame began to arrive each time."""
    fake = FakeAdb(screencap_pngs=[TRUNCATED, TRUNCATED, TRUNCATED, STILL])
    wait_for_stable_frame(ctx_with(fake))
    assert fake.screencaps_served == 3 + FRAME_STABILITY_REQUIRED_SAMPLES


def test_frames_that_never_arrive_end_the_wait_as_a_dead_device() -> None:
    fake = FakeAdb(screencap_pngs=[STILL, b""])
    with pytest.raises(FrameUnreadableError, match="came back with no frame"):
        wait_for_stable_frame(ctx_with(fake))
    assert fake.screencaps_served == 1 + MENU_WAIT_MAX_NO_FRAME_RUN


def test_a_still_loading_screen_does_not_end_the_wait() -> None:
    """2026-08-23: a still loading screen is not a loaded course."""
    fake = FakeAdb(screencap_pngs=[LOADING] * 5 + [STILL])
    wait_for_stable_frame(ctx_with(fake), refuse_near_white=True)
    assert fake.screencaps_served == 5 + FRAME_STABILITY_REQUIRED_SAMPLES


def test_the_wait_keeps_the_frame_that_ended_it_and_nothing_on_a_timeout(tmp_path: Path) -> None:
    """The frame kept is the one that completed the still run (s58-t63). A timed-out
    wait keeps nothing, so a load that times out fails rather than capturing."""
    kept = tmp_path / "kept.png"
    fake = FakeAdb(screencap_pngs=[MOVED, STILL, STILL, STILL, LOADING])
    wait_for_stable_frame(ctx_with(fake), keep=kept)
    assert kept.read_bytes() == STILL
    assert fake.screencaps_served == 1 + FRAME_STABILITY_REQUIRED_SAMPLES  # no frame after it
    kept.unlink()
    with pytest.raises(UiConditionTimeout):
        wait_for_stable_frame(
            ctx_with(FakeAdb(screencap_pngs=[STILL, MOVED] * 50)), timeout=5.0, keep=kept,
            timeout_frame_dir=tmp_path / "timeouts",
        )
    assert not kept.exists()


def test_a_loading_screen_that_never_clears_times_out_saying_so() -> None:
    fake = FakeAdb(screencap_png=LOADING)
    with pytest.raises(UiConditionTimeout, match="near-white frames: 5"):
        wait_for_stable_frame(ctx_with(fake), refuse_near_white=True, timeout=2.0, interval=0.5)


# --- The share link's dialog -------------------------------------------------


def test_the_link_returns_once_its_dialog_is_on_screen() -> None:
    fake = FakeAdb(screencap_pngs=[MENU, MENU, LINK_DIALOG])
    arrival = open_share_link(ctx_with(fake), "ABC1234567")
    assert arrival.polls == 3 and arrival.distance < 10.0
    assert "after_link" not in WAITS, "the fixed 3 s is gone, not kept beside the poll"


def test_a_link_whose_dialog_never_shows_is_bounded(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_png=MENU)
    with pytest.raises(UiConditionTimeout, match="did not bring up its confirm dialog") as caught:
        open_share_link(ctx_with(fake), "ABC1234567", timeout=5.0, timeout_frame_dir=tmp_path)
    assert "(11 polls)" in str(caught.value)
    [saved] = tmp_path.iterdir()
    assert saved.name.startswith("link_dialog_timeout") and saved.read_bytes() == MENU


def test_a_link_that_lost_the_app_says_so(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_png=MENU, foreground_dump=LAUNCHER_DUMP)
    with pytest.raises(WrongForegroundAppError) as caught:
        open_share_link(ctx_with(fake), "ABC1234567", timeout=1.0, timeout_frame_dir=tmp_path)
    [note] = caught.value.__notes__
    assert note.startswith("link-dialog wait:")


# --- Polled steps are reported as they end (s58-t32) --------------------------


def test_the_link_wait_reports_its_step_on_success() -> None:
    steps: list = []
    fake = FakeAdb(screencap_pngs=[MENU, MENU, LINK_DIALOG])
    open_share_link(ctx_with(fake), "ABC1234567", on_step=steps.append)
    [step] = steps
    assert (step.step, step.polls, step.outcome) == ("link-dialog", 3, "matched")
    assert step.seconds == 1.0  # two 0.5 s sleeps on the fake clock


def test_a_timed_out_link_wait_still_reports_its_step(tmp_path: Path) -> None:
    steps: list = []
    fake = FakeAdb(screencap_png=MENU)
    with pytest.raises(UiConditionTimeout):
        open_share_link(
            ctx_with(fake), "ABC1234567", timeout=5.0, timeout_frame_dir=tmp_path,
            on_step=steps.append,
        )
    [step] = steps
    assert (step.step, step.polls, step.outcome) == ("link-dialog", 11, "timeout")


def test_the_stable_frame_wait_reports_success_and_timeout(tmp_path: Path) -> None:
    steps: list = []
    wait_for_stable_frame(
        ctx_with(FakeAdb(screencap_pngs=[STILL])), step="the course", on_step=steps.append
    )
    with pytest.raises(UiConditionTimeout):
        wait_for_stable_frame(
            ctx_with(FakeAdb(screencap_pngs=[STILL, MOVED] * 50)), timeout=5.0, interval=0.5,
            step="the course", timeout_frame_dir=tmp_path, on_step=steps.append,
        )
    ok, bad = steps
    assert (ok.step, ok.outcome) == ("the course", "settled")
    assert ok.polls == FRAME_STABILITY_REQUIRED_SAMPLES
    assert (bad.step, bad.outcome, bad.polls) == ("the course", "timeout", 11)


def test_a_dead_device_reports_its_step_as_silent() -> None:
    steps: list = []
    with pytest.raises(FrameUnreadableError):
        wait_for_stable_frame(
            ctx_with(FakeAdb(screencap_pngs=[STILL, b""])), step="the course", on_step=steps.append
        )
    [step] = steps
    assert step.outcome == "device_silent"
