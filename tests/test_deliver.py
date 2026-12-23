"""deliver: a palette in, labelled share codes out, verified or unverified valid (s55-t7, D134).

Path: traxgen/tests/test_deliver.py
"""

from __future__ import annotations

import dataclasses
import hashlib
import io
import itertools
import json
import re
import time
from collections.abc import Callable, Sequence
from pathlib import Path

import pytest
from PIL import Image

import scripts.deliver as deliver
import scripts.night as night
from scripts.night_coverage import placements, reachable
from traxgen import android
from traxgen import trail as trail_mod
from traxgen.__main__ import palette, parse_pieces
from traxgen.android import FinishReading, FinishStatus
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.parser import parse_course
from traxgen.route_search import Route, _is_valid, course_of, search
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, TrackVerdict, check_course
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


GRADER_CODES = (deliver.CONTROL_CODE, deliver.PLANTED_MISS_CODE,
                deliver.PLANTED_LEVEL_MISS_CODE)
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
              TrailReading(False, "1 of 1 trails end outside a goal"),
              TrailReading(True, "1 of 1 trails end in a goal"),
              TrailReading(False, "1 of 1 trails end outside a goal"),
              TrailReading(None, "no trail beside any launch pad"),
              None,
              TrailReading(True, "1 of 1 trails end in a goal"),
              TrailReading(True, "1 of 1 trails end in a goal")]
    calls = iter(t for t in trails if t is not None)
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: next(calls))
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
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: TrailReading(False, "out"))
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

    monkeypatch.setattr(trail_mod, "judge_trail", judge_trail)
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

    monkeypatch.setattr(trail_mod, "layout_and_hidden", refuse)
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

    monkeypatch.setattr(trail_mod, "judge_trail", judge_trail)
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


def test_a_rails_round_picks_routes_down_rails(
    eight_deep: tuple[list[deliver.Candidate], float],
) -> None:
    """s58's night round 3 (`--rails`, depth 3) placed no rail in any of its ten picks
    (s58-t67), so it played the plain round's courses (s59-t2)."""
    found, _ = eight_deep
    assert any(c.route.rails for c in found)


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


TRAIL_OUT = TrailReading(False, "out")


def _deliver(six, tmp_path, monkeypatch, *, miss_trail, control_png=CONTROL_PNG,
             extra=(), level_miss_trail=TRAIL_OUT):
    """deliver.main on two candidates whose trails both finish; the planted miss's
    trail is `miss_trail`. Returns (exit code, stdout, deliver.json)."""
    trails = iter([miss_trail, level_miss_trail]
                  + [TrailReading(True, "1 of 1 trails end in a goal")] * 2)
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: next(trails))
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

    trails = iter([TrailReading(False, "out")] + [TrailReading(True, "ok")] * 2)
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: next(trails))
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

    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: TrailReading(False, "out"))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_MISS)
    codes = iter(["AAAAAAAAA1"])
    deliver.play_and_judge(six[:1], tmp_path, upload=lambda d: next(codes),
                           play_all=recording)
    assert plans == [["KN6F459ZR3", "NEJM79WSO7", "9SJW2ZA42P", "AAAAAAAAA1"]]


def test_no_controls_skips_the_grader(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """--no-controls: the control would fail, but it is never played."""
    trails = iter([TrailReading(True, "ok")] * 2)
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: next(trails))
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


# --- what the night runner reads (s58-t2) -------------------------------------------


