# tests/test_load_course.py
"""Every path that opens a course refuses a screen with no course on it (s48-t1).

`load_course` is the one copy of the load steps. Until s48 the probe's link load
had its own copy, which went through none of `render_course`'s guards and
recorded the build tutorial as `inactive` with no error (#68). So each of the
three screens below is tested twice: on `load_course` itself, with no placement
reading asked for, and on the probe's `load_by_link`, the path that failed.

The three screens, and the guard each one meets:
- the build tutorial, an empty editor: the refused-screen signature;
- a loading screen, mostly near-white: the near-white check, which since s58-t63
  the load's poll applies before any frame is kept;
- the launcher in front: the foreground check.

All offline, through the same fake adb as the foreground tests: it records every
call, so a test can say a guard fired *and* that nothing after it ran.

Since s58-t12 the load polls the screen. The link route takes frames until the
confirm dialog shows, and every route takes frames until the course holds still,
so a scripted run of frames starts with the dialog (link route) and the fake
repeats its last frame for the stillness poll.
"""

from __future__ import annotations

import io
import subprocess
from collections.abc import Sequence
from pathlib import Path

import pytest

from scripts import probe_finish_frames
from tests.test_android_foreground import (
    GRAVITRAX_DUMP,
    IS_SCREENCAP,
    IS_TAP,
    LAUNCHER_DUMP,
    MAIN_MENU_PNG,
    PNG_FRAME,
    FakeAdb,
    ctx_with,
)
from traxgen.android import (
    COORDS,
    FRAME_STABILITY_REQUIRED_SAMPLES,
    RefusedScreenError,
    UiConditionTimeout,
    WrongForegroundAppError,
    default_refused_screens,
    load_course,
)

FRAMES = Path(__file__).parent / "fixtures" / "frames"
# The shipped set: the build tutorial and the two dialog signatures from s41-t3 (s57-t6).
REFUSED_WITH_DIALOGS = default_refused_screens()
# A real capture of the build tutorial (2026-08-25), not the shipped reference itself.
TUTORIAL_FRAME = (FRAMES / "arm1_E_on_completer.png").read_bytes()
# A real frame of the share link's confirm dialog: what the link's poll waits for.
LINK_DIALOG = (FRAMES / "load_track_link_dialog.png").read_bytes()
IS_LINK = lambda c: "android.intent.action.VIEW" in c  # noqa: E731
IS_LOAD_CONFIRM = lambda c: "input tap {} {}".format(*COORDS["load_track_button"]) in c  # noqa: E731


def _solid_png(colour: tuple[int, int, int], size: tuple[int, int] = (2400, 1080)) -> bytes:
    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", size, colour).save(buffer, format="PNG")
    return buffer.getvalue()


# A loading screen at device geometry: every pixel near-white.
LOADING_FRAME = _solid_png((250, 250, 250))


class LauncherAfterCapture(FakeAdb):
    """GraviTrax in front until the course frame is taken, the launcher after it.

    The app has to be in front for the menu wait and the first action, or the
    test would pass on an earlier guard than the one it is about.
    """

    def __init__(self, *, course_screencap: int, **kwargs: object) -> None:
        super().__init__(**kwargs)  # type: ignore[arg-type]
        self.course_screencap = course_screencap

    def __call__(self, cmd: Sequence[str], **kwargs: object) -> subprocess.CompletedProcess:
        gone = self.screencaps_served >= self.course_screencap
        self.foreground_dump = LAUNCHER_DUMP if gone else GRAVITRAX_DUMP
        return super().__call__(cmd, **kwargs)


def _taps_after_last_screencap(fake: FakeAdb) -> int:
    last = max(i for i, argv in enumerate(fake.calls) if IS_SCREENCAP(" ".join(argv)))
    return sum(1 for argv in fake.calls[last + 1 :] if IS_TAP(" ".join(argv)))


# --- load_course, with no reading asked for --------------------------------


