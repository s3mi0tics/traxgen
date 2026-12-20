"""The second-marble probe: its shapes, its boards, its pinned predictions and its judge (s59-t59).

Path: traxgen/tests/test_probe_second_marble.py

The judge is tested on drawn frames: a plain grey screen, and on it each marble's trail in
its colour along the board's own pieces. Three tests read runs the app played (`OGIVHBFRK7`,
`8WL7RXS9H4`, `ZJR47DUFFX`) and skip where those frames are not on disk.
"""

from __future__ import annotations

import json
import math
import random
import subprocess
import sys
import tarfile
from collections.abc import Sequence
from itertools import pairwise
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import scripts.probe_second_marble as sm
from scripts.night import ProbeRound, load_plan
from traxgen.hex import HexVector
from traxgen.route_search import Route
from traxgen.trail import STRETCH_PX, piece_point, screen_point
from traxgen.types import TileKind

PLAN = Path(sm.__file__).resolve().parent / "night_plans" / "s59-second-marble.json"
GREY = (120, 130, 140)
PAINT = {"red": (200, 60, 60), "green": (20, 140, 20), "blue": (70, 80, 190)}
HELD = sm.round_probes(sm.HELD)[0]
BACKWARD = sm.round_probes(sm.BACKWARD)[0]
Stroke = tuple[Sequence[int], Sequence[str]]  # tile indices to pass, and the colours on it


def at(p: sm.Probe, index: int) -> tuple[float, float]:
    kind, y, x, _ = p.tiles[index]
    return piece_point(TileKind[kind], (y, x))


def drawn(p: sm.Probe, strokes: Sequence[Stroke]) -> tuple[Image.Image, Image.Image]:
    """The frame before play and the last frame: each stroke a trail through the board's
    tiles in walk order (0 the pad, 1 and 2 the CURVEs, 3 the switch, 4 the goal). With two
    colours the stroke is two marbles on one track, drawn in turn every 10 px."""
    before = Image.new("RGB", (2400, 1080), GREY)
    last = before.copy()
    draw = ImageDraw.Draw(last)
    for tiles, colours in strokes:
        n = 0
        for a, b in pairwise([at(p, i) for i in tiles]):
            length = math.dist(a, b)
            for k in range(math.ceil(length / 10)):
                t0, t1 = k * 10 / length, min(1.0, (k + 1) * 10 / length)
                ends = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (t0, t1)]
                draw.line(ends, fill=PAINT[colours[n % len(colours)]], width=8)
                n += 1
    return before, last


FAR_HOME: Stroke = ((1, 2, 3, 4), ("blue",))
FAR_TO_SWITCH: Stroke = ((1, 2, 3), ("blue",))
BOTH_HOME: Stroke = ((3, 4), ("blue", "red"))


def reading(p: sm.Probe, strokes: Sequence[Stroke]) -> tuple[dict[str, str], str, list[str]]:
    """What the judge reads: the near and far marble's ends, its word, and the orders it fits."""
    seen = sm.read_run(p, *drawn(p, strokes))
    who = dict(zip(p.ports, ("near", "far"), strict=True))
    return ({who[port]: end for port, end in seen.ends.items()}, seen.reads,
            [who[o.first] for o in seen.orders])


# ---------------------------------------------------------------- the boards


@pytest.mark.parametrize("p", sm.PROBES, ids=[p.name for p in sm.PROBES])
def test_each_board_is_pinned_uploaded_and_ready(p: sm.Probe) -> None:
    assert sm.problems(p) == []
    assert p.code is not None


def test_the_boards_are_one_per_shape_six_in_each_half_with_codes_of_their_own() -> None:
    assert len({p.name for p in sm.PROBES}) == len(sm.PROBES) == 12
    assert len({p.code for p in sm.PROBES}) == 12
    assert [len(sm.round_probes(name)) for name in (sm.HELD, sm.BACKWARD)] == [6, 6]
    for half in (sm.HELD, sm.BACKWARD):
        covered = {(t[3][0], t[4][0]) for t in (p.tiles for p in sm.round_probes(half))}
        assert covered == {(switch, goal) for switch in ("SWITCH_LEFT", "SWITCH_RIGHT")
                           for goal in ("GOAL_RAIL", "GOAL_BASIN")}