def test_uploads_json_lists_every_upload_even_when_the_boot_dies(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The night counts uploads from deliver's own record; a run that dies in its boot
    writes no played.json, so uploads.json is the only record of what it uploaded."""
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six[:3])
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2", "AAAAAAAAA3"])

    def boot_dies(plan):
        raise RuntimeError("device checks failed after cold boot")

    out = tmp_path / "round"
    with pytest.raises(RuntimeError):
        deliver.main(["--count", "2", "--out", str(out)], upload=lambda d: next(codes),
                     play_all=boot_dies, out_root=tmp_path / "unused")
    record = json.loads((out / "uploads.json").read_text())
    assert record["candidates"] == 3
    assert [u["code"] for u in record["uploaded"]] == ["AAAAAAAAA1", "AAAAAAAAA2",
                                                       "AAAAAAAAA3"]
    assert [u["sha256"] for u in record["uploaded"]] == [c.sha256 for c in six[:3]]
    assert not (out / "played.json").exists()
    assert not (tmp_path / "unused").exists()


def test_grader_problems_are_recorded_per_check(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A wrong control and a sound miss: the night tells a grader alarm from a dead
    boot by which check ran and failed, so each check carries its own problems."""
    rc, _out, manifest = _deliver(six, tmp_path, monkeypatch,
                                  miss_trail=TrailReading(False, "out"),
                                  control_png=b"a loading screen")
    assert rc == 5
    assert manifest["control"]["error"] is None
    assert manifest["control"]["problems"][0].startswith("control KN6F459ZR3: screenshot md5")
    assert manifest["planted_miss"]["problems"] == []


@pytest.mark.integration
def test_the_night_reads_a_boot_whose_candidates_never_loaded_as_a_dead_boot(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The grader's codes loaded and passed, then neither candidate did. Nothing was
    judged, so it is no miss (s59-t1)."""
    trails = iter([TrailReading(False, "out")] * 2)  # the two planted misses
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: next(trails))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_MISS)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six[:2])
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2"])
    rc = deliver.main(["--count", "1"], upload=lambda d: next(codes),
                      play_all=_fake_play({0: "error", 1: "error"}), out_root=tmp_path)
    [run] = list(tmp_path.iterdir())
    assert rc == deliver.EXIT_SHORT
    assert json.loads((run / "deliver.json").read_text())["grader"] == "ok"
    reading = night.read_deliver(run, rc)
    assert reading.outcome is night.Outcome.DEAD_BOOT
    assert reading.detail == "the grader passed and none of its 2 candidates played"


# --- --cover aims the picks at placements no handed-out course holds (s57-t18) ------

COVER_PIECES = "STARTER=1,GOAL_RAIL=1,CURVE=2"


def _small() -> Inventory:
    return palette(PRO_VERTICAL_STARTER_SET, parse_pieces(COVER_PIECES))


def _no_device(*_a, **_k):
    raise AssertionError("a dry run must not upload or play")


@pytest.fixture(autouse=True)
def _shallow_cover(monkeypatch: pytest.MonkeyPatch) -> None:
    """The cover walk at depth 1 here: the property is the same, the walk far shorter."""
    monkeypatch.setattr(deliver, "COVER_MAX_MIDDLE", 1)


@pytest.fixture(scope="module")
def cover_plan(tmp_path_factory: pytest.TempPathFactory) -> deliver.CoverPlan:
    # An empty deliver folder: nothing handed out, so every reachable placement is missing.
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(deliver, "COVER_MAX_MIDDLE", 1)
        return deliver.cover_candidates(_small(), 6, 2, root=tmp_path_factory.mktemp("deliver"))


def test_each_cover_pick_holds_a_placement_no_earlier_pick_holds(
    cover_plan: deliver.CoverPlan,
) -> None:
    aimed = [(c, g) for c, g in zip(cover_plan.candidates, cover_plan.covers, strict=True) if g]
    assert aimed, "the empty folder leaves something missing"
    covered: set = set()
    for c, gain in aimed:
        assert gain <= placements(c.route) & cover_plan.pool.missing
        assert not gain & covered
        covered |= gain
    # The aimed picks come first; spread fill-ins, if any, after them.
    first_fill = next((i for i, g in enumerate(cover_plan.covers) if not g), None)
    if first_fill is not None:
        assert not any(cover_plan.covers[first_fill:])


def test_cover_picks_pass_delivers_checks(cover_plan: deliver.CoverPlan) -> None:
    for c in cover_plan.candidates:
        assert check_course(c.course).status is TrackStatus.VALID
        assert deliver.trail_readable(c.route)
        assert deliver.readable(c.route)
    assert len({c.route for c in cover_plan.candidates}) == len(cover_plan.candidates)


def test_cover_falls_back_to_spread_sampling_when_nothing_is_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    inventory = _small()
    everything = reachable(inventory, max_middle=deliver.COVER_MAX_MIDDLE,
                           max_rails=deliver.COVER_MAX_RAILS)
    monkeypatch.setattr(deliver, "seen_placements", lambda root: set(everything))
    plan = deliver.cover_candidates(inventory, 4, 1, root=tmp_path)
    assert not plan.pool.missing
    assert not any(plan.covers)
    spread = deliver.candidates(inventory, 4, 1)
    assert [c.sha256 for c in plan.candidates] == [c.sha256 for c in spread]


def test_dry_run_without_cover_prints_todays_picks_and_touches_no_device(
    tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    rc = deliver.main(["--dry-run", "--pieces", COVER_PIECES, "--count", "2",
                       "--max-pieces", "2"],
                      upload=_no_device, play_all=_no_device, out_root=tmp_path)
    assert rc == 0
    assert not list(tmp_path.iterdir())
    lines = capsys.readouterr().out.splitlines()
    today = deliver.candidates(_small(), 4, 2)
    assert [line.split()[1] for line in lines] == [c.sha256[:12] for c in today]
    assert not any("covers" in line for line in lines)


def test_dry_run_with_a_seed_prints_other_picks_and_the_same_seed_the_same_ones(
    tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    """The night runner gives each round its own `--seed` (s59-t2)."""
    def picks(*seed: str) -> list[str]:
        rc = deliver.main(["--dry-run", "--pieces", COVER_PIECES, "--count", "2",
                           "--max-pieces", "2", *seed],
                          upload=_no_device, play_all=_no_device, out_root=tmp_path)
        assert rc == 0
        return [line.split()[1] for line in capsys.readouterr().out.splitlines()]

    today, one, two = picks(), picks("--seed", "1"), picks("--seed", "2")
    assert one == picks("--seed", "1")
    assert one != today and one != two
    assert len(one) == len(two) == 4
    assert not list(tmp_path.iterdir())


def test_dry_run_with_cover_names_what_each_pick_covers(
    tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    rc = deliver.main(["--dry-run", "--cover", "--pieces", COVER_PIECES, "--count", "3",
                       "--max-pieces", "1"],
                      upload=_no_device, play_all=_no_device, out_root=tmp_path)
    assert rc == 0
    out = capsys.readouterr().out
    assert out.startswith("missing: ")
    assert " covers: " in out
    assert "covered by these picks: " in out


def test_the_factored_filter_accepts_what_the_inline_one_did() -> None:
    """Default unchanged: `candidates`' filter moved into `route_filter`; over every
    route of a small walk, with each flag, it answers as the old lambda did."""
    from traxgen.route_search import _candidates, _plates

    def old(using, rail_only, climb_only):
        return lambda r: deliver.readable(r) \
            and (not using or bool({k for k, _, _ in r.tiles} & using)) \
            and (not rail_only or bool(r.rails)) \
            and (not climb_only or any(drop < 0 for _, _, drop in r.rails))

    routes = list(_candidates(PRO_VERTICAL_STARTER_SET, _plates(deliver.STANDARD_SQUARE),
                              1, True, 1, 0, True))
    for using in (frozenset(), frozenset({TileKind.CANNON})):
        for rail_only in (False, True):
            for climb_only in (False, True):
                new = deliver.route_filter(using, rail_only=rail_only, climb_only=climb_only)
                was = old(using, rail_only, climb_only)
                assert [new(r) for r in routes] == [was(r) for r in routes]


# --- three labels: verified and unverified valid are handed out (s57-t21) ----------

VALID = TrackVerdict(TrackStatus.VALID, "every route ends in a goal")


def _active(outcomes: dict[int, str]):
    """`_fake_play`, with every candidate's play button read active."""
    real = _fake_play(outcomes)

    def play_all(plan):
        records = real(plan)
        for record in records.values():
            if "error" not in record:
                record["placement"] = "active"
        return records
    return play_all


def test_unverified_valid_codes_are_handed_out_labelled_after_the_verified(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # the planted miss, then: 0 unread, 1 seen to miss, 2 finished, 3 unread, 4 load
    # failed, 5 finished
    trails = iter([TrailReading(False, "1 of 1 trails end outside a goal"),
                   TrailReading(False, "1 of 1 trails end outside a goal"),
                   TrailReading(None, "goal drawn under the level"),
                   TrailReading(False, "1 of 1 trails end outside a goal"),
                   TrailReading(True, "1 of 1 trails end in a goal"),
                   TrailReading(None, "no trail beside any launch pad"),
                   TrailReading(True, "1 of 1 trails end in a goal")])
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: next(trails))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_HIT)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six)
    codes = iter(f"CODE{i:06d}" for i in range(6))
    rc = deliver.main(["--count", "3"], upload=lambda data: next(codes),
                      play_all=_active({4: "error"}), out_root=tmp_path)
    assert rc == 0
    assert capsys.readouterr().out.splitlines() == [
        "CODE000002", "CODE000005", "CODE000000 unverified valid",
    ]
    [run] = list(tmp_path.iterdir())
    manifest = json.loads((run / "deliver.json").read_text())
    assert manifest["grader"] == "ok"
    assert manifest["delivered"] == ["CODE000002", "CODE000005", "CODE000000"]
    assert manifest["unverified"] == ["CODE000000"]
    labels = [r["label"] for r in manifest["rows"]]
    assert labels == ["unverified valid", "rejected", "verified", "unverified valid",
                      "not played", "verified"]
    # a seen miss is never handed out, and the burst stays beside the label
    assert manifest["rows"][1]["delivered"] is False
    assert manifest["rows"][0]["label_burst"] == "burst says finished"
    assert manifest["rows"][0]["verdict"] == "finished"  # the old reading, unchanged


