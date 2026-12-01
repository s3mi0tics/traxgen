# Path: traxgen/tests/test_analyze_run_times.py
"""Run durations from saved frames (s55-t45): pure functions offline, the real data when present."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest

from scripts.analyze_run_times import (
    SCREENS,
    Features,
    course_index,
    features,
    frame_stamps,
    group,
    is_code,
    main,
    repeat_spread,
    runs,
    spearman,
    summarise,
    timing,
)
from traxgen.generator import generate_minimal
from traxgen.parser import parse_course
from traxgen.serializer import serialize_course

STAMPS = [1.3, 1.8, 2.3, 2.8, 3.3]


def test_bracket_is_last_stop_frame_to_the_next() -> None:
    t = timing([True, True, True, False, False], 0.5, STAMPS)
    assert (t.low, t.high) == (2.3, 2.8)
    assert t.mid == pytest.approx(2.55)
    assert t.after_first == pytest.approx(1.25)
    assert t.count_estimate == pytest.approx(1.5)
    assert t.ran and t.ended and t.on_first and not t.gapped


def test_a_run_still_going_at_the_last_frame_has_no_upper_bound() -> None:
    t = timing([True] * 5, 0.5, STAMPS)
    assert t.low == 3.3 and t.high is None and t.mid is None and not t.ended


def test_no_stop_square_means_no_run() -> None:
    t = timing([False] * 3, 0.5, STAMPS[:3])
    assert not t.ran and t.low is None and t.count_estimate is None


def test_a_gap_in_the_stop_square_is_flagged() -> None:
    assert timing([True, False, True, False, False], 0.5, STAMPS).gapped


def test_no_clock_leaves_only_the_count_estimate() -> None:
    t = timing([True, True, False], 0.6, None)
    assert t.mid is None and t.first is None and t.count_estimate == pytest.approx(1.2)


def _frames(folder: Path, offsets: list[float], t0: float = 1_000_000.0) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "before.png").write_bytes(b"x")
    os.utime(folder / "before.png", (t0, t0))
    for i, dt in enumerate(offsets):
        p = folder / f"after_{i:02d}.png"
        p.write_bytes(b"x")
        os.utime(p, (t0 + dt, t0 + dt))


def test_frame_stamps_are_mtimes_after_before_png(tmp_path: Path) -> None:
    _frames(tmp_path, [1.25, 1.75, 2.5])
    assert frame_stamps(tmp_path, 3) == pytest.approx([1.25, 1.75, 2.5])


def test_frame_stamps_refuse_a_missing_or_rewritten_frame(tmp_path: Path) -> None:
    _frames(tmp_path / "missing", [1.0, 2.0])
    assert frame_stamps(tmp_path / "missing", 3) is None
    _frames(tmp_path / "rewritten", [1.0, 0.5, 2.0])
    assert frame_stamps(tmp_path / "rewritten", 3) is None


def test_spearman() -> None:
    assert spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert spearman([1, 1, 1], [1, 2, 3]) == 0.0


def _feat(pieces: int) -> Features:
    return Features(1, pieces, ("CURVE",) * pieces, 0, 0, 0, 0, False, False)


def test_group_and_spread() -> None:
    a = timing([True, True, False], 0.5, [1.3, 1.8, 2.3])   # ends 0.75 after first
    b = timing([True, True, True, False], 0.5, [1.3, 1.8, 2.3, 2.8])  # 1.25
    rows = group([("AAAAAAAAAA", a, _feat(1)), ("BBBBBBBBBB", b, _feat(2)),
                  ("BBBBBBBBBB", a, _feat(2))], lambda f: f.pieces)
    assert [(r.label, r.runs, r.courses) for r in rows] == [("1", 1, 1), ("2", 2, 1)]
    assert rows[1].low == pytest.approx(0.75) and rows[1].high == pytest.approx(1.25)
    assert repeat_spread([("BBBBBBBBBB", b, _feat(2)), ("BBBBBBBBBB", a, _feat(2))]) == [
        ("BBBBBBBBBB", 2, pytest.approx(0.5))]
    with pytest.raises(ValueError):
        summarise("empty", [("AAAAAAAAAA", timing([True], 0.5, [1.0]))])


def test_features_of_the_minimal_course() -> None:
    f = features(generate_minimal())
    assert (f.pads, f.pieces, f.rails, f.rail_cells, f.fall, f.cannon, f.level) == (
        1, 0, 0, 0, 0, False, False)


def test_index_and_runs_from_a_manifest(tmp_path: Path) -> None:
    data = serialize_course(generate_minimal())
    board = tmp_path / "board"
    board.mkdir()
    (board / "c.course").write_bytes(data)
    (board / "cases.json").write_text(json.dumps([
        {"code": "ABCDE12345", "file": "c.course", "sha256": hashlib.sha256(data).hexdigest()},
        {"code": "ZZZZZ99999", "file": "c.course", "sha256": "0" * 64},  # wrong bytes: dropped
    ]))
    run = tmp_path / "finish_frames" / "ABCDE12345" / "run_1"
    _frames(run, [1.3, 1.8, 2.3])
    (run / "frames.json").write_text(json.dumps(
        {"stop_square": [True, True, False], "median_interval": 0.5, "finish": "finished"}))
    assert set(course_index(tmp_path)) == {"ABCDE12345"}
    [r] = list(runs(tmp_path))
    assert (r.code, r.finish) == ("ABCDE12345", "finished")
    assert r.timing.after_first == pytest.approx(0.75)  # (1.8 + 2.3) / 2 - 1.3
    assert main(["--screens", str(tmp_path)]) == 0


def test_is_code() -> None:
    assert is_code("KN6F459ZR3") and not is_code("run_1") and not is_code("kn6f459zr3")


# --- the real data, when this checkout has it ------------------------------------

DELIVER = sorted(SCREENS.glob("deliver/*/deliver.json"))


@pytest.mark.skipif(not DELIVER, reason="no saved deliver runs")
def test_features_agree_with_deliver_records() -> None:
    """Rail counts and pad-minus-goal height read off the course match what deliver wrote."""
    checked = 0
    for manifest in DELIVER:
        for row in json.loads(manifest.read_text())["rows"]:
            path = manifest.parent / row["file"]
            if not path.is_file() or "rails" not in row or "heights" not in row:
                continue
            f = features(parse_course(path.read_bytes()))
            assert f.rails == len(row["rails"]), row["code"]
            assert f.fall == row["heights"][0] - row["heights"][-1], row["code"]
            checked += 1
    if not checked:
        pytest.skip("no deliver row records rails and heights")


@pytest.mark.skipif(not (SCREENS / "finish_frames").is_dir(), reason="no saved frames")
def test_runs_the_table_uses_have_a_clock() -> None:
    """Every ended run with a known course has a monotonic mtime clock and a sub-second bracket.

    Older runs (s41-s50, frames 1-2 s apart or rewritten) fail this; none has a known course.
    """
    index = course_index()
    ended = [r for r in runs() if r.timing.ended and r.code in index]
    if not ended:
        pytest.skip("no ended run with a known course")
    assert all(r.timing.width is not None and 0 < r.timing.width < 1.0 for r in ended)