def test_each_half_pins_the_state_searchs_two_orders() -> None:
    """Held: the orders disagree. Backward: every order loses a marble."""
    for p in sm.PROBES:
        near, far = p.ports
        ends = {o.first: {e.port: e.where for e in o.ends} for o in p.predicted.orders}
        if p.round == sm.HELD:
            assert p.predicted.verdict == "UNMEASURED"
            assert ends == {near: {near: sm.HOLD, far: sm.UNKNOWN},
                            far: {near: sm.GOAL, far: sm.GOAL}}
        else:
            assert p.predicted.verdict == "INVALID"
            assert ends == {near: {near: sm.LOST, far: sm.LOST},
                            far: {near: sm.HOLD, far: sm.GOAL}}


@pytest.mark.integration
def test_the_pinned_predictions_are_what_the_archived_state_search_says(tmp_path: Path) -> None:
    """Run from the tag's own package in a process of its own; main's is not touched."""
    repo = Path(sm.__file__).resolve().parents[1]
    packed = tmp_path / "tag.tar"
    done = subprocess.run(
        ["git", "-C", str(repo), "archive", "--format=tar", f"--output={packed}", sm.ARCHIVE,
         "traxgen"], capture_output=True, check=False,
    )
    if done.returncode:
        pytest.skip(f"no {sm.ARCHIVE} in this clone")
    with tarfile.open(packed) as tar:
        tar.extractall(tmp_path / "tag", filter="data")
    rows = [{"tiles": p.tiles, "rails": p.rails} for p in sm.PROBES]
    assert sm.state_search(rows, tmp_path / "tag") == [p.predicted for p in sm.PROBES]
    assert "traxgen.switch_state" not in sys.modules


def test_an_outcomes_first_marble_is_the_one_that_met_the_lever_as_built() -> None:
    switch, built = [-5, 3], {(-5, 3): "SWITCH_RIGHT"}
    home = {"status": "VALID", "reason": "", "cell": [-5, 2]}
    both = [{"port": 0, "passes": [[switch, "SWITCH_RIGHT", 3]], "end": home},
            {"port": 4, "passes": [[switch, "SWITCH_LEFT", 3]], "end": home}]
    assert sm._order(both, built) == sm.Order(
        0, (sm.End(0, sm.GOAL, (-5, 2)), sm.End(4, sm.GOAL, (-5, 2))))
    held = [{"port": 0, "passes": [],
             "end": {"status": "UNMEASURED", "reason": "", "cell": switch}},
            {"port": 4, "passes": [[switch, "SWITCH_RIGHT", None]],
             "end": {"status": "INVALID", "reason": "", "cell": switch}}]
    assert sm._order(held, built) == sm.Order(
        4, (sm.End(0, sm.UNKNOWN, (-5, 3)), sm.End(4, sm.HOLD, (-5, 3))))
    lost = [{"port": 0, "passes": [[switch, "SWITCH_RIGHT", 3]],
             "end": {"status": "INVALID", "reason": "", "cell": [-6, 4]}}]
    assert sm._order(lost, built).ends == (sm.End(0, sm.LOST, (-6, 4)),)


# ---------------------------------------------------------------- the shapes


def test_a_boards_shape_is_its_two_marbles_ways_to_the_switch() -> None:
    for p, sides in ((HELD, (sm.CLOSED, sm.OPEN)), (BACKWARD, (sm.OPEN, sm.STEM))):
        shape = sm.shape_of(p.route, sm.build(p.route))
        assert shape is not None
        assert (shape.near, shape.far) == sides
        assert (shape.cells, shape.far_via) == ((1, 4), ("CURVE", "rail 2", "CURVE"))
        assert (shape.half, shape.name, shape.ports) == (p.round, p.name, p.ports)


def test_a_route_that_is_not_flat_reads_as_no_shape_rather_than_a_guess() -> None:
    (index, direction, _drop), = HELD.route.rails
    raised = Route(HELD.route.tiles, ((index, direction, 2),))
    assert sm.shape_of(raised, sm.build(raised)) is None


def test_select_takes_each_shapes_first_course_whatever_order_they_come_in() -> None:
    shapes = [sm.shape_of(p.route, sm.build(p.route)) for p in sm.PROBES[:4]]
    candidates = [(ordinal, shape) for i, shape in enumerate(shapes) if shape is not None
                  for ordinal in (900 - i, 40 + i, 500 + i)]
    want = sorted((40 + i, shape) for i, shape in enumerate(shapes) if shape is not None)
    picked = sm.select(candidates)
    assert sorted(picked) == want and [s for _, s in picked] == sorted(s for _, s in want)
    for seed in range(5):
        random.Random(seed).shuffle(candidates)
        assert sm.select(candidates) == picked