@pytest.mark.parametrize(
    ("record", "reason"),
    [({"attempt": 2, "error": "RefusedScreenError: build tutorial"}, "never played"),
     ({"attempt": 1, "frames": 0}, "no frames after play")],
)
def test_a_course_that_never_played_is_labelled_not_played_not_rejected(
    six: list[deliver.Candidate], tmp_path: Path, record: dict[str, object], reason: str,
) -> None:
    """s59-t26: a load that failed is not a seen miss. The verdict stays `no run`, which
    is what the planted-miss grader and `night.grader_alarm` key on."""
    (tmp_path / "before.png").write_bytes(b"")
    got = deliver.judge(six[0], tmp_path, record)
    assert (got["verdict"], got["label"], got["label_reason"], got["delivered"]) == (
        "no run", "not played", reason, False)


def test_a_course_that_loaded_but_never_started_is_not_played_and_not_handed_out(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """s59-t34: the button read active and the stop square showed in no frame. The
    verdict stays `unjudged`, as before; only the label moves off rejected."""
    for name in ("before.png", "after_00.png", "after_01.png", "after_02.png"):
        (tmp_path / name).write_bytes(b"")
    never = FinishReading(FinishStatus.UNJUDGED, 0, 3, "the stop square never showed",
                          started=False)
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: never)
    monkeypatch.setattr(deliver, "read_run", lambda *a: TrailReading(None, "no trail"))
    got = deliver.judge(six[0], tmp_path, {"attempt": 1, "frames": 3, "placement": "active"})
    assert (got["verdict"], got["label"], got["label_reason"], got["delivered"]) == (
        "unjudged", "not played", "play never started: the stop square never showed", False)


REVIEWED = android.DEFAULT_SCREENSHOT_DIR / "deliver" / "20261201-035316"


def test_s55_t37s_empty_boards_stay_rejected_by_their_pale_button() -> None:
    """s59-t34: a reviewer named these four rows as play that never started. Each read
    its play button inactive (s55-t37: the boards loaded empty), so the pale button
    decides, before not played."""
    if not (REVIEWED / "deliver.json").exists():
        pytest.skip("no s55-t37 first run on this machine")
    got = {}
    for row in json.loads((REVIEWED / "deliver.json").read_text())["rows"]:
        data = (REVIEWED / row["file"]).read_bytes()
        cand = deliver.Candidate(row["name"], None, parse_course(data), data)  # type: ignore[arg-type]
        folder = REVIEWED / row["code"]
        v = deliver.judge(cand, folder, json.loads((folder / "frames.json").read_text()))
        got[row["code"]] = (v["verdict"], v["label"], v["label_reason"], v["delivered"])
    assert got == dict.fromkeys(
        ("7PKWT6J77A", "D8V4NGJDVP", "ZZ38DBX7XD", "CC4H4G2QKH"),
        ("unjudged", "rejected", "play button inactive", False))


