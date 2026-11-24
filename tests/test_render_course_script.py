# tests/test_render_course_script.py
"""The render script reports what the main-menu wait measured (s37, plan item 17(d)).

Plan #20 asks how often a cold boot loses a frame, and until renders write
sidecars (plan item 16) the script's stderr is the only place a `--fresh` run
leaves the count -- so it has to come out even when the render fails later.
The render itself is faked: this pins the wiring, not the wait.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

import scripts.render_course as script
from traxgen.android import MenuArrival, RenderResult, WrongForegroundAppError

ARRIVAL = MenuArrival(
    elapsed=47.2,
    polls=24,
    distance=0.012,
    unreadable=("main-menu poll 8: screencap returned a truncated PNG",),
)


def quiet(ok: bool, **_: object) -> str:
    return "quiet"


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
    monkeypatch.setattr(script, "_keep_evidence", lambda ctx, reason: evidence.append(reason))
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
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, image: bytes, validity: str | None
) -> Callable[..., RenderResult]:
    import hashlib

    import traxgen.android as android

    monkeypatch.setitem(android.CONTROLS, "KN6F459ZR3", hashlib.md5(GOOD).hexdigest())
    shot = tmp_path / "s.png"
    shot.write_bytes(image)

    def render(code: str, **_: object) -> RenderResult:
        return RenderResult(shot, validity)

    return render


def run_code(
    monkeypatch: pytest.MonkeyPatch, render: Callable[..., RenderResult], code: str
) -> int:
    monkeypatch.setattr(script, "resolve_context", lambda: object())
    monkeypatch.setattr(script, "render_course", render)
    return script.main([code], chime_fn=quiet)


def test_the_good_control_exits_0(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    render = control_render(tmp_path, monkeypatch, image=GOOD, validity="active")
    assert run_code(monkeypatch, render, "KN6F459ZR3") == 0


def test_a_control_with_the_wrong_hash_exits_4_without_detect_validity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    render = control_render(tmp_path, monkeypatch, image=b"a loading screen", validity=None)
    assert run_code(monkeypatch, render, "KN6F459ZR3") == 4
    assert "CONTROL FAILED: screenshot md5" in capsys.readouterr().err


def test_a_control_reading_inactive_exits_4(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    render = control_render(tmp_path, monkeypatch, image=GOOD, validity="inactive")
    assert run_code(monkeypatch, render, "KN6F459ZR3") == 4
    assert "play button inactive" in capsys.readouterr().err


def test_a_code_that_is_no_control_is_not_checked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    render = control_render(tmp_path, monkeypatch, image=b"anything", validity="inactive")
    assert run_code(monkeypatch, render, "ABC1234567") == 0



def test_a_control_with_no_screenshot_exits_4(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    control_render(tmp_path, monkeypatch, image=GOOD, validity="active")

    def render(code: str, **_: object) -> RenderResult:
        return RenderResult(tmp_path / "missing.png", "active")

    assert run_code(monkeypatch, render, "KN6F459ZR3") == 4
    assert "CONTROL FAILED: no screenshot at" in capsys.readouterr().err