def test_census_counts_the_refused_courses_by_shape_and_names_what_it_could_not_read() -> None:
    rows = [sm.route_row(i, p.route, f"{sm.SECOND_MARBLE} the switch") for i, p in
            enumerate(sm.PROBES)]
    (index, direction, _drop), = HELD.route.rails
    raised = Route(HELD.route.tiles, ((index, direction, 2),))
    rows.append(sm.route_row(99, raised, f"{sm.SECOND_MARBLE} the switch"))
    rows.append(sm.route_row(100, HELD.route, "a rail into a CANNON"))
    lines = sm.census({"total": 14, "status": {"UNMEASURED": 14}, "unmeasured": rows})
    assert ("of the courses holding a switch, 14 UNMEASURED, 13 of them for a second marble at "
            "a switch; 12 read as two marbles at one switch, in 12 shapes; 1 NOT READ by this "
            "script's walk") in lines
    assert lines[lines.index("by half:") + 1:][:2] == ["     6  backward", "     6  held"]
    assert "    12  (1, 4)" in lines


# ---------------------------------------------------------------- the judge, on drawn frames


def test_held_board_with_only_the_far_marble_home_agrees_with_the_near_marble_first() -> None:
    assert reading(HELD, [FAR_HOME]) == (
        {"near": sm.OUTSIDE, "far": sm.INSIDE}, sm.AGREE, ["near"])


def test_held_board_with_both_marbles_home_agrees_with_the_far_marble_first() -> None:
    """Two marbles on one track: the near one's colour shows only between the far one's."""
    assert reading(HELD, [FAR_TO_SWITCH, BOTH_HOME]) == (
        {"near": sm.INSIDE, "far": sm.INSIDE}, sm.AGREE, ["far"])


def test_held_board_with_the_far_marble_stopped_at_the_switch_is_the_near_first_order() -> None:
    """The search calls the far marble's end unmeasured there, so any end of it fits."""
    assert reading(HELD, [FAR_TO_SWITCH]) == (
        {"near": sm.OUTSIDE, "far": sm.OUTSIDE}, sm.AGREE, ["near"])


def test_held_board_with_only_the_near_marble_home_disagrees_with_every_order() -> None:
    assert reading(HELD, [((1, 2), ("blue",)), ((3, 4), ("red",))]) == (
        {"near": sm.INSIDE, "far": sm.OUTSIDE}, sm.DISAGREE, [])


def test_backward_board_with_both_marbles_home_disagrees_with_the_searchs_invalid() -> None:
    assert reading(BACKWARD, [FAR_TO_SWITCH, BOTH_HOME]) == (
        {"near": sm.INSIDE, "far": sm.INSIDE}, sm.DISAGREE, [])


def test_backward_board_reads_each_order_the_search_gives() -> None:
    assert reading(BACKWARD, [FAR_HOME]) == (
        {"near": sm.OUTSIDE, "far": sm.INSIDE}, sm.AGREE, ["far"])
    met_on_the_rail = [((3, 2, 1), ("red", "blue"))]
    assert reading(BACKWARD, met_on_the_rail) == (
        {"near": sm.OUTSIDE, "far": sm.OUTSIDE}, sm.AGREE, ["near"])


def test_a_marble_resting_in_the_goal_is_not_taken_to_start_at_the_piece_beside_it() -> None:
    """The goal stands beside the switch, the near marble's first piece. A marble at rest on
    the goal's near side is within a trail start's reach of the switch; that end is where the
    trail stops, so the marble is still the far one, and the near one drew nothing."""
    before, last = drawn(HELD, [FAR_TO_SWITCH])
    switch, goal = at(HELD, 3), at(HELD, 4)
    part = 40 / math.dist(switch, goal)
    rest = (switch[0] + (goal[0] - switch[0]) * part, switch[1] + (goal[1] - switch[1]) * part)
    assert math.dist(rest, switch) < sm.START_PX and math.dist(rest, goal) < sm.IN_GOAL_PX - 8
    ImageDraw.Draw(last).line([switch, rest], fill=PAINT["blue"], width=8)
    near, far = HELD.ports
    assert sm.read_run(HELD, before, last).ends == {near: sm.OUTSIDE, far: sm.INSIDE}