def test_a_course_whose_goal_is_hidden_is_stored_in_the_goal_hidden_bucket(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Colby's call 3: the mark is stored beside the unverified-valid label, in the row
    and in deliver.json's `goal_hidden` list, so the later verification by rules finds
    the bucket in one step."""
    readings = iter([
        TrailReading(False, "1 of 1 trails end outside a goal"),  # the planted miss
        TrailReading(False, "1 of 1 trails end outside a goal"),  # the planted level miss
        TrailReading(None, "goal (0, 1) is drawn under a level, so the last frame cannot"
                     " tell", goal_hidden=True),
        TrailReading(True, "1 of 1 trails end in a goal"),
    ])
    monkeypatch.setattr(deliver, "read_run", lambda *a: next(readings))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_HIT)
    monkeypatch.setattr(deliver, "check_course", lambda c: VALID)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six[:2])
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2"])
    rc = deliver.main(["--count", "2"], upload=lambda d: next(codes),
                      play_all=_active({}), out_root=tmp_path)
    assert rc == 0
    [run] = list(tmp_path.iterdir())
    manifest = json.loads((run / "deliver.json").read_text())
    assert [(r["label"], r["goal_hidden"]) for r in manifest["rows"]] == [
        ("unverified valid", True), ("verified", False)]
    assert manifest["unverified"] == manifest["goal_hidden"] == ["AAAAAAAAA1"]
    assert manifest["planted_miss"]["goal_hidden"] is False


# The first route in the search's walk at deliver's default depth (3 middle pieces)
# that the checker calls VALID with the *switch, one marble* mark, clear of the toolbar
# and taken by the trail reader (found s59-t13 by walking `route_search._candidates`).
SWITCH_ONE_MARBLE_ROUTE = Route(tiles=(
    (TileKind.STARTER, HexVector(y=-6, x=4), 0),
    (TileKind.CURVE, HexVector(y=-6, x=5), 0),
    (TileKind.SWITCH_LEFT, HexVector(y=-5, x=4), 1),
    (TileKind.THREEWAY, HexVector(y=-5, x=3), 5),
    (TileKind.GOAL_RAIL, HexVector(y=-4, x=2), 5),
))


def test_a_course_the_checker_marks_switch_one_marble_is_stored_in_that_bucket(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Colby's call 8 (s59-t13): the real checker's mark goes into the row, deliver.json's
    `switch_one_marble` list and the printed hand-out, whatever the label. Labels and the
    hand-out rule are unchanged: verified first, then unverified valid."""
    cands = deliver.as_candidates(PRO_VERTICAL_STARTER_SET,
                                  [SWITCH_ONE_MARBLE_ROUTE] * 2 + [six[0].route])
    verdict = check_course(cands[0].course)
    assert verdict.status is TrackStatus.VALID and verdict.switch_one_marble, verdict
    assert not check_course(cands[2].course).switch_one_marble
    readings = iter([
        TrailReading(False, "1 of 1 trails end outside a goal"),  # the planted miss
        TrailReading(False, "1 of 1 trails end outside a goal"),  # the planted level miss
        TrailReading(True, "2 of 2 trails end in a goal"),
        TrailReading(None, "goal (0, 1) is drawn under a level, so the last frame cannot"
                     " tell", goal_hidden=True),
        TrailReading(None, "no trail beside any launch pad"),
    ])
    monkeypatch.setattr(deliver, "read_run", lambda *a: next(readings))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_HIT)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: cands)
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2", "AAAAAAAAA3"])
    rc = deliver.main(["--count", "3"], upload=lambda d: next(codes),
                      play_all=_active({}), out_root=tmp_path)
    assert rc == 0
    [run] = list(tmp_path.iterdir())
    manifest = json.loads((run / "deliver.json").read_text())
    assert [(r["label"], r["goal_hidden"], r["switch_one_marble"])
            for r in manifest["rows"]] == [
        ("verified", False, True), ("unverified valid", True, True),
        ("unverified valid", False, False)]
    assert manifest["delivered"] == ["AAAAAAAAA1", "AAAAAAAAA2", "AAAAAAAAA3"]
    assert manifest["switch_one_marble"] == ["AAAAAAAAA1", "AAAAAAAAA2"]
    assert manifest["goal_hidden"] == ["AAAAAAAAA2"]
    assert capsys.readouterr().out.splitlines() == [
        "AAAAAAAAA1 verified, switch one marble",
        "AAAAAAAAA2 unverified valid, goal hidden, switch one marble",
        "AAAAAAAAA3 unverified valid",
    ]
    rows = night.read_deliver(run, rc).handed_out
    assert [(h["code"], h["goal_hidden"], h["switch_one_marble"]) for h in rows] == [
        ("AAAAAAAAA1", False, True), ("AAAAAAAAA2", True, True), ("AAAAAAAAA3", False, False)]


def test_a_course_the_rules_refuse_is_rejected_when_the_trail_cannot_tell(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: TrailReading(None, "unread"))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_HIT)
    monkeypatch.setattr(deliver, "check_course",
                        lambda c: TrackVerdict(TrackStatus.INVALID, "dead end"))
    codes = iter(["AAAAAAAAA1"])
    rows = deliver.run(six[:1], tmp_path, upload=lambda d: next(codes),
                       play_all=_active({}))
    assert rows[0]["label"] == "rejected" and rows[0]["delivered"] is False
    assert "rules say invalid" in rows[0]["label_reason"]


