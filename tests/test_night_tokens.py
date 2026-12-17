# tests/test_night_tokens.py
"""night_tokens sums usage once per message id, inside the window, subagents included."""

from datetime import UTC, datetime
from pathlib import Path

import pytest

from scripts.night_tokens import default_project_dir, format_report, main, measure

FIX = Path(__file__).parent / "fixtures" / "transcripts"
SINCE = datetime(2026, 1, 1, 9, 0, tzinfo=UTC)
UNTIL = datetime(2026, 1, 1, 11, 0, tzinfo=UTC)


def test_totals_by_model_with_subagent_duplicate_and_window() -> None:
    m = measure(FIX, SINCE, UNTIL)
    # m1 counts once, at its last streamed line; m3 is before the window; s2 is after it.
    assert m.by_model["model-a"] == {
        "input": 1, "output": 20, "cache_write": 100, "cache_read": 1000}
    # m2 from the main session plus s1 from the subagent.
    assert m.by_model["model-b"] == {"input": 5, "output": 18, "cache_write": 10, "cache_read": 70}
    assert m.messages == 3
    assert m.transcripts == 2


def test_malformed_lines_are_skipped_not_fatal() -> None:
    m = measure(FIX, SINCE, UNTIL)
    assert m.skipped_lines == 2  # the non-JSON line and the message with no usage block


def test_no_until_includes_later_messages() -> None:
    m = measure(FIX, SINCE)
    assert m.by_model["model-b"]["input"] == 505
    assert m.total()["input"] == 506


def test_report_and_cli(capsys) -> None:
    out = format_report(measure(FIX, SINCE, UNTIL))
    assert "model-a" in out and "TOTAL" in out and "3 messages" in out
    assert main(["--since", "2026-01-01T09:00:00+00:00", "--until", "2026-01-01T11:00:00+00:00",
                 "--project-dir", str(FIX)]) == 0
    assert "read 2 transcripts, 3 messages" in capsys.readouterr().out


def test_default_project_dir_replaces_slashes() -> None:
    d = default_project_dir(Path("/tmp"))
    assert d.name.startswith("-") and "/" not in d.name


def test_default_project_dir_follows_claude_config_dir(monkeypatch: pytest.MonkeyPatch,
                                                      tmp_path: Path) -> None:
    """s59-t24: on the claude-max account the transcripts live under its own folder."""
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "max"))
    assert default_project_dir(Path("/tmp")).parent == tmp_path / "max" / "projects"


def test_default_project_dir_without_config_dir_is_home_claude(
        monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    assert default_project_dir(Path("/tmp")).parent == Path.home() / ".claude" / "projects"
