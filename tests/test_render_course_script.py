# tests/test_render_course_script.py
"""The render script reports what the main-menu wait measured (s37, plan item 17(d)).

Plan #20 asks how often a cold boot loses a frame, and until renders write
sidecars (plan item 16) the script's stderr is the only place a `--fresh` run
leaves the count -- so it has to come out even when the render fails later.
The render itself is faked: this pins the wiring, not the wait.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import pytest

import scripts.render_course as script
from traxgen.android import (
    MenuArrival,
    PlayClock,
    PolledStep,
    RenderResult,
    WrongForegroundAppError,
)
from traxgen.domain import Course

ARRIVAL = MenuArrival(
    elapsed=47.2,
    polls=24,
    distance=0.012,
    unreadable=("main-menu poll 8: screencap returned a truncated PNG",),
)


def quiet(ok: bool, **_: object) -> str:
    return "quiet"


@pytest.fixture(autouse=True)
def sidecars_in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Every run writes a sidecar (s57-t5): keep them out of the repo's screenshots/,
    and answer the app-version read without a device."""
    out = tmp_path / "shots"
    monkeypatch.setattr(script, "DEFAULT_SCREENSHOT_DIR", out)
    monkeypatch.setattr(script, "read_app_version", lambda ctx: "2.8")
    return out


def fake_render(*, arrive: bool, error: Exception | None = None) -> Callable[..., RenderResult]:
    def render(
        code: str, *, on_menu: Callable[[MenuArrival], None], **_: object
    ) -> RenderResult:
        if arrive:
            on_menu(ARRIVAL)
        if error is not None:
            raise error
        return RenderResult(Path("s.png"), None)

    return render


def run(monkeypatch: pytest.MonkeyPatch, render: Callable[..., RenderResult]) -> int:
    monkeypatch.setattr(script, "resolve_context", lambda: object())
    monkeypatch.setattr(script, "render_course", render)
    return script.main(["ABC1234567", "--reset-first"], chime_fn=quiet)


def wrong_app() -> WrongForegroundAppError:
    return WrongForegroundAppError(expected="com.ravensburger.gravitrax", found="launcher")


