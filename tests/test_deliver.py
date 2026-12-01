"""deliver: a palette in, only share codes finished by trail out (s55-t7).

Path: traxgen/tests/test_deliver.py
"""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest
from PIL import Image

import scripts.deliver as deliver
from traxgen.android import FinishReading, FinishStatus
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.plates import STANDARD_SQUARE
from traxgen.route_search import Route, order_key, search
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import TrailReading
from traxgen.types import TileKind


@pytest.fixture(scope="module")
def six() -> list[deliver.Candidate]:
    return deliver.candidates(PRO_VERTICAL_STARTER_SET, 6, 2)


def test_spread_reaches_six_launch_pads_not_one(six: list[deliver.Candidate]) -> None:
    pads = {c.route.tiles[0][1] for c in six}
    assert len(pads) == 6
    assert all(check_course(c.course).status is TrackStatus.VALID for c in six)
    assert all(len(c.route.middle) == 2 for c in six)


def test_spread_takes_every_route_when_there_are_fewer_than_asked() -> None:
    routes = list(search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=0))
    assert deliver.spread(routes[:4], 10) == sorted(routes[:4], key=order_key)
    assert deliver.spread([], 3) == []


def test_candidates_clear_the_toolbar(six: list[deliver.Candidate]) -> None:
    assert all(deliver.readable(c.route) for c in six)


# --- only a finish by trail is handed out ----------------------------------------

BURST_HIT = FinishReading(FinishStatus.FINISHED, 900, 10, "sparkle burst", 30)
BURST_MISS = FinishReading(FinishStatus.NOT_FINISHED, 9, 10, "no burst", 0)


def _fake_play(outcomes: dict[int, str]):
    """A player that saves blank frames; `outcomes` by candidate index: error or frames."""
    def play_all(plan: list[tuple[str, Path]]) -> dict[str, dict[str, object]]:
        out = {}
        for i, (code, folder) in enumerate(plan):
            if outcomes.get(i) == "error":
                out[code] = {"attempt": 2, "error": "RefusedScreenError: build tutorial"}
                continue
            blank = Image.new("RGB", (2400, 1080), (40, 140, 190))
            blank.save(folder / "before.png")
            blank.save(folder / "after_00.png")
            out[code] = {"attempt": 1, "frames": 1}
        return out
    return play_all


def test_only_codes_finished_by_trail_are_delivered(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # by candidate: 0 trail finished, 1 trail missed, 2 unread + burst (a guess),
    # 3 load failed, 4 trail finished, 5 trail finished
    trails = [TrailReading(True, "1 of 1 trails end in a goal"),
              TrailReading(False, "1 of 1 trails end outside a goal"),
              TrailReading(None, "no trail beside any launch pad"),
              None,
              TrailReading(True, "1 of 1 trails end in a goal"),
              TrailReading(True, "1 of 1 trails end in a goal")]
    calls = iter(t for t in trails if t is not None)
    monkeypatch.setattr(deliver, "judge_trail", lambda *a: next(calls))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_HIT)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six)
    codes = iter(f"CODE{i:06d}" for i in range(6))
    rc = deliver.main(["--count", "3"], upload=lambda data: next(codes),
                      play_all=_fake_play({3: "error"}), out_root=tmp_path)
    assert rc == 0
    assert capsys.readouterr().out.split() == ["CODE000000", "CODE000004", "CODE000005"]
    [run] = list(tmp_path.iterdir())
    manifest = json.loads((run / "deliver.json").read_text())
    assert manifest["delivered"] == ["CODE000000", "CODE000004", "CODE000005"]
    verdicts = [r["verdict"] for r in manifest["rows"]]
    assert verdicts == ["finished", "not_finished", "finished", "no run", "finished", "finished"]
    assert manifest["rows"][2]["delivered"] is False  # the burst's guess is not handed out
    for row in manifest["rows"]:
        assert (run / row["file"]).exists()


def test_fewer_finished_than_wanted_exits_3(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(deliver, "judge_trail", lambda *a: TrailReading(False, "out"))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_MISS)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six[:2])
    codes = iter(["AAAAAAAAAA", "BBBBBBBBBB"])
    stdout = io.StringIO()
    monkeypatch.setattr("sys.stdout", stdout)
    rc = deliver.main(["--count", "1"], upload=lambda d: next(codes),
                      play_all=_fake_play({}), out_root=tmp_path)
    assert rc == 3
    assert stdout.getvalue() == ""


def test_each_candidate_is_judged_with_its_own_bytes(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen = []

    def judge_trail(before, last, layout):
        seen.append(layout.pads)
        return TrailReading(True, "ok")

    monkeypatch.setattr(deliver, "judge_trail", judge_trail)
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_HIT)
    codes = iter(f"C{i:09d}" for i in range(3))
    rows = deliver.run(six[:3], tmp_path, upload=lambda d: next(codes),
                       play_all=_fake_play({}))
    assert [p[0][1] for p in seen] == [
        (c.route.tiles[0][1].y, c.route.tiles[0][1].x) for c in six[:3]
    ]
    assert [r["sha256"] for r in rows] == [c.sha256 for c in six[:3]]


