"""deliver: a palette in, only share codes finished by trail out (s55-t7).

Path: traxgen/tests/test_deliver.py
"""

from __future__ import annotations

import hashlib
import io
import json
import time
from pathlib import Path

import pytest
from PIL import Image

import scripts.deliver as deliver
from traxgen import android
from traxgen.android import FinishReading, FinishStatus
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.route_search import Route
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import TrailReading
from traxgen.types import TileKind


@pytest.fixture(scope="module")
def six() -> list[deliver.Candidate]:
    return deliver.candidates(PRO_VERTICAL_STARTER_SET, 6, 2)


def test_candidates_reach_six_launch_pads_not_one(six: list[deliver.Candidate]) -> None:
    pads = {c.route.tiles[0][1] for c in six}
    assert len(pads) == 6
    assert all(check_course(c.course).status is TrackStatus.VALID for c in six)
    assert all(len(c.route.middle) == 2 for c in six)


def test_candidates_spread_over_middle_kinds(six: list[deliver.Candidate]) -> None:
    """s55-t55: picking by `order_key` alone gave curves only (s55-t51)."""
    kinds = {k for c in six for k, _, _ in c.route.middle}
    assert len(kinds) >= 4


def test_candidates_are_fewer_when_few_routes_exist() -> None:
    found = deliver.candidates(PRO_VERTICAL_STARTER_SET, 500, 0)
    assert 0 < len(found) < 500
    assert len({c.route.tiles[0][1] for c in found}) == len(found)


def test_candidates_clear_the_toolbar(six: list[deliver.Candidate]) -> None:
    assert all(deliver.readable(c.route) for c in six)


# --- only a finish by trail is handed out ----------------------------------------

BURST_HIT = FinishReading(FinishStatus.FINISHED, 900, 10, "sparkle burst", 30)
BURST_MISS = FinishReading(FinishStatus.NOT_FINISHED, 9, 10, "no burst", 0)


GRADER_CODES = (deliver.CONTROL_CODE, deliver.PLANTED_MISS_CODE)
CONTROL_PNG = b"the control as it always renders"


@pytest.fixture(autouse=True)
def _control_hash(monkeypatch: pytest.MonkeyPatch) -> None:
    """The fake control render's bytes stand in for D115's hash."""
    monkeypatch.setitem(android.CONTROLS, deliver.CONTROL_CODE,
                        hashlib.md5(CONTROL_PNG).hexdigest())


def _fake_play(outcomes: dict[int, str], control_png: bytes = CONTROL_PNG):
    """A player that saves blank frames; `outcomes` by candidate index: error or frames.
    The control and the planted miss (s55-t73) are not counted in the index: the
    control writes `control_png` as its rendered.png, both save blank frames."""
    def play_all(plan: list[tuple[str, Path]]) -> dict[str, dict[str, object]]:
        out = {}
        i = -1
        for code, folder in plan:
            if code in GRADER_CODES:
                if code == deliver.CONTROL_CODE:
                    (folder / "rendered.png").write_bytes(control_png)
                blank = Image.new("RGB", (2400, 1080), (40, 140, 190))
                blank.save(folder / "before.png")
                blank.save(folder / "after_00.png")
                out[code] = {"attempt": 1, "placement": "active", "frames": 1}
                continue
            i += 1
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
    # the planted miss first (s55-t73), then by candidate: 0 trail finished, 1 trail
    # missed, 2 unread + burst (a guess), 3 load failed, 4 trail finished, 5 trail finished
    trails = [TrailReading(False, "1 of 1 trails end outside a goal"),
              TrailReading(True, "1 of 1 trails end in a goal"),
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
    assert manifest["grader"] == "ok"
    assert manifest["planted_miss"]["verdict"] == "not_finished"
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


def test_candidates_never_check_trail_readability_of_every_route(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The costly trail check is asked of routes considered as picks, not of every
    candidate a visited pad holds (s55-t55)."""
    asked: list[Route] = []
    real = deliver.trail_readable

    def counting(route: Route) -> bool:
        asked.append(route)
        return real(route)

    monkeypatch.setattr(deliver, "trail_readable", counting)
    found = deliver.candidates(PRO_VERTICAL_STARTER_SET, 4, 2)
    assert len(found) == 4
    assert len(asked) <= 8


def test_candidates_skip_a_route_the_trail_reader_refuses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    refused: set[Route] = set()

    def first_refused(route: Route) -> bool:
        if not refused:
            refused.add(route)
            return False
        return route not in refused

    monkeypatch.setattr(deliver, "trail_readable", first_refused)
    found = deliver.candidates(PRO_VERTICAL_STARTER_SET, 4, 2)
    assert len(found) == 4
    assert not refused & {c.route for c in found}


@pytest.fixture(scope="module")
def eight_deep() -> tuple[list[deliver.Candidate], float]:
    # CPU time, not wall time: under parallel workers or another agent's load the wall
    # clock is mostly waiting, and s57-t6 saw this bound fail on it (s57-t16).
    start = time.process_time()
    found = deliver.candidates(PRO_VERTICAL_STARTER_SET, 8, 3, rails=True)
    return found, time.process_time() - start


def test_depth_3_with_rails_spreads_over_pads_and_kinds_quickly(
    eight_deep: tuple[list[deliver.Candidate], float],
) -> None:
    """s55-t55's targets: 8 picks in under 60 s (listing took minutes), on at least 6
    pads, with at least 4 distinct middle kinds among them (s55-t51: curves only)."""
    found, seconds = eight_deep
    assert len(found) == 8
    assert seconds < 60
    assert len({c.route.tiles[0][1] for c in found}) >= 6
    assert len({k for c in found for k, _, _ in c.route.middle}) >= 4
    assert all(len(c.route.middle) == 3 for c in found)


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


# --- the grader checks itself in every boot (s55-t73) ----------------------------


def test_the_planted_miss_is_the_course_uploaded_as_nejm79wso7() -> None:
    """Its sha256 is cases.json's for `miss`; planted_miss() refuses any other bytes."""
    miss = deliver.planted_miss()
    assert miss.sha256 == deliver.PLANTED_MISS_SHA256
    assert check_course(miss.course).status is TrackStatus.INVALID


def _deliver(six, tmp_path, monkeypatch, *, miss_trail, control_png=CONTROL_PNG,
             extra=()):
    """deliver.main on two candidates whose trails both finish; the planted miss's
    trail is `miss_trail`. Returns (exit code, stdout, deliver.json)."""
    trails = iter([miss_trail] + [TrailReading(True, "1 of 1 trails end in a goal")] * 2)
    monkeypatch.setattr(deliver, "judge_trail", lambda *a: next(trails))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_MISS)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six[:2])
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2"])
    stdout = io.StringIO()
    monkeypatch.setattr("sys.stdout", stdout)
    rc = deliver.main(["--count", "2", *extra], upload=lambda d: next(codes),
                      play_all=_fake_play({}, control_png), out_root=tmp_path)
    [run] = list(tmp_path.iterdir())
    return rc, stdout.getvalue(), json.loads((run / "deliver.json").read_text())