def test_load_course_refuses_the_build_tutorial(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=(LINK_DIALOG, TUTORIAL_FRAME))
    with pytest.raises(RefusedScreenError) as caught:
        load_course(ctx_with(fake), "ABC1234567", tmp_path / "f.png", by_link=True)
    assert caught.value.screen == "build_tutorial"
    assert (tmp_path / "f.png").exists(), "the frame stays on disk for diagnosis"


def test_load_course_waits_out_a_loading_screen(tmp_path: Path) -> None:
    """2026-08-23: a fixed sleep expired into a loading screen and cost a campaign.
    The poll lets a still loading screen run on and captures the course after it.
    Fails if the poll stops refusing near-white frames: it would settle on the
    loading screen, and the capture would be refused."""
    frames = (LINK_DIALOG, *[LOADING_FRAME] * 5, PNG_FRAME)
    fake = FakeAdb(screencap_pngs=frames)
    out = load_course(ctx_with(fake), "ABC1234567", tmp_path / "f.png", by_link=True)
    assert out.read_bytes() == PNG_FRAME


def test_load_course_never_keeps_a_screen_that_turns_white_after_still_frames(
    tmp_path: Path,
) -> None:
    """Before s48 the near-white check ran only inside the placement reading, so a
    finish-only render would have pressed play on a loading screen. Since s58-t63
    the frame kept must agree with the still frames before it, so a screen that
    turns white after them is never kept: the load times out and keeps nothing."""
    settled = [PNG_FRAME] * FRAME_STABILITY_REQUIRED_SAMPLES
    fake = FakeAdb(screencap_pngs=(LINK_DIALOG, *settled, LOADING_FRAME))
    with pytest.raises(UiConditionTimeout, match="near-white frames"):
        load_course(ctx_with(fake), "ABC1234567", tmp_path / "f.png", by_link=True)
    assert not (tmp_path / "f.png").exists()


def test_a_course_that_never_holds_still_times_out_naming_the_step(tmp_path: Path) -> None:
    """Bounded: a screen that keeps changing ends the load with a named timeout, and
    leaves its last frame beside the capture. No frame is taken as the course."""
    still, moved = _solid_png((40, 44, 52), (150, 67)), _solid_png((60, 44, 52), (150, 67))
    fake = FakeAdb(screencap_pngs=(LINK_DIALOG, *[still, moved] * 100))
    with pytest.raises(UiConditionTimeout, match="the course after loaded_track_hex") as caught:
        load_course(ctx_with(fake), "ABC1234567", tmp_path / "f.png", by_link=True)
    assert "last frame saved" in str(caught.value)
    assert not (tmp_path / "f.png").exists()
    assert [p.name.startswith("stable_wait_timeout") for p in tmp_path.iterdir()] == [True]


def _control_with_banner(left: int | None) -> bytes:
    """The control render at device size, with the tutorial's banner out to `left`.

    Box and colour measured on 2026-12-08 (s58-t63): the night's grader capture
    differed from the control only in x 1943-2236, y 29-166, mean colour
    (211, 226, 234), and the build tutorial draws its banner in the same colour
    on the same rows from x 160.
    """
    from PIL import Image, ImageDraw

    img = Image.open(FRAMES / "control_KN6F459ZR3.png").convert("RGB")
    img = img.resize((2400, 1080), Image.Resampling.NEAREST)
    if left is not None:
        ImageDraw.Draw(img).rectangle((left, 29, 2236, 166), fill=(212, 226, 235))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


CONTROL = _control_with_banner(None)
BANNER_SLIDING = _control_with_banner(1943)  # the frame the night kept
BANNER_OUT = _control_with_banner(160)
NAMED = {CONTROL: "the control", BANNER_SLIDING: "the sliding banner", BANNER_OUT: "the banner"}


@pytest.mark.parametrize("still", [CONTROL, BANNER_OUT], ids=["course", "banner"])
def test_a_frame_that_moves_after_the_still_ones_is_not_kept(tmp_path: Path, still: bytes) -> None:
    """2026-12-08 01:43: three still frames, then the frame kept showed the banner
    sliding, and the control hashed wrong (s58-t63). Whether the still frames held
    the course or the banner, the frame kept is one that holds still with them."""
    frames = (LINK_DIALOG, *[still] * FRAME_STABILITY_REQUIRED_SAMPLES, BANNER_SLIDING, CONTROL)
    fake = FakeAdb(screencap_pngs=frames)
    out = load_course(ctx_with(fake), "KN6F459ZR3", tmp_path / "rendered.png", by_link=True)
    assert NAMED.get(out.read_bytes()) == "the control"