def test_a_malformed_palette_is_a_usage_error() -> None:
    with pytest.raises(SystemExit) as exc:
        deliver.main(["--pieces", "FOO=1"])
    assert exc.value.code == 2


def test_with_keeps_only_routes_holding_one_of_the_kinds() -> None:
    using = frozenset({TileKind.SWITCH_LEFT, TileKind.GOAL_BASIN})
    found = deliver.candidates(PRO_VERTICAL_STARTER_SET, 6, 2, using)
    assert len(found) == 6
    assert all({k for k, _, _ in c.route.tiles} & using for c in found)


def test_with_rail_keeps_only_routes_down_a_rail() -> None:
    found = deliver.candidates(PRO_VERTICAL_STARTER_SET, 4, 1, rails=True, rail_only=True)
    assert len(found) == 4
    assert all(c.route.rails for c in found)
    assert all(len(c.course.rail_construction_data) == 1 for c in found)


def test_a_course_the_trail_reader_refuses_is_judged_by_burst_and_never_handed_out(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """s55-t32: a level course crashed deliver's judge; now the burst answers, as a guess."""
    from traxgen.trail import TrailUnreadableError

    def refuse(course):
        raise TrailUnreadableError("no trail reading measured for CATCH, DROP")

    monkeypatch.setattr(deliver, "trail_layout", refuse)
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_HIT)
    codes = iter(["LEVELCODE1"])
    rows = deliver.run(six[:1], tmp_path, upload=lambda d: next(codes), play_all=_fake_play({}))
    assert rows[0]["verdict"] == "finished" and rows[0]["delivered"] is False
    assert "a guess" in rows[0]["source"]


def test_a_judge_that_fails_leaves_every_code_on_disk(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """s55-t34: one failing judgement is that candidate's verdict, and played.json was
    written before any judging."""
    calls = iter([RuntimeError("boom"), TrailReading(True, "1 of 1 trails end in a goal")])

    def judge_trail(*_a):
        value = next(calls)
        if isinstance(value, Exception):
            raise value
        return value

    monkeypatch.setattr(deliver, "judge_trail", judge_trail)
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_HIT)
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2"])
    rows = deliver.run(six[:2], tmp_path, upload=lambda d: next(codes), play_all=_fake_play({}))
    assert [r["verdict"] for r in rows] == ["error", "finished"]
    assert "boom" in rows[0]["source"] and rows[0]["delivered"] is False
    played = json.loads((tmp_path / "played.json").read_text())
    assert [r["code"] for r in played] == ["AAAAAAAAA1", "AAAAAAAAA2"]


def test_spread_checks_only_from_each_pick_and_never_repeats() -> None:
    """s55-t36: validity is asked of picks, skipping forward past a failure."""
    routes = list(search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1))
    asked: list[Route] = []
    first_bad = sorted(routes, key=order_key)[0]

    def valid(r: Route) -> bool:
        asked.append(r)
        return r != first_bad

    picks = deliver.spread(routes, 4, valid)
    assert len(picks) == 4 and len(set(picks)) == 4
    assert first_bad not in picks
    assert len(asked) <= 4 + 1


# --- level courses, read by trail (s55-t40) --------------------------------------


def test_level_candidates_are_ones_the_trail_reader_takes() -> None:
    from traxgen.trail import trail_layout

    drops = frozenset({TileKind.DROP, TileKind.SPIRAL})
    found = deliver.candidates(PRO_VERTICAL_STARTER_SET, 3, 1, drops, levels=True)
    assert len(found) == 3
    for c in found:
        layout = trail_layout(c.course)
        assert layout.relays and layout.drops


LEVEL_RUN = Path("screenshots/deliver/20261201-035839")


def test_a_level_course_finished_by_trail_is_handed_out() -> None:
    """s55-t37's four level courses, all finished by burst, judged again from their
    saved frames: each is now finished by trail, so each is handed out."""
    from traxgen.parser import parse_course

    if not (LEVEL_RUN / "deliver.json").exists():
        pytest.skip("no s55-t37 level run on this machine")
    for row in json.loads((LEVEL_RUN / "deliver.json").read_text())["rows"]:
        data = (LEVEL_RUN / row["file"]).read_bytes()
        cand = deliver.Candidate(row["name"], None, parse_course(data), data)  # type: ignore[arg-type]
        folder = LEVEL_RUN / row["code"]
        record = json.loads((folder / "frames.json").read_text())
        verdict = deliver.judge(cand, folder, record)
        assert verdict["delivered"] is True, (row["code"], verdict["source"])
        assert verdict["source"].startswith("by trail")