def test_the_menu_line_prints_on_a_passing_render(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(monkeypatch, fake_render(arrive=True)) == 0
    err = capsys.readouterr().err
    assert "main menu after 47.2s (24 polls, distance 0.012)" in err
    assert "unreadable frames skipped: 1 (main-menu poll 8:" in err


def test_the_menu_line_survives_a_render_that_fails_after_it(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A later step failing must not take the line with it (s37: a live run ended
    with the launcher in front and said nothing about the wait)."""
    assert run(monkeypatch, fake_render(arrive=True, error=wrong_app())) == 3
    err = capsys.readouterr().err
    assert err.index("main menu after") < err.index("render failed")


def test_a_failure_prints_its_notes(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    error = wrong_app()
    error.add_note("main-menu wait: timed out after 90.0s (45 polls)")
    assert run(monkeypatch, fake_render(arrive=False, error=error)) == 3
    assert "\n  main-menu wait: timed out after 90.0s (45 polls)" in capsys.readouterr().err


# --- the same-boot retry (s53-t1, #21) --------------------------------------


def scripted_render(
    outcomes: list[Exception | None],
) -> tuple[Callable[..., RenderResult], list[int]]:
    """A render that fails or passes in the given order, counting its calls."""
    calls: list[int] = []

    def render(code: str, **_: object) -> RenderResult:
        calls.append(1)
        error = outcomes[len(calls) - 1]
        if error is not None:
            raise error
        return RenderResult(Path("s.png"), None)

    return render, calls


def run_fresh(
    monkeypatch: pytest.MonkeyPatch, render: Callable[..., RenderResult]
) -> tuple[int, list[int], list[str]]:
    """Run `--fresh` with the emulator lifecycle faked; returns (exit, sessions, evidence)."""
    import contextlib

    import scripts.emulator as emulator

    sessions: list[int] = []
    evidence: list[str] = []

    @contextlib.contextmanager
    def session(**_: object):  # type: ignore[no-untyped-def]
        sessions.append(1)
        yield object()

    monkeypatch.setattr(emulator, "session", session)
    def keep(ctx: object, reason: str, error: BaseException) -> None:
        assert reason.endswith(f"{type(error).__name__}: {error}")  # the error the reason names
        evidence.append(reason)

    monkeypatch.setattr(script, "_keep_evidence", keep)
    monkeypatch.setattr(script, "render_course", render)
    status = script.main(["ABC1234567", "--fresh"], chime_fn=quiet)
    return status, sessions, evidence


def test_a_failed_first_attempt_is_retried_in_the_same_boot(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    error = wrong_app()
    error.add_note("main-menu wait: timed out after 90.0s (45 polls)")
    render, calls = scripted_render([error, None])
    status, sessions, evidence = run_fresh(monkeypatch, render)
    assert (status, len(calls), len(sessions)) == (0, 2, 1)
    err = capsys.readouterr().err
    assert "attempt 1 failed:" in err
    assert "\n  main-menu wait: timed out after 90.0s (45 polls)" in err
    assert "passed on attempt 2" in err
    assert len(evidence) == 1
    assert evidence[0].startswith("render attempt 1: WrongForegroundAppError")


def test_two_failures_exit_3_and_print_both(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    render, calls = scripted_render([wrong_app(), wrong_app()])
    status, sessions, evidence = run_fresh(monkeypatch, render)
    assert (status, len(calls), len(sessions)) == (3, 2, 1)
    err = capsys.readouterr().err
    assert err.index("attempt 1 failed:") < err.index("attempt 2 of 2") < err.index("render failed")
    # The last failure's evidence is the session's to save, not the loop's.
    assert len(evidence) == 1


def test_a_bug_is_not_retried(monkeypatch: pytest.MonkeyPatch) -> None:
    render, calls = scripted_render([KeyError("bug"), None])
    with pytest.raises(KeyError):
        run_fresh(monkeypatch, render)
    assert len(calls) == 1


def test_a_pass_on_the_first_attempt_says_nothing_about_retries(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    render, calls = scripted_render([None])
    status, _, evidence = run_fresh(monkeypatch, render)
    assert (status, len(calls), evidence) == (0, 1, [])
    assert "passed on attempt" not in capsys.readouterr().err


def test_without_a_reset_there_is_one_attempt(monkeypatch: pytest.MonkeyPatch) -> None:
    render, calls = scripted_render([wrong_app(), None])
    monkeypatch.setattr(script, "resolve_context", lambda: object())
    monkeypatch.setattr(script, "render_course", render)
    assert script.main(["ABC1234567"], chime_fn=quiet) == 3
    assert len(calls) == 1


# --- a wrong control render is a failed run (s53-t3, plan item 18) ----------

GOOD = b"the control's bytes"


def control_render(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, image: bytes, placement: str | None
) -> Callable[..., RenderResult]:
    import hashlib

    import traxgen.android as android

    monkeypatch.setitem(android.CONTROLS, "KN6F459ZR3", hashlib.md5(GOOD).hexdigest())
    shot = tmp_path / "s.png"
    shot.write_bytes(image)

    def render(code: str, **_: object) -> RenderResult:
        return RenderResult(shot, placement)

    return render


def run_code(
    monkeypatch: pytest.MonkeyPatch, render: Callable[..., RenderResult], code: str
) -> int:
    monkeypatch.setattr(script, "resolve_context", lambda: object())
    monkeypatch.setattr(script, "render_course", render)
    return script.main([code], chime_fn=quiet)


def test_the_good_control_exits_0(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    render = control_render(tmp_path, monkeypatch, image=GOOD, placement="active")
    assert run_code(monkeypatch, render, "KN6F459ZR3") == 0


def test_a_control_with_the_wrong_hash_exits_4_without_detect_placement(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    render = control_render(tmp_path, monkeypatch, image=b"a loading screen", placement=None)
    assert run_code(monkeypatch, render, "KN6F459ZR3") == 4
    assert "CONTROL FAILED: screenshot md5" in capsys.readouterr().err


def test_a_control_reading_inactive_exits_4(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    render = control_render(tmp_path, monkeypatch, image=GOOD, placement="inactive")
    assert run_code(monkeypatch, render, "KN6F459ZR3") == 4
    assert "play button inactive" in capsys.readouterr().err


def test_a_code_that_is_no_control_is_not_checked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    render = control_render(tmp_path, monkeypatch, image=b"anything", placement="inactive")
    assert run_code(monkeypatch, render, "ABC1234567") == 0



def test_a_control_with_no_screenshot_exits_4(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    control_render(tmp_path, monkeypatch, image=GOOD, placement="active")

    def render(code: str, **_: object) -> RenderResult:
        return RenderResult(tmp_path / "missing.png", "active")

    assert run_code(monkeypatch, render, "KN6F459ZR3") == 4
    assert "CONTROL FAILED: no screenshot at" in capsys.readouterr().err


# --- the sidecar: one per run, on every exit path (s57-t5, plan item 16) ------
#
# Each test below drives one exit path with the same fakes as above and reads
# back the JSON file the run left. The fakes stand in for the device; what is
# pinned is that the script writes down what it was told, success or not.

NAME = "rendered_ABC1234567"


def sidecar(out: Path, name: str = NAME) -> dict[str, object]:
    return json.loads((out / f"{name}.json").read_text())


def assert_stamped(data: dict[str, object], exit_code: int | None) -> None:
    """Fields every sidecar carries, whatever happened."""
    assert data["code"] == "ABC1234567"
    assert data["exit_code"] == exit_code
    assert data["sidecar_version"] == script.SIDECAR_VERSION
    assert data["started_at"] and data["finished_at"]
    assert str(data["started_at"]) <= str(data["finished_at"])
    assert data["not_exposed"] == list(script.NOT_EXPOSED)


def test_a_pass_writes_its_sidecar(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(monkeypatch, fake_render(arrive=True)) == 0
    data = sidecar(sidecars_in_tmp)
    assert_stamped(data, 0)
    assert data["failure"] is None
    assert data["route"] == "link" and data["reset_first"] is True and data["fresh"] is False
    assert data["app_version"] == "2.8" and data["app_version_error"] is None
    assert data["screenshot"] == "s.png"
    assert data["play_button"] is None and data["finish"] is None and data["course"] is None
    assert data["failed_attempts"] == []
    [arrival] = data["menu_arrivals"]
    assert arrival["elapsed"] == 47.2 and arrival["polls"] == 24
    assert arrival["unreadable"] == list(ARRIVAL.unreadable)
    assert f"sidecar saved: {sidecars_in_tmp / NAME}.json" in capsys.readouterr().err


def test_a_render_failure_writes_its_sidecar_with_both_attempts(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    error = wrong_app()
    error.add_note("main-menu wait: timed out after 90.0s (45 polls)")
    render, _ = scripted_render([wrong_app(), error])
    status, _, _ = run_fresh(monkeypatch, render)
    assert status == 3
    data = sidecar(sidecars_in_tmp)
    assert_stamped(data, 3)
    assert data["fresh"] is True
    assert str(data["failure"]).startswith("render failed: WrongForegroundAppError")
    attempts = data["failed_attempts"]
    assert [a["attempt"] for a in attempts] == [1, 2]
    assert attempts[1]["type"] == "WrongForegroundAppError"
    assert attempts[1]["notes"] == ["main-menu wait: timed out after 90.0s (45 polls)"]
    assert data["screenshot"] is None


def test_a_refused_screen_writes_its_frame_and_distance_to_the_sidecar(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from traxgen.android import RefusedScreenError

    error = RefusedScreenError(
        screen="build_tutorial", distance=1.841, threshold=10.0, path=Path("/x/r.png")
    )
    monkeypatch.setattr(script, "resolve_context", lambda: object())
    monkeypatch.setattr(script, "render_course", scripted_render([error])[0])
    assert script.main(["ABC1234567"], chime_fn=quiet) == 3
    data = sidecar(sidecars_in_tmp)
    assert_stamped(data, 3)
    assert str(data["failure"]).startswith("render failed: RefusedScreenError")
    [attempt] = data["failed_attempts"]
    assert attempt["attempt"] == 1 and attempt["type"] == "RefusedScreenError"
    assert (attempt["path"], attempt["screen"]) == ("/x/r.png", "build_tutorial")
    assert (attempt["distance"], attempt["threshold"]) == (1.841, 10.0)


def test_an_adb_failure_keeps_its_command_return_code_and_stderr_as_fields(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """s59-t31's fourth gap: they were one message string in every record."""
    from traxgen.android import AdbCommandFailedError

    error = AdbCommandFailedError(cmd=["/a/adb", "-s", "emulator-5554", "shell", "monkey"],
                                  returncode=-1, stderr="timeout: after 30.0 seconds")
    render, _ = scripted_render([error, None])
    run_fresh(monkeypatch, render)
    [attempt] = sidecar(sidecars_in_tmp)["failed_attempts"]
    assert attempt["type"] == "AdbCommandFailedError"
    assert attempt["command"] == ["/a/adb", "-s", "emulator-5554", "shell", "monkey"]
    assert (attempt["returncode"], attempt["stderr"]) == (-1, "timeout: after 30.0 seconds")


def test_a_retried_pass_keeps_the_failed_attempt(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    render, _ = scripted_render([wrong_app(), None])
    status, _, _ = run_fresh(monkeypatch, render)
    data = sidecar(sidecars_in_tmp)
    assert (status, data["exit_code"], data["failure"]) == (0, 0, None)
    assert [a["attempt"] for a in data["failed_attempts"]] == [1]


def test_an_emulator_lifecycle_failure_writes_its_sidecar(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import contextlib

    import scripts.emulator as emulator

    @contextlib.contextmanager
    def session(**_: object):  # type: ignore[no-untyped-def]
        raise emulator.EmulatorLifecycleError("boot timed out")
        yield  # pragma: no cover

    monkeypatch.setattr(emulator, "session", session)
    assert script.main(["ABC1234567", "--fresh"], chime_fn=quiet) == 1
    data = sidecar(sidecars_in_tmp)
    assert_stamped(data, 1)
    assert data["failure"] == "emulator lifecycle failed: boot timed out"
    # The device never came up, so the version was never asked for.
    assert data["app_version"] is None and data["app_version_error"] is None


def test_an_unreadable_course_file_writes_its_sidecar_with_the_hash(
    sidecars_in_tmp: Path, tmp_path: Path
) -> None:
    import hashlib

    bad = tmp_path / "bad.course"
    bad.write_bytes(b"not a course")
    assert script.main(["ABC1234567", "--course", str(bad)], chime_fn=quiet) == 1
    data = sidecar(sidecars_in_tmp)
    assert_stamped(data, 1)
    assert data["course"] == {
        "path": str(bad.resolve()),
        "sha256": hashlib.sha256(b"not a course").hexdigest(),
        "bytes": 12,
    }
    assert str(data["failure"]).startswith("cannot read --course:")


def test_a_failed_control_writes_its_sidecar(
    sidecars_in_tmp: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    render = control_render(tmp_path, monkeypatch, image=GOOD, placement="inactive")
    assert run_code(monkeypatch, render, "KN6F459ZR3") == 4
    data = sidecar(sidecars_in_tmp, "rendered_KN6F459ZR3")
    assert data["code"] == "KN6F459ZR3" and data["exit_code"] == 4
    assert data["play_button"] == "inactive"
    assert data["control_problems"] == [
        "play button inactive on a control that is placed legally"
    ]
    assert data["failure"] == "control failed: " + data["control_problems"][0]


def test_a_bug_still_leaves_its_sidecar(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    render, _ = scripted_render([KeyError("bug")])
    with pytest.raises(KeyError):
        run_fresh(monkeypatch, render)
    data = sidecar(sidecars_in_tmp)
    assert_stamped(data, None)
    assert data["failure"] == "uncaught KeyError: 'bug'"


def test_a_malformed_code_writes_no_sidecar(sidecars_in_tmp: Path) -> None:
    assert script.main(["../oops"], chime_fn=quiet) == 1
    assert not sidecars_in_tmp.exists()


def test_a_failed_version_read_is_recorded_not_raised(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def no_device(ctx: object) -> str:
        raise OSError("adb: no devices")

    monkeypatch.setattr(script, "read_app_version", no_device)
    assert run(monkeypatch, fake_render(arrive=False)) == 0
    data = sidecar(sidecars_in_tmp)
    assert data["app_version"] is None
    assert data["app_version_error"] == "OSError: adb: no devices"


def test_the_sidecar_path_does_not_depend_on_the_working_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A relative --screenshot-dir is resolved once, where the run starts."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "elsewhere").mkdir()
    monkeypatch.setattr(script, "resolve_context", lambda: object())

    def render(code: str, **_: object) -> RenderResult:
        # A render that moves the working directory must not move the sidecar.
        monkeypatch.chdir(tmp_path / "elsewhere")
        return RenderResult(Path("s.png"), None)

    monkeypatch.setattr(script, "render_course", render)
    argv = ["ABC1234567", "--screenshot-dir", "out", "--name", "mine"]
    assert script.main(argv, chime_fn=quiet) == 0
    assert (tmp_path / "out" / "mine.json").exists()
    assert not (tmp_path / "elsewhere" / "out").exists()
    assert f"sidecar saved: {tmp_path / 'out' / 'mine.json'}" in capsys.readouterr().err


# --- the three-way label (s57-t21) ---------------------------------------------------


def label_run_of(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, goal_rotation: int | None
) -> dict[str, object]:
    """`finish_of` on s54-t6's route when `goal_rotation` is given (rotation 0 catches,
    1 is the planted miss), else with no course file."""
    from scripts.deliver import PLANTED_MISS_TILES
    from scripts.probe_trail_cases import course_from

    if goal_rotation is None:
        return finish_of(tmp_path, monkeypatch, None)
    tiles = list(PLANTED_MISS_TILES)
    kind, cell, _ = tiles[-1]
    tiles[-1] = (kind, cell, goal_rotation)
    return finish_of(tmp_path, monkeypatch, course_from(tuple(tiles), "t"))


def finish_of(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, course: Course | None
) -> dict[str, object]:
    """A faked render whose trail cannot tell (blank frames), button active, burst
    finished; with `course` as the course file the code came from, when given. Returns
    the sidecar's finish record."""
    from PIL import Image

    from traxgen.android import FinishReading, FinishStatus
    from traxgen.serializer import serialize_course
    from traxgen.trail import TrailReading

    before, last = tmp_path / "before.png", tmp_path / "last.png"
    for p in (before, last):
        Image.new("RGB", (2400, 1080), (40, 140, 190)).save(p)
    args = ["ABC1234567", "--reset-first", "--detect-finish"]
    if course is not None:
        course_file = tmp_path / "c.course"
        course_file.write_bytes(serialize_course(course))
        args += ["--course", str(course_file)]

    def render(code: str, *, on_menu: Callable[[MenuArrival], None], **_: object):
        return RenderResult(
            Path("s.png"), "active",
            FinishReading(FinishStatus.FINISHED, 900, 10, "sparkle burst", 30),
            TrailReading(None, "no trail beside any launch pad"),
            (before, last),
        )

    monkeypatch.setattr(script, "resolve_context", lambda: object())
    monkeypatch.setattr(script, "render_course", render)
    assert script.main(args, chime_fn=quiet) == 0
    return sidecar(script.DEFAULT_SCREENSHOT_DIR)["finish"]  # type: ignore[return-value]


def test_a_valid_course_the_trail_cannot_read_is_unverified_valid(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    finish = label_run_of(tmp_path, monkeypatch, 0)
    assert finish["label"] == "unverified valid"
    assert finish["label_burst"] == "burst says finished"  # beside it, not upgrading it
    assert "label: unverified valid (cannot tell: no trail beside any launch pad; burst says" \
        " finished)" in capsys.readouterr().err


def test_a_course_the_rules_refuse_is_rejected_in_the_render_too(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    finish = label_run_of(tmp_path, monkeypatch, 1)
    assert finish["label"] == "rejected" and "rules say invalid" in finish["label_reason"]


def test_without_a_course_file_nothing_can_be_unverified_valid(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    finish = label_run_of(tmp_path, monkeypatch, None)
    assert finish["label"] == "rejected" and "no track rules" in finish["label_reason"]


# --- the bucket marks beside the label (s59-t27) -------------------------------------


def test_a_goal_drawn_under_a_level_is_marked_goal_hidden_in_the_sidecar(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """E6YBPSFZ9B's route: the real trail reader and checker, as deliver reads them."""
    from tests.test_trail import E6

    finish = finish_of(tmp_path, monkeypatch, E6)
    assert (finish["label"], finish["goal_hidden"], finish["switch_one_marble"]) == (
        "unverified valid", True, False)


def test_a_course_the_checker_marks_switch_one_marble_carries_the_mark(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from tests.test_deliver import SWITCH_ONE_MARBLE_ROUTE
    from traxgen.boards import STANDARD_SQUARE
    from traxgen.route_search import course_of

    course = course_of(SWITCH_ONE_MARBLE_ROUTE, plate_offsets=STANDARD_SQUARE)
    finish = finish_of(tmp_path, monkeypatch, course)
    assert (finish["label"], finish["goal_hidden"], finish["switch_one_marble"]) == (
        "unverified valid", False, True)


def test_an_unmarked_course_carries_both_marks_false(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    finish = label_run_of(tmp_path, monkeypatch, 0)
    assert (finish["goal_hidden"], finish["switch_one_marble"]) == (False, False)


def test_without_a_course_file_the_switch_mark_is_null_not_false(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No rules ran, so the sidecar does not claim the course is unmarked."""
    finish = label_run_of(tmp_path, monkeypatch, None)
    assert (finish["goal_hidden"], finish["switch_one_marble"]) == (False, None)


def test_deliver_s_mark_reader_reads_the_sidecar_and_one_written_before_the_marks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The keys are deliver's, so `night_coverage.marks_of` reads a sidecar's finish
    record as it reads a deliver.json row; one written before s59-t27 reads unmarked."""
    from scripts.night_coverage import marks_of
    from tests.test_trail import E6

    finish = finish_of(tmp_path, monkeypatch, E6)
    assert marks_of(finish) == {"goal_hidden"}
    old = {k: v for k, v in finish.items() if k not in ("goal_hidden", "switch_one_marble")}
    assert marks_of(old) == frozenset()


# --- polled steps in the sidecar (s58-t32) ------------------------------------

STEP_OK = PolledStep("link-dialog", 1.0, 3, "matched")
STEP_BAD = PolledStep("the course after loaded_track_hex", 15.0, 31, "timeout")


def test_a_pass_writes_its_polled_steps(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def render(code: str, *, on_step: Callable[[PolledStep], None], **_: object) -> RenderResult:
        on_step(STEP_OK)
        return RenderResult(Path("s.png"), None)

    assert run(monkeypatch, render) == 0
    assert sidecar(sidecars_in_tmp)["polled_steps"] == [
        {"step": "link-dialog", "seconds": 1.0, "polls": 3, "outcome": "matched"}
    ]


def test_a_timed_out_step_is_named_in_the_sidecar_of_a_failed_run(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def render(code: str, *, on_step: Callable[[PolledStep], None], **_: object) -> RenderResult:
        on_step(STEP_OK)
        on_step(STEP_BAD)
        raise wrong_app()

    assert run(monkeypatch, render) == 3
    steps = sidecar(sidecars_in_tmp)["polled_steps"]
    # `run` resets first, so the render is tried twice and both attempts' steps are kept.
    assert [s["step"] for s in steps[:2]] == ["link-dialog", "the course after loaded_track_hex"]
    assert len(steps) == 4
    assert steps[1]["outcome"] == "timeout" and steps[1]["polls"] == 31


def test_a_sidecar_from_before_polled_steps_still_reads() -> None:
    """Adding a field does not bump the version, and readers default the key."""
    old = {"code": "ABC1234567", "sidecar_version": 1, "menu_arrivals": []}
    assert old.get("polled_steps", []) == []
    assert script.SIDECAR_VERSION == 1


def test_a_played_run_writes_its_tap_time_and_frame_times(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The sidecar carries the play clock, one frame time per frame kept (s58-t49)."""

    def render(code: str, **_: object) -> RenderResult:
        return RenderResult(Path("s.png"), None, play_clock=PlayClock(0.4, (1.1, 1.7, 2.3)))

    assert run(monkeypatch, render) == 0
    data = sidecar(sidecars_in_tmp)
    assert data["tap_time"] == 0.4
    assert data["frame_times"] == [1.1, 1.7, 2.3]
    assert not any("tap_time" in n or "frame_times" in n for n in data["not_exposed"])


def test_a_run_that_never_played_has_no_clock_and_an_old_sidecar_still_reads(
    sidecars_in_tmp: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert run(monkeypatch, fake_render(arrive=False)) == 0
    data = sidecar(sidecars_in_tmp)
    assert data["tap_time"] is None and data["frame_times"] == []
    # A sidecar from before s58-t49 has neither key; readers use .get, as the field's comment says.
    old = {k: v for k, v in data.items() if k not in ("tap_time", "frame_times")}
    assert old.get("tap_time") is None and old.get("frame_times", []) == []