def test_the_link_dialog_that_never_shows_stops_the_load_before_any_tap(
    tmp_path: Path,
) -> None:
    """The fixed 3 s after the link is gone: no dialog, no confirm tap."""
    fake = FakeAdb(screencap_png=(FRAMES / "main_menu_t120.png").read_bytes())
    with pytest.raises(UiConditionTimeout, match="confirm dialog"):
        load_course(ctx_with(fake), "ABC1234567", tmp_path / "f.png", by_link=True)
    assert not fake.has(IS_TAP)
    assert [p.name.startswith("link_dialog_timeout") for p in tmp_path.iterdir()] == [True]


def test_load_course_refuses_the_launcher_before_its_first_action(tmp_path: Path) -> None:
    fake = FakeAdb(foreground_dump=LAUNCHER_DUMP)
    with pytest.raises(WrongForegroundAppError):
        load_course(ctx_with(fake), "ABC1234567", tmp_path / "f.png", by_link=True)
    assert not fake.has(IS_TAP) and not fake.has(IS_LINK)


@pytest.mark.parametrize("by_link", [True, False], ids=["link", "typed"])
@pytest.mark.parametrize(
    ("frame", "screen"),
    [
        ("load_track_dialog.png", "load_track"),
        ("track_not_found_dialog.png", "track_not_found"),
    ],
)
def test_load_course_refuses_a_dialog_left_up_after_the_load(
    tmp_path: Path, frame: str, screen: str, by_link: bool
) -> None:
    """s41-t3: `render_course` returned success on both dialogs (s57-t6)."""
    fake = FakeAdb(screencap_png=(FRAMES / frame).read_bytes())
    with pytest.raises(RefusedScreenError) as caught:
        load_course(
            ctx_with(fake),
            "ABC1234567",
            tmp_path / "f.png",
            by_link=by_link,
            refused_screens=REFUSED_WITH_DIALOGS,
        )
    assert caught.value.screen == screen
    assert (tmp_path / "f.png").exists(), "the frame stays on disk for diagnosis"


def test_the_confirm_dialog_is_only_refused_after_the_last_tap(tmp_path: Path) -> None:
    """The link's confirm dialog is the screen `load_track_button` answers. The link's
    poll waits for it before that tap (s58-t12), and the refused-screen check reads
    only the capture taken after every tap, so the dialog is never refused on its way
    past. Fails if the confirm tap no longer waits for the dialog to show."""
    menu = (FRAMES / "main_menu_t120.png").read_bytes()
    fake = FakeAdb(screencap_pngs=(menu, menu, LINK_DIALOG, PNG_FRAME))
    out = load_course(
        ctx_with(fake),
        "ABC1234567",
        tmp_path / "f.png",
        by_link=True,
        refused_screens=REFUSED_WITH_DIALOGS,
    )
    screencaps = [i for i, argv in enumerate(fake.calls) if IS_SCREENCAP(" ".join(argv))]
    taps = [i for i, argv in enumerate(fake.calls) if IS_TAP(" ".join(argv))]
    assert screencaps[2] < fake.index_of(IS_LOAD_CONFIRM) < screencaps[3]
    assert max(taps) < screencaps[-1]
    assert out.read_bytes() == PNG_FRAME


def test_a_confirm_dialog_still_up_after_the_load_is_refused(tmp_path: Path) -> None:
    """If the confirm tap missed, the dialog is still there at the capture: a failure."""
    fake = FakeAdb(screencap_png=(FRAMES / "load_track_link_dialog.png").read_bytes())
    with pytest.raises(RefusedScreenError):
        load_course(
            ctx_with(fake),
            "ABC1234567",
            tmp_path / "f.png",
            by_link=True,
            refused_screens=REFUSED_WITH_DIALOGS,
        )