def test_a_planted_miss_labelled_unverified_valid_delivers_nothing(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The grader holds the planted miss to 'rejected': were the rules ever to pass it
    while its trail is unread, it would be handed out, so the boot is not trusted."""
    trails = iter([TrailReading(None, "against its catching direction"),
                   TrailReading(False, "out")]
                  + [TrailReading(True, "1 of 1 trails end in a goal")] * 2)
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: next(trails))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_MISS)
    monkeypatch.setattr(deliver, "check_course", lambda c: VALID)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six[:2])
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2"])
    rc = deliver.main(["--count", "2"], upload=lambda d: next(codes),
                      play_all=_active({}), out_root=tmp_path)
    assert rc == deliver.EXIT_GRADER_FAILED
    [run] = list(tmp_path.iterdir())
    manifest = json.loads((run / "deliver.json").read_text())
    assert manifest["grader"].startswith("failed: planted miss NEJM79WSO7 labelled unverified")
    assert manifest["delivered"] == []


def test_the_real_planted_miss_is_rejected_by_the_rules() -> None:
    """Its GOAL_RAIL is turned one step (#81): the checker finds no way in, so even an
    unread trail cannot make it unverified valid."""
    verdict = check_course(deliver.planted_miss().course)
    assert verdict.status is TrackStatus.INVALID
    reading = TrailReading(None, "1 of 1 trails reach a goal rail against its catching direction")
    got = trail_mod.label_run(reading, BURST_HIT, placement="active", rules=verdict)
    assert got.label.value == "rejected"


def test_cover_no_longer_asks_the_trail_reader(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    """CATCH r4 (s57-t18): every route holding it hides its goal, so the reader refused
    them all. Its picks are now handed out unverified valid, so the cover pool takes
    what the rules take."""
    def never(_route):
        raise AssertionError("cover must not filter on the trail reader")

    monkeypatch.setattr(deliver, "trail_readable", never)
    plan = deliver.cover_candidates(_small(), 1, 2, root=tmp_path)
    assert plan.candidates


# --- the planted level miss, 9SJW2ZA42P (s58-t20) --------------------------------------

REAL_LEVEL_MISS_FRAMES = Path("/Users/colbykauk/Claude/Projects/traxgen/screenshots"
                              "/finish_frames/9SJW2ZA42P")


def test_the_planted_level_miss_is_the_course_uploaded_as_9sjw2za42p() -> None:
    """Its sha256 is the manifest's for `drop_catch_turned`; the rebuild refuses other bytes."""
    miss = deliver.planted_level_miss()
    assert miss.sha256 == deliver.PLANTED_LEVEL_MISS_SHA256
    assert check_course(miss.course).status is TrackStatus.INVALID


def test_a_level_miss_read_finished_delivers_nothing(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    rc, out, manifest = _deliver(six, tmp_path, monkeypatch,
                                 miss_trail=TrailReading(False, "out"),
                                 level_miss_trail=TrailReading(True, "1 of 1 trails end in a goal"))
    assert rc == deliver.EXIT_GRADER_FAILED
    assert out == ""
    assert manifest["delivered"] == []
    assert manifest["grader"].startswith("failed: planted miss 9SJW2ZA42P read finished")
    assert manifest["planted_level_miss"]["problems"]
    assert manifest["planted_miss"]["problems"] == []
    # The night runner reads this deliver.json as a grader alarm (s59-t1, call 2).
    [run] = list(tmp_path.iterdir())
    assert night.read_deliver(run, rc).outcome is night.Outcome.GRADER_ALARM


def test_a_level_miss_that_never_played_delivers_nothing(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No run is no check: the level miss unplayed must not pass as a miss."""
    real = _fake_play({})

    def level_miss_fails(plan):
        records = real(plan)
        records[deliver.PLANTED_LEVEL_MISS_CODE] = {"attempt": 2, "error": "RefusedScreenError"}
        return records

    trails = iter([TrailReading(False, "out")] + [TrailReading(True, "ok")] * 2)
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: next(trails))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_MISS)
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six[:2])
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2"])
    rc = deliver.main(["--count", "1"], upload=lambda d: next(codes),
                      play_all=level_miss_fails, out_root=tmp_path)
    assert rc == deliver.EXIT_GRADER_FAILED
    [run] = list(tmp_path.iterdir())
    grader = json.loads((run / "deliver.json").read_text())["grader"]
    assert grader.startswith("failed: planted miss 9SJW2ZA42P not judged")
    # The check could not run: the night runner reads a dead boot, not an alarm (s58-t59).
    assert night.read_deliver(run, rc).outcome is night.Outcome.DEAD_BOOT


NEVER_STARTED = FinishReading(FinishStatus.UNJUDGED, 0, 1, "the stop square never showed",
                              started=False)
NOT_ENDED = FinishReading(FinishStatus.UNJUDGED, 0, 1, "the stop square shows on the last frame")


@pytest.mark.parametrize("burst", [NEVER_STARTED, NOT_ENDED], ids=["never-started", "not-ended"])
def test_a_planted_miss_whose_run_was_not_judged_never_passes(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    burst: FinishReading,
) -> None:
    """s59-t37, the hole s59-t34 named: the planted miss must have played, yet a run that
    never started, or had not ended, passed the grader. It is not judged now, as a miss
    that never loaded is; and the night reads no grader alarm, since it did not run
    wrong, it did not run. The control and the candidates played: a check not loaded."""
    real = _fake_play({})

    def play_all(plan):
        records = real(plan)
        for code, folder in plan:  # as the real player leaves a record beside each play
            (folder / "frames.json").write_text(json.dumps(records[code]))
        return records

    bursts = iter([burst] + [BURST_MISS] * 3)
    trails = iter([TRAIL_OUT, TRAIL_OUT] + [TrailReading(True, "1 of 1 trails end in a goal")] * 2)
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: next(trails))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: next(bursts))
    monkeypatch.setattr(deliver, "candidates", lambda inv, n, m, u, **kw: six[:2])
    codes = iter(["AAAAAAAAA1", "AAAAAAAAA2"])
    rc = deliver.main(["--count", "2"], upload=lambda d: next(codes), play_all=play_all,
                      out_root=tmp_path)
    [run] = list(tmp_path.iterdir())
    manifest = json.loads((run / "deliver.json").read_text())
    assert rc == deliver.EXIT_GRADER_FAILED
    assert manifest["delivered"] == []
    assert manifest["planted_miss"]["verdict"] == "unjudged"
    assert manifest["grader"] == (
        f"failed: planted miss NEJM79WSO7 not judged: run not judged: {burst.reason}")
    assert not night.grader_alarm(manifest)
    reading = night.read_deliver(run, rc)
    assert (reading.outcome, reading.cause) == (night.Outcome.CHECK_NOT_LOADED,
                                                night.Cause.UNKNOWN)


BURST_OVER_TWO = "no verdict: the trail is unread (x) and a burst over 2 trails cannot say"


@pytest.mark.parametrize(("judged", "problem"), [
    ({"label": "unverified valid", "label_reason": "cannot tell", "delivered": True},
     "planted miss 9SJW2ZA42P labelled unverified valid (cannot tell)"),
    ({"label": "verified", "label_reason": "x", "delivered": True},
     f"planted miss 9SJW2ZA42P read finished ({BURST_OVER_TWO})"),
], ids=["unverified-valid", "handed-out"])
def test_a_planted_check_not_judged_that_would_be_handed_out_is_a_grader_alarm(
    monkeypatch: pytest.MonkeyPatch, judged: dict[str, object], problem: str,
) -> None:
    """s59-t40, the second reviewer's second finding: s59-t37 returned "not judged" for
    an unjudged verdict before it looked at the label, so a planted miss the judge would
    hand out raised no alarm, and the night read its round as a check not loaded. Both
    planted courses fail the track checker today, so the judge cannot hand either out;
    if it ever does, the grader is broken, and that is an alarm."""
    verdict = {"verdict": "unjudged", "source": BURST_OVER_TWO, **judged}
    monkeypatch.setattr(deliver, "judge", lambda c, f, r: dict(verdict))
    problems, graded = deliver.grade_planted_miss(
        deliver.planted_level_miss(), Path("."), {}, deliver.PLANTED_LEVEL_MISS_CODE)
    assert problems == [problem]
    manifest = {"grader": f"failed: {problem}", "control": {"error": None, "problems": []},
                "planted_miss": {"verdict": "not_finished", "problems": []},
                "planted_level_miss": {**graded, "problems": problems}}
    assert night.grader_alarm(manifest)


def test_a_rejected_level_miss_passes_and_both_misses_are_recorded(
    six: list[deliver.Candidate], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    rc, out, manifest = _deliver(six, tmp_path, monkeypatch,
                                 miss_trail=TrailReading(False, "out"))
    assert rc == 0
    assert out.split() == ["AAAAAAAAA1", "AAAAAAAAA2"]
    assert manifest["grader"] == "ok"
    level = manifest["planted_level_miss"]
    assert level["code"] == "9SJW2ZA42P"
    assert level["sha256"] == deliver.PLANTED_LEVEL_MISS_SHA256
    assert level["problems"] == [] and level["verdict"] == "not_finished"
    assert manifest["planted_miss"]["problems"] == []


@pytest.mark.skipif(not REAL_LEVEL_MISS_FRAMES.exists(), reason="s58-t15's frames not on disk")
def test_the_real_frames_of_the_level_miss_grade_as_a_pass() -> None:
    record = json.loads((REAL_LEVEL_MISS_FRAMES / "frames.json").read_text())
    problems, verdict = deliver.grade_planted_miss(
        deliver.planted_level_miss(), REAL_LEVEL_MISS_FRAMES, record,
        deliver.PLANTED_LEVEL_MISS_CODE)
    assert problems == []
    assert verdict["delivered"] is False and verdict["label"] == "rejected"


@pytest.mark.parametrize("flag", ["--no-c", "--dry", "--no-controls=1"])
def test_an_abbreviated_or_malformed_runner_flag_is_refused(flag: str) -> None:
    """s59-t23: argparse accepted `--no-c` as `--no-controls`, so a night plan could
    skip all three grader checks past `night.RUNNER_FLAGS`'s exact-string guard."""
    with pytest.raises(SystemExit):
        deliver.build_parser().parse_args([flag])


def test_every_full_flag_a_plan_uses_still_parses() -> None:
    args = deliver.build_parser().parse_args(
        ["--cover", "--count", "4", "--candidates", "8", "--rails", "--max-rails", "2",
         "--levels", "--with-climb", "--seed", "1", "--no-controls", "--dry-run"])
    assert args.no_controls and args.dry_run and args.seed == 1


def test_play_records_come_in_the_order_the_boot_played_them(tmp_path: Path) -> None:
    """s59-t33: the night reads a dead boot's first failure from these."""
    def frames(folder: Path, record: dict) -> None:
        folder.mkdir(parents=True)
        (folder / "frames.json").write_text(json.dumps(record))

    (tmp_path / "uploads.json").write_text(json.dumps({"candidates": 3, "uploaded": [
        {"name": "c1", "code": "BBBBBBBBB1"}, {"name": "c2", "code": "AAAAAAAAA2"},
        {"name": "c3", "code": "CCCCCCCCC3"}]}))
    frames(tmp_path / "AAAAAAAAA2", {"n": 5})
    frames(tmp_path / "BBBBBBBBB1", {"n": 4})
    frames(tmp_path / "grader" / deliver.PLANTED_LEVEL_MISS_CODE, {"n": 3})
    frames(tmp_path / "grader" / deliver.CONTROL_CODE, {"n": 1})
    frames(tmp_path / "grader" / deliver.PLANTED_MISS_CODE, {"n": 2})
    # c3 was never reached: no frames.json, so no record.
    assert [r["n"] for r in deliver.play_records(tmp_path)] == [1, 2, 3, 4, 5]


def test_play_records_of_a_folder_with_nothing_played_are_empty(tmp_path: Path) -> None:
    assert deliver.play_records(tmp_path) == []


@pytest.mark.parametrize("text", ['{"attempt": 1, "err', '["not", "a", "record"]'])
def test_an_unreadable_play_record_keeps_its_place_as_a_failure_of_unknown_cause(
    tmp_path: Path, text: str,
) -> None:
    """s59-t37: it was dropped as if never played, so a later code's failure became the
    boot's first. It is the boot's first failure, and no record says why."""
    control = tmp_path / "grader" / deliver.CONTROL_CODE
    control.mkdir(parents=True)
    (control / "frames.json").write_text(text)
    (tmp_path / "uploads.json").write_text(json.dumps(
        {"candidates": 1, "uploaded": [{"name": "c1", "code": "AAAAAAAAA1"}]}))
    (tmp_path / "AAAAAAAAA1").mkdir()
    (tmp_path / "AAAAAAAAA1" / "frames.json").write_text(json.dumps(
        {"attempt": 2, "error": "RefusedScreenError: rendered.png matches the refused "
                                "screen 'build_tutorial' (distance 1.9 <= 10.0)"}))
    records = deliver.play_records(tmp_path)
    assert len(records) == 2
    assert night.first_failure_cause(records) == (night.Cause.UNKNOWN, None)


# --- a build an earlier run handed out is not picked again (s59-t81) --------------------
# One build went out under two codes, OA59BR6E6Y and 3EFPHV79PV. deliver titles a course by
# its place in the run, so the same route at another place is new bytes and a new code.

TRAIL_IN = TrailReading(True, "1 of 1 trails end in a goal")
SMALL = ["--pieces", COVER_PIECES, "--max-pieces", "2"]


def _as_printed(row: dict) -> str:
    """A deliver.json row's tiles and rails, as a dry run prints a pick's."""
    tiles = " ".join(f"{k}@({y},{x})r{r}" for k, (y, x), r in row["tiles"])
    rails = [(r["from"], r["direction"], r["drop"]) for r in row.get("rails", [])]
    return tiles + (f" rails={rails}" if rails else "")


def _dry_run(root: Path, capsys: pytest.CaptureFixture[str], *flags: str) -> tuple[list[str], str]:
    """A dry run under `root`: each pick's tiles and rails, and what stderr said. A pick's
    name and hash are left off, since both change with its place in the run."""
    capsys.readouterr()
    rc = deliver.main(["--dry-run", *flags], upload=_no_device, play_all=_no_device,
                      out_root=root)
    assert rc == 0
    said = capsys.readouterr()
    picks = [line.split(" ", 2)[2].split(" covers: ")[0]
             for line in said.out.splitlines() if re.match(r"c\d+ ", line)]
    return picks, said.err


def _whole_run(
    root: Path, name: str, monkeypatch: pytest.MonkeyPatch, flags: Sequence[str],
    trails: Sequence[TrailReading | None], *, control_png: bytes = CONTROL_PNG,
    play: Callable | None = None,
) -> dict:
    """One whole run into `root/name` on a fake boot. `trails[i]` is how candidate i's
    trail reads, None for a candidate that never loads; both planted misses are seen to
    miss. Returns its deliver.json."""
    readings = iter([TRAIL_OUT, TRAIL_OUT, *(t for t in trails if t is not None)])
    monkeypatch.setattr(trail_mod, "judge_trail", lambda *a: next(readings))
    monkeypatch.setattr(deliver, "judge_finish", lambda *a: BURST_MISS)
    codes = (f"{name.upper()[:4]:X<4}{i:06d}" for i in itertools.count())
    never_loads = {i: "error" for i, t in enumerate(trails) if t is None}
    deliver.main([*flags, "--out", str(root / name)], upload=lambda data: next(codes),
                 play_all=play or _fake_play(never_loads, control_png), out_root=root)
    return json.loads((root / name / "deliver.json").read_text())


def _earlier_run(root: Path, name: str, routes: Sequence[Route], *, first: int = 1) -> None:
    """A made-up earlier run `root/name` that handed out every one of `routes`: each
    course file titled by its place as deliver titles it, counted from `first`, and a
    deliver.json whose top-level list holds every code."""
    run = root / name
    run.mkdir(parents=True)
    rows = []
    for i, route in enumerate(routes, first):
        course = course_of(route, plate_offsets=deliver.STANDARD_SQUARE,
                           title=f"traxgen-deliver-{i}")
        (run / f"c{i}.course").write_bytes(serialize_course(course))
        rows.append({"name": f"c{i}", "code": f"{name.upper()[:4]:X<4}{i:06d}",
                     "file": f"c{i}.course", "label": "verified", "delivered": True,
                     "tiles": [[k.name, [p.y, p.x], r] for k, p, r in route.tiles]})
    (run / "deliver.json").write_text(json.dumps(
        {"grader": "ok", "rows": rows, "delivered": [r["code"] for r in rows]}))


def test_a_build_an_earlier_run_handed_out_is_not_picked_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    four = [*SMALL, "--count", "2"]
    before, _ = _dry_run(tmp_path, capsys, *four)
    earlier = _whole_run(tmp_path, "earlier", monkeypatch, [*four, "--candidates", "2"],
                         [TRAIL_IN, TRAIL_IN])
    assert len(earlier["delivered"]) == 2
    handed_out = [_as_printed(r) for r in earlier["rows"]]
    # The later run would pick both again, the second at another place in the run: under
    # another title, so as other bytes. Neither the code nor the hash could show a repeat.
    assert set(handed_out) <= set(before)
    assert before.index(handed_out[1]) != 1
    after, said = _dry_run(tmp_path, capsys, *four)
    assert not set(after) & set(handed_out)
    assert len(after) == len(before) == 4, "the search has more to give, so another is picked"
    assert "left out 2 pick(s)" in said


def test_a_build_an_earlier_run_played_and_did_not_hand_out_is_still_picked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    """Only the top-level `delivered` list is a hand-out. A row's own flag says its label
    may be handed out: here `--count 1` cut the second row, whose flag is true."""
    flags = [*SMALL, "--count", "1", "--candidates", "4"]
    before, _ = _dry_run(tmp_path, capsys, *flags)
    earlier = _whole_run(tmp_path, "earlier", monkeypatch, flags,
                         [TRAIL_IN, TRAIL_IN, TRAIL_OUT, None])
    rows = earlier["rows"]
    assert [_as_printed(r) for r in rows] == before
    assert [(r["label"], r["delivered"]) for r in rows] == [
        ("verified", True), ("verified", True), ("rejected", False), ("not played", False)]
    assert earlier["delivered"] == [rows[0]["code"]]
    after, said = _dry_run(tmp_path, capsys, *flags)
    assert before[0] not in after
    assert set(before[1:]) <= set(after)
    assert "left out 1 pick(s)" in said


@pytest.mark.parametrize(
    ("trails", "control_png"),
    [([TRAIL_OUT] * 4, CONTROL_PNG), ([TRAIL_IN] * 4, b"the control drawn wrong")],
    ids=["every-course-missed", "the-grader-failed"],
)
def test_a_root_whose_runs_handed_out_nothing_picks_what_an_empty_root_picks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    trails: list[TrailReading], control_png: bytes,
) -> None:
    flags = [*SMALL, "--count", "2"]
    before, _ = _dry_run(tmp_path, capsys, *flags)
    earlier = _whole_run(tmp_path, "earlier", monkeypatch, flags, trails,
                         control_png=control_png)
    assert earlier["delivered"] == [] and len(earlier["rows"]) == 4
    after, said = _dry_run(tmp_path, capsys, *flags)
    assert after == before
    assert "left out" not in said


# OA59BR6E6Y's and 3EFPHV79PV's build, and BF7CZMNM3W's, which holds a rail.
THREE_CURVES = Route(tiles=(
    (TileKind.STARTER, HexVector(y=-6, x=4), 0),
    (TileKind.CURVE, HexVector(y=-6, x=5), 0),
    (TileKind.CURVE, HexVector(y=-5, x=4), 1),
    (TileKind.CURVE, HexVector(y=-5, x=3), 2),
    (TileKind.GOAL_RAIL, HexVector(y=-4, x=3), 0),
))
ONE_RAIL = Route(
    tiles=(
        (TileKind.STARTER, HexVector(y=-6, x=4), 0),
        (TileKind.CROSS, HexVector(y=-5, x=3), 0),
        (TileKind.CURVE, HexVector(y=-4, x=2), 1),
        (TileKind.GOAL_BASIN, HexVector(y=-4, x=0), 0),
    ),
    rails=((2, 3, 2),),
)
# Two routes the search walks that hold the same tiles and rail, on levels one cell apart.
LEVEL_A = Route(
    tiles=(
        (TileKind.STARTER, HexVector(y=0, x=3), 0),
        (TileKind.DROP, HexVector(y=-2, x=3), 3),
        (TileKind.CATCH, HexVector(y=-2, x=3), 4),
        (TileKind.GOAL_RAIL, HexVector(y=-2, x=4), 1),
    ),
    rails=((0, 2, 0),),
    level=HexVector(y=-3, x=2),
    level_tiles=(1,),
)
LEVEL_B = dataclasses.replace(LEVEL_A, level=HexVector(y=-2, x=1))


def _goal(route: Route, *, cell: HexVector | None = None, turns: int = 0) -> Route:
    """`route` with its goal moved to `cell`, or turned `turns` steps."""
    kind, at, rotation = route.tiles[-1]
    goal = (kind, cell or at, (rotation + turns) % 6)
    return dataclasses.replace(route, tiles=(*route.tiles[:-1], goal))


def test_a_row_cannot_tell_where_a_level_stands() -> None:
    """Why a build is read from its course file: the two level routes are both VALID and
    hold the same tiles, rail and heights, which is all a row records of a route."""
    for held in ("tiles", "rails", "heights"):
        assert getattr(LEVEL_A, held) == getattr(LEVEL_B, held)
    assert LEVEL_A.level != LEVEL_B.level
    for route in (LEVEL_A, LEVEL_B):
        assert _is_valid(route, PRO_VERTICAL_STARTER_SET, deliver.STANDARD_SQUARE)


@pytest.mark.parametrize(
    ("handed_out", "other"),
    [
        (THREE_CURVES, _goal(THREE_CURVES, turns=1)),
        (THREE_CURVES, _goal(THREE_CURVES, cell=HexVector(y=-4, x=2))),
        (ONE_RAIL, dataclasses.replace(ONE_RAIL, rails=((2, 3, 5),))),
        (LEVEL_A, LEVEL_B),
    ],
    ids=["a-turn", "a-cell", "a-rail-drop", "where-the-level-stands"],
)
def test_a_course_that_differs_in_one_thing_is_another_build(
    tmp_path: Path, handed_out: Route, other: Route,
) -> None:
    """The earlier file's title (its place was 7) is not the one a later run would give
    the same route, and the build is still known; a course that differs is not left out."""
    _earlier_run(tmp_path, "earlier", [handed_out], first=7)
    earlier = deliver.EarlierHandOuts(deliver.handed_out_builds(tmp_path))
    assert earlier.new_build(other)
    assert not earlier.new_build(handed_out)
    assert earlier.left_out == 1


def test_the_grader_plays_in_every_boot_whatever_earlier_runs_handed_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The control and the planted misses are not picks. An earlier hand-out list that
    held the planted misses' very builds does not keep them out of a boot."""
    _earlier_run(tmp_path, "earlier", [Route(tiles=deliver.PLANTED_MISS_TILES),
                                       deliver.PLANTED_LEVEL_MISS_ROUTE])
    plans = []

    def recording(plan: list[tuple[str, Path]]) -> dict[str, dict[str, object]]:
        plans.append([code for code, _ in plan])
        return _fake_play({})(plan)

    later = _whole_run(tmp_path, "later", monkeypatch,
                       [*SMALL, "--count", "1", "--candidates", "1"], [TRAIL_IN],
                       play=recording)
    assert plans == [[*GRADER_CODES, later["rows"][0]["code"]]]
    assert later["grader"] == "ok"
    assert later["delivered"] == [later["rows"][0]["code"]]


BARE = "STARTER=1,GOAL_RAIL=1"
BARE_FLAGS = ["--pieces", BARE, "--max-pieces", "0", "--count", "2", "--candidates", "4"]


@pytest.fixture(scope="module")
def every_bare_pick() -> list[Route]:
    """Every route deliver could pick from a launch pad and a goal rail alone."""
    inventory = palette(PRO_VERTICAL_STARTER_SET, parse_pieces(BARE))
    accept = deliver.route_filter()
    return [r for r in search(inventory, plate_offsets=deliver.STANDARD_SQUARE, max_middle=0)
            if accept(r) and deliver.trail_readable(r)]


def test_when_the_search_has_less_to_give_the_run_plays_fewer_and_says_so(
    every_bare_pick: list[Route], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    first = every_bare_pick[0]
    # On two launch pads: a pick comes one to a pad.
    left = [first, next(r for r in every_bare_pick if r.tiles[0][1] != first.tiles[0][1])]
    _earlier_run(tmp_path, "earlier", [r for r in every_bare_pick if r not in left])
    later = _whole_run(tmp_path, "later", monkeypatch, BARE_FLAGS, [TRAIL_IN, TRAIL_IN])
    played = sorted(r["tiles"] for r in later["rows"])
    assert played == sorted([[k.name, [p.y, p.x], r] for k, p, r in route.tiles]
                            for route in left)
    assert len(later["delivered"]) == 2
    said = capsys.readouterr().err
    assert re.search(rf"left out {len(every_bare_pick) - 2} pick\(s\).* 2 of 4 candidates", said)


def test_when_every_route_was_handed_out_the_run_plays_nothing_and_says_so(
    every_bare_pick: list[Route], tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    _earlier_run(tmp_path, "earlier", every_bare_pick)
    rc = deliver.main(BARE_FLAGS, upload=_no_device, play_all=_no_device, out_root=tmp_path)
    assert rc == deliver.EXIT_SHORT
    said = capsys.readouterr().err
    assert f"left out {len(every_bare_pick)} pick(s)" in said
    assert "no VALID route" not in said, "VALID routes exist: every one was handed out"
    assert [p.name for p in tmp_path.iterdir()] == ["earlier"]


def test_a_cover_run_does_not_fill_with_a_build_an_earlier_run_handed_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    """How 3EFPHV79PV went out: a `--cover` run with slots left over filled them from
    the spread sampling, which picked a build an earlier run had handed out."""
    twelve = ["--pieces", COVER_PIECES, "--max-pieces", "1", "--count", "12",
              "--candidates", "12"]
    earlier = _whole_run(tmp_path, "earlier", monkeypatch, twelve, [TRAIL_IN] * 12)
    assert len(earlier["delivered"]) == 12
    handed_out = {_as_printed(r) for r in earlier["rows"]}
    picks, said = _dry_run(tmp_path, capsys, "--cover", *twelve)
    assert len(picks) == 12
    assert not set(picks) & handed_out
    assert "left out" in said


# --- README.md names the labels the reader gives (s59-t75) ------------------------------
# The README said "three labels" from s59-t26, when `not played` made four, to s59-t75.

README = Path(__file__).resolve().parents[1] / "README.md"
DELIVER_HEADING = "### `deliver` hands out labelled share codes"


def readme_labels() -> list[str]:
    """The labels README.md's deliver section lists: its bold bullets (`- **Name.**`),
    lower case, in the order written. The section ends at the next heading."""
    section = README.read_text().split(DELIVER_HEADING, 1)[1].split("\n#", 1)[0]
    return [name.lower() for name in re.findall(r"^- \*\*(.+?)\.\*\*", section, re.MULTILINE)]


def test_the_readme_lists_every_label_the_reader_gives_and_no_other() -> None:
    assert readme_labels() == [label.value for label in trail_mod.FinishLabel]
