# tests/test_swap_evidence.py
"""The swap-rule evidence: its counting rules on a fixture, and its counts pinned (s58-t24)."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest

from scripts.swap_evidence import (
    BOOTS,
    UNREAD,
    Boot,
    Outcome,
    by_band,
    check_cites,
    fisher_p,
    main,
    near,
    score_rule,
    swap_near,
)

C, R, D = Outcome.CLEAN, Outcome.RETRY, Outcome.DEAD


def boot(swap: float | None, gap: int | None, outcome: Outcome = C) -> Boot:
    return Boot("x", "2026-01-01 00:00", outcome, swap, gap, None, None, ())


def test_a_reading_counts_only_when_timed_and_inside_the_window() -> None:
    assert near(15, 15) and near(-15, 15) and near(0, 15)
    assert not near(16, 15) and not near(-16, 15)
    assert not near(None, 15)


def test_swap_near_drops_far_untimed_and_unrecorded_readings() -> None:
    kept = boot(3.0, 2)
    boots = (kept, boot(3.0, 40), boot(3.0, None), boot(None, 0))
    assert swap_near(boots, 15) == [kept]


def test_bands_include_their_low_end() -> None:
    counts = by_band([boot(4.99, 0), boot(5.0, 0, D), boot(14.99, 0, R), boot(15.0, 0, D)])
    assert counts["0-5 GB"] == Counter({C: 1})
    assert counts["5-10 GB"] == Counter({D: 1})
    assert counts["10-15 GB"] == Counter({R: 1})
    assert counts["15 GB and over"] == Counter({D: 1})


def test_a_rule_stops_at_or_over_its_limit() -> None:
    s = score_rule([boot(4.9, 0, D), boot(5.0, 0, C), boot(9.0, 0, D)], 5.0)
    assert s.stopped == Counter({C: 1, D: 1})
    assert s.let_through == Counter({D: 1})


def test_fisher_p_matches_the_textbook_tea_tasting_table() -> None:
    assert fisher_p(3, 1, 1, 3) == pytest.approx(0.4857, abs=1e-4)
    assert fisher_p(4, 0, 0, 4) == pytest.approx(0.0286, abs=1e-4)


def test_check_cites_names_a_quote_its_file_does_not_hold(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("swap 3.3 GB\n")
    rows = (Boot("x", "t", C, 3.3, 0, None, None,
                 (("a.md", "swap 3.3 GB"), ("a.md", "swap 9.9 GB"), ("gone.md", "q"))),)
    missing, absent = check_cites(rows, (), root=tmp_path)
    assert missing == ["a.md: 'swap 9.9 GB'"]
    assert absent == ["gone.md"]


def test_a_record_file_that_became_a_folder_is_read_from_its_entries(tmp_path: Path) -> None:
    """s59-t57: after the record conversion `allostatik/log.md` is the folder `log/`."""
    log = tmp_path / "allostatik" / "log"
    log.mkdir(parents=True)
    (log / "s58-retired.md").write_text("11-30, 4 boots, 3 good\n")
    (log / "s57-outcomes.md").write_text("another entry\n")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "x.md").write_text("not the record\n")
    rows = (Boot("x", "t", C, 3.3, 0, None, None,
                 (("allostatik/log.md", "4 boots, 3 good"),
                  ("allostatik/log.md", "no such words"),
                  ("allostatik/decisions.md", "q"),
                  ("docs.md", "not the record"))),)
    missing, absent = check_cites(rows, (), root=tmp_path)
    assert missing == ["allostatik/log.md: 'no such words'"]
    # decisions.md has neither file nor folder; docs.md is no record file, so its
    # folder is never read for it.
    assert absent == ["allostatik/decisions.md", "docs.md"]


def test_a_record_file_that_is_present_is_read_as_before(tmp_path: Path) -> None:
    (tmp_path / "allostatik" / "log").mkdir(parents=True)
    (tmp_path / "allostatik" / "log" / "s1-outcomes.md").write_text("only in the folder\n")
    (tmp_path / "allostatik" / "log.md").write_text("in the file\n")
    rows = (Boot("x", "t", C, 3.3, 0, None, None,
                 (("allostatik/log.md", "in the file"),
                  ("allostatik/log.md", "only in the folder"))),)
    missing, absent = check_cites(rows, (), root=tmp_path)
    assert missing == ["allostatik/log.md: 'only in the folder'"]
    assert absent == []


def test_every_cited_quote_is_in_its_file() -> None:
    missing, absent = check_cites(BOOTS, UNREAD)
    assert missing == []
    assert all(not p.startswith("allostatik/") for p in absent)


def test_the_record_holds_35_boots_and_31_more_counted() -> None:
    assert len(BOOTS) == 35
    assert Counter(b.outcome for b in BOOTS) == Counter({C: 12, R: 10, D: 13})
    assert sum(u.boots for u in UNREAD) == 31


def test_pinned_counts_within_15_minutes() -> None:
    near_boots = swap_near(BOOTS, 15)
    assert len(near_boots) == 27
    assert by_band(near_boots) == {
        "0-5 GB": Counter({C: 6, R: 4, D: 4}),
        "5-10 GB": Counter({D: 1}),
        "10-15 GB": Counter({C: 3, R: 1, D: 1}),
        "15 GB and over": Counter({C: 1, R: 2, D: 4}),
    }
    five = score_rule(near_boots, 5.0)
    assert five.stopped == Counter({C: 4, R: 3, D: 6})
    assert five.let_through == Counter({C: 6, R: 4, D: 4})
    assert five.dead_p == pytest.approx(0.44, abs=0.01)


def test_pinned_counts_within_30_minutes() -> None:
    near_boots = swap_near(BOOTS, 30)
    assert len(near_boots) == 32
    assert by_band(near_boots)["15 GB and over"] == Counter({C: 1, R: 2, D: 7})
    assert score_rule(near_boots, 15.0).dead_p == pytest.approx(0.05, abs=0.01)


def test_the_cli_prints_the_table_and_the_counted_boots(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    out = capsys.readouterr().out
    assert "Swap read within 15 min of the boot: 27 of 35 rows." in out
    assert "Boots counted, not listed: 31" in out
    assert "s58-t19 round 1: clean, no value recorded" in out