def test_a_trail_that_starts_at_neither_first_piece_cannot_be_told() -> None:
    """One marble home, and nothing says whose it is: a different end for each port."""
    assert reading(HELD, [((2, 3, 4), ("blue",))]) == (
        {"near": sm.UNTOLD, "far": sm.UNTOLD}, sm.UNTOLD, [])


def test_a_run_with_no_trail_at_all_is_not_read_as_two_marbles_outside() -> None:
    assert reading(HELD, []) == ({"near": sm.UNTOLD, "far": sm.UNTOLD}, sm.UNTOLD, [])


def test_a_levers_lime_and_a_resting_marbles_grey_are_no_marbles_trail() -> None:
    before, last = drawn(HELD, [FAR_HOME])
    draw = ImageDraw.Draw(last)
    x, y = at(HELD, 3)
    draw.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(108, 159, 58))  # the lever, moved
    x, y = at(HELD, 4)
    draw.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(215, 215, 220))  # a marble at rest
    assert [m.colour for m in sm.read_run(HELD, before, last).marbles] == ["blue"]


def run_folder(folder: Path, p: sm.Probe, strokes: Sequence[Stroke]) -> None:
    folder.mkdir(parents=True)
    before, last = drawn(p, strokes)
    before.save(folder / "before.png")
    last.save(folder / "after_00.png")
    (folder / "frames.json").write_text(json.dumps({"placement": "active", "frames": 1}))


def test_judge_gives_each_run_a_line_and_says_when_two_runs_end_differently(
    tmp_path: Path,
) -> None:
    first, second, third = sm.round_probes(sm.HELD)[:3]
    run_folder(tmp_path / first.code / "run_1", first, [FAR_HOME])
    run_folder(tmp_path / first.code / "run_2", first, [FAR_TO_SWITCH, BOTH_HOME])
    run_folder(tmp_path / second.code / "run_1", second, [FAR_HOME])
    run_folder(tmp_path / second.code / "run_2", second, [FAR_HOME])
    (tmp_path / third.code).mkdir()
    (tmp_path / third.code / "frames.json").write_text(
        json.dumps({"placement": "inactive", "frames": 0}))
    lines = sm.judge(sm.HELD, tmp_path)
    assert lines[0] == f"{sm.HELD}: {sm.DECLARED[sm.HELD]}"
    mine = [line for line in lines if line.startswith(f"{first.name} ")]
    assert [line.split("]")[0].split("[")[1] for line in mine[:2]] == ["run_1", "run_2"]
    near, far = first.ports
    assert (f"near marble (pad side {near}): outside; far marble (pad side {far}): goal; "
            "trails: blue trail") in mine[0]
    assert mine[0].endswith("reads: agree, ends as with the near marble first")
    assert mine[1].endswith("reads: agree, ends as with the far marble first")
    assert mine[2].endswith("its 2 read runs ended DIFFERENTLY: the order is not fixed")
    assert [line for line in lines if line.startswith(f"{second.name} ")][2].endswith(
        "its 2 read runs ended alike")
    refused = [line for line in lines if line.startswith(f"{third.name} ")]
    assert refused == [f"{third.name} {third.code} [{third.code}]: {sm.REFUSED}; "
                       f"no marble ran; reads: {sm.UNTOLD}"]
    rest = sm.round_probes(sm.HELD)[3:]
    assert [line for line in lines if "no run (no frames)" in line] == [
        f"{p.name} {p.code}: no run (no frames)" for p in rest]


# ---------------------------------------------------------------- the judge, on played runs


def only_near(run: Path, cells: Sequence[tuple[int, int]]) -> tuple[Image.Image, Image.Image]:
    """A played run's frame before play, and its last frame kept only near `cells` (the rest
    as before play): one test of a board that holds several, its neighbours' trails left out."""
    last_file = sorted(run.glob("after_*.png"))[-1]
    before = Image.open(run / "before.png").convert("RGB")
    near = Image.new("L", before.size, 0)
    draw = ImageDraw.Draw(near)
    reach = 1.2 * STRETCH_PX
    for x, y in (screen_point(cell) for cell in cells):
        draw.ellipse((x - reach, y - reach, x + reach, y + reach), fill=255)
    return before, Image.composite(Image.open(last_file).convert("RGB"), before, near)