def test_a_control_that_hashes_wrong_delivers_nothing(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    rc, out, manifest = _deliver(six, tmp_path, monkeypatch,
                                 miss_trail=TrailReading(False, "out"),
                                 control_png=b"a loading screen")
    assert rc == deliver.EXIT_GRADER_FAILED == 5
    assert out == ""
    assert manifest["delivered"] == []
    assert manifest["grader"].startswith("failed: control KN6F459ZR3: screenshot md5")
    assert all(r["delivered"] is False and "withheld" in r for r in manifest["rows"])
    assert [r["verdict"] for r in manifest["rows"]] == ["finished", "finished"]


def test_a_planted_miss_read_finished_delivers_nothing(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    rc, out, manifest = _deliver(six, tmp_path, monkeypatch,
                                 miss_trail=TrailReading(True, "1 of 1 trails end in a goal"))
    assert rc == 5
    assert out == ""
    assert manifest["delivered"] == []
    assert manifest["grader"].startswith("failed: planted miss NEJM79WSO7 read finished")


def test_a_planted_miss_that_never_played_delivers_nothing(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No run is no check: an unplayed miss must not pass as a miss."""
    real = _fake_play({})

    def miss_fails(plan):
        records = real(plan)
        records[deliver.PLANTED_MISS_CODE] = {"attempt": 2, "error": "RefusedScreenError"}
        return records

    trails = iter([TrailReading(True, "ok")] * 2)
    monkeypatch.setattr(deliver, "judge_trail", lambda *a: next(trails))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_MISS)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six[:2])
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2"])
    rc = deliver.main(["--count", "1"], upload=lambda d: next(codes),
                      play_all=miss_fails, out_root=tmp_path)
    assert rc == 5
    [run] = list(tmp_path.iterdir())
    grader = json.loads((run / "deliver.json").read_text())["grader"]
    assert grader.startswith("failed: planted miss NEJM79WSO7 not judged")


def test_both_grader_checks_pass_and_delivery_is_normal(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    rc, out, manifest = _deliver(six, tmp_path, monkeypatch,
                                 miss_trail=TrailReading(False, "out"))
    assert rc == 0
    assert out.split() == ["AAAAAAAAA1", "AAAAAAAAA2"]
    assert manifest["grader"] == "ok"
    assert manifest["control"]["code"] == "KN6F459ZR3"
    assert manifest["planted_miss"]["sha256"] == deliver.PLANTED_MISS_SHA256


def test_the_grader_plays_first_in_the_same_boot(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    plans = []
    real = _fake_play({})

    def recording(plan):
        plans.append([code for code, _ in plan])
        return real(plan)

    monkeypatch.setattr(deliver, "judge_trail", lambda *a: TrailReading(False, "out"))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_MISS)
    codes = iter(["AAAAAAAAA1"])
    deliver.play_and_judge(six[:1], tmp_path, upload=lambda d: next(codes),
                           play_all=recording)
    assert plans == [["KN6F459ZR3", "NEJM79WSO7", "AAAAAAAAA1"]]


def test_no_controls_skips_the_grader(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """--no-controls: the control would fail, but it is never played."""
    trails = iter([TrailReading(True, "ok")] * 2)
    monkeypatch.setattr(deliver, "judge_trail", lambda *a: next(trails))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_MISS)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six[:2])
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2"])
    played = []

    def player(plan):
        played.extend(code for code, _ in plan)
        return _fake_play({}, b"wrong")(plan)

    rc = deliver.main(["--count", "2", "--no-controls"], upload=lambda d: next(codes),
                      play_all=player, out_root=tmp_path)
    assert rc == 0
    assert not set(played) & set(GRADER_CODES)
    [run] = list(tmp_path.iterdir())
    assert json.loads((run / "deliver.json").read_text())["grader"] == "skipped"