def test_the_control_render_is_not_refused(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=(LINK_DIALOG, (FRAMES / "control_KN6F459ZR3.png").read_bytes()))
    out = load_course(
        ctx_with(fake),
        "KN6F459ZR3",
        tmp_path / "f.png",
        by_link=True,
        refused_screens=REFUSED_WITH_DIALOGS,
    )
    assert out.exists()


def test_load_course_passes_a_frame_that_is_none_of_them(tmp_path: Path) -> None:
    """The control for the three above: the same call on a plain dark frame returns."""
    fake = FakeAdb(screencap_pngs=(LINK_DIALOG, PNG_FRAME))
    out = load_course(ctx_with(fake), "ABC1234567", tmp_path / "f.png", by_link=True)
    assert out.read_bytes() == PNG_FRAME
    assert fake.index_of(IS_LINK) < fake.index_of(IS_SCREENCAP)


# --- the probe's link load: the path that recorded the tutorial (#68) ------


def test_the_probe_refuses_the_build_tutorial_and_leaves_the_editor(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=(MAIN_MENU_PNG, LINK_DIALOG, TUTORIAL_FRAME))
    with pytest.raises(RefusedScreenError):
        probe_finish_frames.load_by_link(ctx_with(fake), "ABC1234567", tmp_path)
    assert _taps_after_last_screencap(fake) == 4, "back, don't save, trash, delete"


def test_the_probe_refuses_a_loading_screen_at_the_load(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """At the load, not at the placement reading: that reading has its own near-white
    check, and a probe that stops taking it must still refuse the frame. The load's
    poll refuses it (s58-t63), so no frame is kept and nothing is read."""
    read: list[Path] = []
    monkeypatch.setattr(probe_finish_frames, "detect_play_button_state", read.append)
    settled = [PNG_FRAME] * FRAME_STABILITY_REQUIRED_SAMPLES
    fake = FakeAdb(screencap_pngs=(MAIN_MENU_PNG, LINK_DIALOG, *settled, LOADING_FRAME))
    with pytest.raises(UiConditionTimeout, match="near-white frames"):
        probe_finish_frames.load_by_link(ctx_with(fake), "ABC1234567", tmp_path)
    assert read == []
    assert not (tmp_path / "rendered.png").exists()


# The menu wait, the link's dialog poll, then the stillness poll, whose last frame
# is the course frame: one sample more than the default (s58-t63).
COURSE_SCREENCAP = 2 + (FRAME_STABILITY_REQUIRED_SAMPLES + 1)


def test_the_probe_refuses_the_launcher_after_the_capture(tmp_path: Path) -> None:
    """The launcher comes up once the course frame has been taken."""
    fake = LauncherAfterCapture(
        course_screencap=COURSE_SCREENCAP,
        screencap_pngs=(MAIN_MENU_PNG, LINK_DIALOG, PNG_FRAME),
    )
    with pytest.raises(WrongForegroundAppError):
        probe_finish_frames.load_by_link(ctx_with(fake), "ABC1234567", tmp_path)
    assert fake.screencaps_served == COURSE_SCREENCAP


def test_the_probe_refuses_a_dialog_left_up_after_the_load(tmp_path: Path) -> None:
    """The probe's link load uses the shipped set too (s57-t6)."""
    dialog = (FRAMES / "track_not_found_dialog.png").read_bytes()
    fake = FakeAdb(screencap_pngs=(MAIN_MENU_PNG, LINK_DIALOG, dialog))
    with pytest.raises(RefusedScreenError) as caught:
        probe_finish_frames.load_by_link(ctx_with(fake), "ABC1234567", tmp_path)
    assert caught.value.screen == "track_not_found"


def test_the_probe_reads_a_frame_that_is_none_of_them(tmp_path: Path) -> None:
    fake = FakeAdb(screencap_pngs=(MAIN_MENU_PNG, LINK_DIALOG, PNG_FRAME))
    assert probe_finish_frames.load_by_link(ctx_with(fake), "ABC1234567", tmp_path) == "inactive"
    assert fake.has(IS_LINK)