def played(code_folder: str, manifest: str) -> tuple[Path, list[dict]]:
    run, listed = sm.FRAMES_ROOT / code_folder, sm.OUT_DIR / manifest
    if not (run / "before.png").exists() or not listed.exists():
        pytest.skip(f"{code_folder}'s frames or {manifest} are not on disk")
    return run, json.loads(listed.read_text())["tests"]


def firsts_of(tiles: Sequence[Sequence], pad: Sequence[int]) -> dict[int, tuple[float, float]]:
    """Per side of the launch pad on `pad` with a piece beside it, that piece's screen point."""
    cells = {tuple(cell) for _, cell, _ in tiles}
    out = {}
    for side in range(6):
        beside = HexVector(y=pad[0], x=pad[1]).neighbor(side)
        if (beside.y, beside.x) in cells:
            out[side] = screen_point((beside.y, beside.x))
    return out


def test_on_ogivhbfrk7_each_pads_two_marbles_are_told_apart_and_read_home() -> None:
    """D106's board: three pads, two marbles each, all six in their goals (s50)."""
    run, tests = played("OGIVHBFRK7/run_2", "two_marbles_run2.json")
    for test in tests:
        cells = [tuple(cell) for _, cell, _ in test["tiles"]]
        (pad,) = [cell for kind, cell, _ in test["tiles"] if kind == "STARTER"]
        goals = [piece_point(TileKind[kind], tuple(cell)) for kind, cell, _ in test["tiles"]
                 if kind.startswith("GOAL")]
        firsts = firsts_of(test["tiles"], pad)
        marbles = sm.marbles_seen(*only_near(run, cells), firsts, goals)
        assert len(marbles) == 2 and all(m.in_goal for m in marbles), test["name"]
        assert sorted(port for m in marbles for port in m.ports) == sorted(firsts), test["name"]
        assert sm.port_ends(sm.worlds(marbles, sorted(firsts)), sorted(firsts)) == dict.fromkeys(
            firsts, sm.INSIDE)


def past_the_switch(run: Path, test: dict) -> list[bool]:
    """Per marble of one `probe_switch_flip` test, whether its trail runs on past the switch:
    an end nearer the empty cell behind the switch's side 2, its way out, than the switch."""
    cells = [tuple(cell) for _, cell, _ in test["tiles"]]
    centre = HexVector(y=test["centre"][0], x=test["centre"][1])
    switch, behind = screen_point((centre.y, centre.x)), centre.neighbor(sm.STEM_SIDE)
    out = screen_point((behind.y, behind.x))
    marbles = sm.marbles_seen(*only_near(run, cells), {}, [])
    return [any(math.dist(end, out) < math.dist(end, switch) for end in m.ends)
            for m in marbles]


def test_on_8wl7rxs9h4_both_marbles_of_a_pair_are_read_past_the_switch() -> None:
    """s48-t4: the near marble passed, the lever flipped, and the far one passed too. Their
    trails share the way out, each colour in turn."""
    run, tests = played("8WL7RXS9H4", "switch_flip_run3.json")
    for test in tests:
        assert past_the_switch(run, test) == [True, True], test["name"]


def test_on_zjr47duffx_a_lone_marble_held_by_the_lever_is_read_short_of_the_switch() -> None:
    """s48-t4's controls: the marble comes in by the closed branch and stays in the switch."""
    run, tests = played("ZJR47DUFFX", "switch_flip.json")
    held = [t for t in tests if t["name"].endswith("_stop_only")]
    assert len(held) == 2
    for test in held:
        assert past_the_switch(run, test) == [False], test["name"]


# ---------------------------------------------------------------- the night plan


def test_the_night_plan_plays_each_half_twice_under_its_declared_outcome() -> None:
    plan = load_plan(PLAN, repeat=False, seed=0)
    assert [r.name for r in plan.rounds] == [sm.HELD, sm.BACKWARD]
    for rnd in plan.rounds:
        assert isinstance(rnd, ProbeRound)
        assert rnd.probe == tuple(p.code for p in sm.round_probes(rnd.name))
        assert (rnd.runs, rnd.judge) == (2, f"scripts.probe_second_marble --judge {rnd.name}")
        assert rnd.declared == sm.DECLARED[rnd.name]
