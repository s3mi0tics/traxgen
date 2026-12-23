"""A palette in, labelled share codes out: verified, or unverified valid (s55-t7, D134).

    uv run python -m scripts.deliver                                   # 3 codes from Colby's set
    uv run python -m scripts.deliver --count 5 --candidates 8 --max-pieces 4
    uv run python -m scripts.deliver --pieces STARTER=1,GOAL_RAIL=1,CURVE=6,CROSS=2
    uv run python -m scripts.deliver --cover --count 10 --candidates 20 --dry-run

`--cover` (s57-t18) aims the picks at the placements no handed-out course holds yet
(`night_coverage`'s missing set): greedy set cover over routes the checker, the
validator and the trail reader all take, then today's spread sampling for any slots
left. `--dry-run` prints the picks, and with `--cover` what each covers, and stops
before any upload. `--seed` (s59-t2) draws other picks from the same settings, and the
same seed the same ones; the night runner gives each round its own.

A build an earlier run handed out is not picked again (s59-t81). A course is titled by
its place in the run, so the same route in a later run is other bytes and gets another
share code: one build went out as `OA59BR6E6Y` and as `3EFPHV79PV`. The earlier runs are
every run under the same root, found as `night_coverage` finds them. A hand-out is a code
in a run's top-level `delivered` list. A build is the run's kept .course file less its
title and the other fields that name an upload (`build_of`). The spread sampling passes
over such a route for the next in line at its start, and stderr says how many picks were
left out. When the search has no more to give, fewer courses are played, and stderr says
that too.

The user story (vision.md) end to end:

1. sample the standard square for routes the graph checker calls VALID within the
   palette, clear of the toolbar, `--candidates` of them on different launch pads and
   spread over the middle kinds and, with `--rails`, the rail counts, each as long as
   its pad allows (`route_search.sample_routes`, s55-t55, s59-t2);
2. validate each strictly, write it, upload it;
3. play them all in one emulator boot (`probe_finish_frames`' load, watch and
   cleanup, frames kept), two tries per course;
4. judge each run by where its trail ends, read with its own course file
   (`trail.read_run`: the last frame, and earlier frames when the last cannot tell),
   and label it (`trail.label_run`, s57-t21): **verified** when its trail is seen to
   end in the goal and the track rules (`check_course`) call it VALID (s59-t53);
   **unverified valid** when the rules call it VALID, its play button read active and
   the reader cannot tell; **rejected** when the button is pale, a trail is seen to end
   elsewhere, a trail is seen to finish on a course the rules do not call VALID, or the
   run had not ended by its last frame; **not played** when the course never loaded or
   no frame came after play (s59-t26), or play never started (the stop square in no
   frame) on a button not read pale (s59-t34).
   The burst is recorded beside the label and never decides it. Two marks, Colby's
   buckets (s59), sit in each row that played and in a deliver.json list of the
   handed-out codes that carry them, and never change a label: `goal_hidden`, an
   unverified-valid course whose goal the camera cannot see, which the rules verify
   later; and `switch_one_marble`, a course the checker let in past its narrowed
   switch guard (`TrackVerdict.switch_one_marble`, s59-t5);
5. hand out verified and unverified-valid codes, verified first, at most `--count`,
   each labelled (Colby, s57: "use our valid track rules as a higher priority than
   can we see the ending. The ending is just for verification."). A seen miss is never
   handed out. `--cover` picks are no longer skipped because the trail reader would
   refuse them (CATCH r4, s57-t18): they play, and come out unverified valid unless an
   earlier frame verifies them. Without `--cover` the picks are today's, the reader's
   refusals still skipped, so the default hand-out is unchanged.

The grader checks itself in every boot (s55-t73, the gap s55-t44 named): before the
candidates, the same boot loads the control `KN6F459ZR3`, whose screenshot must hash
to `android.CONTROLS` (D115), and plays two planted misses, which the judge must not
call finished: `NEJM79WSO7` (the s54-t6 `miss` course, a goal rail turned one step,
#81) and `9SJW2ZA42P` (s58-t4's drop into a turned catch on a level; s58-t20). If any
check fails, or a planted miss never plays, nothing is handed out: deliver.json says
`grader: failed: ...` and the exit is 5. `--no-controls` skips all three, for
debugging; its deliver.json says `grader: skipped`.

Output: screenshots/deliver/<stamp>/ (or `--out`) with each course, its frames,
uploads.json (rewritten after every upload, so a run that dies in its boot still says
what it uploaded; s58-t2), played.json (codes and runs, written before judging),
deliver.json (with the verdicts and the grader, each grader check's `problems` beside
it) and grader/<code>/ for the control's and the planted misses' frames.
The last stdout lines are the delivered share codes, one per line, a verified code
alone and an unverified one followed by `unverified valid`; a marked code is followed
by its label and its marks, as `CODE unverified valid, goal hidden` or
`CODE verified, switch one marble`. Exit 0 when at
least `--count` were delivered, 3 when fewer, 5 when the grader failed its own check
(nothing delivered).

In deliver.json the word `delivered` means two things (s59-t75; nothing is renamed):

- a row's `delivered` is true when the course may be handed out: its label is verified
  or unverified valid, and its boot's grader did not fail. It says the course
  qualified. A planted check's record under the grader carries the same flag, and
  there it must be false;
- the file's top-level `delivered` list holds the codes that were handed out: the
  qualifying rows, verified first, cut at `--count`. It is empty when the grader failed.

A row can be true and missing from the list: played, qualified and not handed out. So
count hand-outs from the list, never from the rows. `night`, `night_report` and
`night_coverage` read the list. The `unverified` list and each mark's list hold
handed-out codes only, as the top-level `delivered` list does.

Path: traxgen/scripts/deliver.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, fields
from pathlib import Path

from scripts.night_coverage import (
    GOAL_HIDDEN,
    MARKS,
    SWITCH_ONE_MARBLE,
    CoverPool,
    Placement,
    cover_pool,
    greedy_cover,
    label,
    mark_words,
    marks_of,
    seen_placements,
)
from traxgen.__main__ import SETS, palette, parse_pieces
from traxgen.android import (
    DEFAULT_SCREENSHOT_DIR,
    FinishStatus,
    RenderResult,
    check_control,
    judge_finish,
    placement_of,
)
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.hex import HexVector
from traxgen.inventory import Inventory
from traxgen.parser import parse_course
from traxgen.ring_board import under_toolbar
from traxgen.route_search import Route, course_of, sample_routes
from traxgen.serializer import serialize_course
from traxgen.track_graph import check_course
from traxgen.trail import (
    HANDED_OUT,
    FinishLabel,
    TrailUnreadableError,
    decide_finish,
    label_run,
    read_run,
    trail_layout,
)
from traxgen.types import TileKind
from traxgen.validator import validate_strict

OUT = Path(DEFAULT_SCREENSHOT_DIR) / "deliver"

# `--cover` walks the search this deep: `night_coverage`'s defaults, so its picks aim
# at the same wanted set the coverage table counts. Depth 2 with one rail is 440k
# routes, ~100 s to walk; depth 3 is 4.65M, ~320 s before any check (s57-t18).
COVER_MAX_MIDDLE = 2
COVER_MAX_RAILS = 1

# Exit codes: 0 enough delivered, 2 usage, 3 fewer than --count, 5 the grader failed
# its own check in this boot, so nothing was handed out (s55-t73).
EXIT_SHORT = 3
EXIT_GRADER_FAILED = 5

# The per-boot control (D115): its rendered screenshot must hash to android.CONTROLS.
CONTROL_CODE = "KN6F459ZR3"
# The planted miss: s54-t6's `miss` (scripts/probe_trail_cases.py), a three-curve route
# with its GOAL_RAIL turned one step past the rotation that catches (#81). Its tiles are
# written out here because rebuilding it through the probe's search takes ~45 s; the
# sha256 pins them to the bytes uploaded as NEJM79WSO7 (cases.json).
PLANTED_MISS_CODE = "NEJM79WSO7"
PLANTED_MISS_TILES: tuple[tuple[TileKind, HexVector, int], ...] = (
    (TileKind.STARTER, HexVector(y=-6, x=4), 0),
    (TileKind.CURVE, HexVector(y=-6, x=5), 0),
    (TileKind.CURVE, HexVector(y=-5, x=4), 1),
    (TileKind.CURVE, HexVector(y=-5, x=3), 2),
    (TileKind.GOAL_RAIL, HexVector(y=-4, x=3), 1),
)
PLANTED_MISS_SHA256 = "d3e4f89241c162ce780f8a3ef2ce7a49b3de13db76987833ff2ab9a6d8cf36d7"
# The planted level miss (s58-t4, played s58-t15): a launch pad on a level, a DROP piece
# and a CATCH turned two sides away from its goal, so the marble leaves the CATCH onto
# bare plate; the trail is seen to miss. `scripts.probe_level_miss`'s `drop_catch_turned`,
# written out for the same reason as the ground miss. The sha256 pins it to the bytes
# uploaded as 9SJW2ZA42P.
PLANTED_LEVEL_MISS_CODE = "9SJW2ZA42P"
PLANTED_LEVEL_MISS_ROUTE = Route(
    tiles=(
        (TileKind.STARTER, HexVector(y=-2, x=1), 0),
        (TileKind.DROP, HexVector(y=-1, x=0), 5),
        (TileKind.CATCH, HexVector(y=-1, x=0), 3),
        (TileKind.GOAL_RAIL, HexVector(y=-1, x=-1), 4),
    ),
    level=HexVector(y=-3, x=2),
)
PLANTED_LEVEL_MISS_TITLE = "traxgen-lm-drop_catch_turned"
PLANTED_LEVEL_MISS_SHA256 = "6c0a8da4275edfdac89f2e812b4a1b743c76b086fdfb413ecdaf3cdfb549ccf2"

# `play(code, folder)` loads one course in the running boot, plays it, saves
# before.png and after_NN.png into `folder`, and returns a record; a record with
# "error" means the course never played.
Player = Callable[[str, Path], dict[str, object]]
Uploader = Callable[[bytes], str]


@dataclass(frozen=True)
class Candidate:
    name: str
    route: Route
    course: Course
    data: bytes

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.data).hexdigest()


def readable(route: Route) -> bool:
    """No tile drawn under the app's toolbar, where the trail cannot be read (s47-t3)."""
    return not any(under_toolbar(cell) for _, cell, _ in route.tiles)


def trail_readable(route: Route) -> bool:
    """The trail reader takes the route's course: one it refuses could never be handed
    out, so it is not worth a play (s55-t40, level courses with a goal drawn under the
    raised part of the route)."""
    try:
        trail_layout(course_of(route, plate_offsets=STANDARD_SQUARE))
    except TrailUnreadableError:
        return False
    return True


# A build: what stands on the board, as a .course file holds it. Every field of the
# parsed course but the two that name an upload: the header (guid, save version) and
# the metadata (title, timestamp). Two courses that differ in a cell, a turn, a rail or
# where a level stands are different builds (s59-t81).
Build = tuple[object, ...]
PER_UPLOAD = frozenset({"header", "meta_data"})


def build_of(data: bytes) -> Build:
    """The build a .course file holds. A course built here is serialized and read back
    the same way, so both sides compare as the format stores them."""
    course = parse_course(data)
    return tuple(getattr(course, f.name) for f in fields(course) if f.name not in PER_UPLOAD)


def handed_out_builds(root: Path) -> frozenset[Build]:
    """The build of every course a run under `root` handed out, the runs found as
    `night_coverage.handed_out` finds them. A hand-out is a code in a deliver.json's
    top-level `delivered` list, never a row's own flag (the module docstring). Each build
    is read from the .course file its run kept, since a row does not say where a level
    stands. The read is quick: 64 runs with 230 hand-outs took 0.04 to 0.14 s (s59-t81)."""
    builds: set[Build] = set()
    for path in sorted(root.glob("*/deliver.json")):
        manifest = json.loads(path.read_text())
        codes = set(manifest.get("delivered", []))
        builds.update(build_of((path.parent / row["file"]).read_bytes())
                      for row in manifest.get("rows", []) if row.get("code") in codes)
    return frozenset(builds)


@dataclass
class EarlierHandOuts:
    """The builds earlier runs handed out, and how many picks this run left out for
    being one of them. A pick is counted when it was next in line at its start, so the
    count can pass the number of candidates wanted."""

    builds: frozenset[Build] = frozenset()
    left_out: int = 0

    def new_build(self, route: Route) -> bool:
        """Whether no earlier run handed out `route`'s build; one that did is counted."""
        if not self.builds:
            return True
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        if build_of(serialize_course(course)) not in self.builds:
            return True
        self.left_out += 1
        return False


def candidates(
    inventory: Inventory, n: int, max_middle: int, using: frozenset[TileKind] = frozenset(),
    *, rails: bool = False, rail_only: bool = False, max_rails: int = 1, min_rails: int = 0,
    levels: bool = False, climb_only: bool = False, seed: int | None = None,
    fresh: Callable[[Route], bool] = lambda _r: True,
) -> list[Candidate]:
    """`n` routes as strictly valid courses, each with its bytes, picked by `sample_routes`
    (spread over launch pads, middle kinds and rail counts, s55-t55, s59-t2; `seed` varies
    the picks); with `using`, only routes holding at least one of those kinds; with
    `rail_only`, only routes starting down a rail (which needs `rails`). `fresh` is asked
    of a route the trail reader takes, and one it refuses is passed over for the next in
    line at its start: `EarlierHandOuts.new_build`, so that a build an earlier run handed
    out is not picked again (s59-t81)."""
    routes = sample_routes(
        inventory, plate_offsets=STANDARD_SQUARE, max_middle=max_middle, n=n,
        rails=rails, max_rails=max_rails, min_rails=max(min_rails, 1 if rail_only else 0),
        levels=levels,
        accept=route_filter(using, rail_only=rail_only, climb_only=climb_only),
        check=lambda r: trail_readable(r) and fresh(r), seed=seed,
    )
    return as_candidates(inventory, routes)


def route_filter(
    using: frozenset[TileKind] = frozenset(), *, rail_only: bool = False,
    climb_only: bool = False, min_rails: int = 0,
) -> Callable[[Route], bool]:
    """deliver's cheap filters on a route: clear of the toolbar, holding one of `using`,
    down a rail, up a cannon's climb, with at least `min_rails` rails."""
    return lambda r: (
        readable(r)
        and (not using or bool({k for k, _, _ in r.tiles} & using))
        and (not rail_only or bool(r.rails))
        and (not climb_only or any(drop < 0 for _, _, drop in r.rails))
        and len(r.rails) >= min_rails
    )


def as_candidates(inventory: Inventory, routes: Sequence[Route]) -> list[Candidate]:
    """The routes as strictly valid courses named c1, c2, ..., each with its bytes."""
    out = []
    for i, route in enumerate(routes, 1):
        course = course_of(route, plate_offsets=STANDARD_SQUARE, title=f"traxgen-deliver-{i}")
        validate_strict(course, inventory)
        out.append(Candidate(f"c{i}", route, course, serialize_course(course)))
    return out


@dataclass(frozen=True)
class CoverPlan:
    """`--cover`'s picks and what they aim at (s57-t18)."""

    candidates: list[Candidate]
    # Per candidate, the missing placements it newly covers (empty for a fill-in).
    covers: list[frozenset[Placement]]
    pool: CoverPool


def cover_candidates(
    inventory: Inventory, n: int, max_middle: int, using: frozenset[TileKind] = frozenset(),
    *, rails: bool = False, rail_only: bool = False, max_rails: int = 1, min_rails: int = 0,
    levels: bool = False, climb_only: bool = False, root: Path = OUT,
    seed: int | None = None, fresh: Callable[[Route], bool] = lambda _r: True,
) -> CoverPlan:
    """`n` candidates aimed at the placements no handed-out course under `root` holds.

    One walk of the search at `night_coverage`'s depth (`COVER_MAX_MIDDLE` middle
    pieces, `COVER_MAX_RAILS` rail, rails and levels on) finds, per missing placement,
    routes the checker and validator call VALID, that pass deliver's filters and that
    the track rules call VALID: the trail reader's refusal no longer drops them, since a
    course it cannot read is handed out unverified valid (s57-t21). Greedy set cover
    picks from them: each pick holds at least
    one missing placement no earlier pick holds. Slots left over, or all of them when
    nothing missing is reachable, go to `candidates`' spread sampling, with the same
    flags, `seed` and `fresh`, skipping routes already picked. Only that fill asks
    `fresh` (s59-t81): an aimed pick holds a placement no handed-out course under `root`
    holds, so its build was never handed out.
    """
    pool = cover_pool(
        inventory, seen_placements(root),
        max_middle=COVER_MAX_MIDDLE, max_rails=COVER_MAX_RAILS,
        accept=route_filter(using, rail_only=rail_only, climb_only=climb_only,
                            min_rails=min_rails),
    )
    picks = greedy_cover(pool, n)
    routes = [r for r, _ in picks]
    covers = [gain for _, gain in picks]
    if len(routes) < n:
        spread = candidates(inventory, n, max_middle, using, rails=rails, rail_only=rail_only,
                            max_rails=max_rails, min_rails=min_rails, levels=levels,
                            climb_only=climb_only, seed=seed, fresh=fresh)
        for c in spread:
            if len(routes) >= n:
                break
            if c.route not in routes:
                routes.append(c.route)
                covers.append(frozenset())
    return CoverPlan(as_candidates(inventory, routes), covers, pool)


def planted_miss() -> Candidate:
    """The planted miss as a candidate (its route is not needed to judge it)."""
    from scripts.probe_trail_cases import course_from

    course = course_from(PLANTED_MISS_TILES, "traxgen-trail-miss")
    data = serialize_course(course)
    found = hashlib.sha256(data).hexdigest()
    if found != PLANTED_MISS_SHA256:
        raise RuntimeError(f"planted miss rebuilt to sha256 {found}, not {PLANTED_MISS_SHA256}")
    return Candidate("planted_miss", None, course, data)  # type: ignore[arg-type]


def planted_level_miss() -> Candidate:
    """The planted level miss as a candidate, refused if its bytes are not `9SJW2ZA42P`'s."""
    course = course_of(PLANTED_LEVEL_MISS_ROUTE, plate_offsets=STANDARD_SQUARE,
                       title=PLANTED_LEVEL_MISS_TITLE)
    data = serialize_course(course)
    found = hashlib.sha256(data).hexdigest()
    if found != PLANTED_LEVEL_MISS_SHA256:
        raise RuntimeError(
            f"planted level miss rebuilt to sha256 {found}, not {PLANTED_LEVEL_MISS_SHA256}")
    return Candidate("planted_level_miss", PLANTED_LEVEL_MISS_ROUTE, course, data)


def grade_control(folder: Path, record: dict[str, object]) -> list[str]:
    """What is wrong with this boot's control load; empty when it rendered as always."""
    if "error" in record:
        return [f"control {CONTROL_CODE} never loaded: {record['error']}"]
    result = RenderResult(folder / "rendered.png", placement_of(record))
    return [f"control {CONTROL_CODE}: {p}" for p in check_control(CONTROL_CODE, result)]


# A planted check's verdicts when it was not judged (s59-t37): it never loaded, or it
# loaded and its run was not judged. That is play that never started or had not ended by
# the last frame, or, where the trail is unread, a finished burst over several trails
# (`decide_finish`), which the level miss can meet: its CATCH gives its trail two ends.
# None is ever a pass.
NOT_RUN = frozenset({"no run", FinishStatus.UNJUDGED.value})


def did_not_run(check: Mapping[str, object]) -> bool:
    """A planted check that was not judged (`NOT_RUN`) and that the judge would not hand
    out. The night reads it as a check that did not run, never a grader alarm. One the
    judge would hand out ran wrong, whatever its verdict (s59-t40)."""
    return (check.get("verdict") in NOT_RUN and not check.get("delivered")
            and check.get("label") != FinishLabel.UNVERIFIED_VALID.value)


def grade_planted_miss(
    miss: Candidate, folder: Path, record: dict[str, object],
    code: str = PLANTED_MISS_CODE,
) -> tuple[list[str], dict[str, object]]:
    """What is wrong with this boot's planted miss, and its verdict. The judge must
    neither call it finished (by trail or by burst) nor label it anything but rejected
    (s57-t21), and it must have played and been judged (not `NOT_RUN`). The hand-out is
    checked first, so a check the judge would hand out is never merely not judged."""
    try:
        verdict = judge(miss, folder, record)
    except Exception as exc:
        verdict = {"verdict": "error", "source": f"{type(exc).__name__}: {exc}",
                   "delivered": False}
    name = f"planted miss {code}"
    if verdict.get("label") == FinishLabel.UNVERIFIED_VALID.value:
        return [f"{name} labelled unverified valid ({verdict.get('label_reason')})"], verdict
    if verdict["verdict"] == FinishStatus.FINISHED.value or verdict["delivered"]:
        return [f"{name} read finished ({verdict['source']})"], verdict
    if did_not_run(verdict) or verdict["verdict"] == "error":
        return [f"{name} not judged: {verdict['source']}"], verdict
    return [], verdict


def judge(candidate: Candidate, folder: Path, record: dict[str, object]) -> dict[str, object]:
    """The verdict and label on one played course, read from its saved frames and its
    own bytes. `verdict` and `source` are the finish as before s57-t21 (the trail, else
    the burst's guess); `label` decides the hand-out (`trail.label_run`)."""
    not_played = FinishLabel.NOT_PLAYED.value
    if "error" in record:
        return {"verdict": "no run", "source": str(record["error"]), "delivered": False,
                "label": not_played, "label_reason": "never played"}
    n = int(record["frames"])  # type: ignore[arg-type]
    before = (folder / "before.png").read_bytes()
    shots = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(n)]
    if not shots:
        return {"verdict": "no run", "source": "no frames after play", "delivered": False,
                "label": not_played, "label_reason": "no frames after play"}
    trail = read_run(before, shots, candidate.course)
    burst = judge_finish(before, shots)
    status, source = decide_finish(trail, burst)
    rules = check_course(candidate.course)
    labelled = label_run(trail, burst, placement=placement_of(record), rules=rules)
    return {
        "verdict": status.value,
        "source": source,
        "burst": f"{burst.status.value}, {burst.peak_sparkles} sparkles",
        "ends": [
            None if e.end is None else {"pad": e.pad, "distance_px": e.distance_px,
                                        "heading": e.heading, "goal": e.goal}
            for e in trail.ends
        ],
        "label": labelled.label.value,
        "label_reason": labelled.reason,
        "label_burst": labelled.burst,
        GOAL_HIDDEN: labelled.goal_hidden,
        SWITCH_ONE_MARBLE: rules.switch_one_marble,
        # The row's flag, not a hand-out: true means this label may be handed out.
        # `hand_out` picks among the true rows, and only the codes it picks go into
        # deliver.json's top-level `delivered` list (the module docstring, s59-t75).
        "delivered": labelled.label in HANDED_OUT,
    }


def run(
    cands: Sequence[Candidate],
    out: Path,
    *,
    upload: Uploader,
    play_all: Callable[[list[tuple[str, Path]]], dict[str, dict[str, object]]],
) -> list[dict[str, object]]:
    """Write, upload, play and judge every candidate; one manifest row each (no grader)."""
    return play_and_judge(cands, out, upload=upload, play_all=play_all, controls=False)[0]


def play_and_judge(
    cands: Sequence[Candidate],
    out: Path,
    *,
    upload: Uploader,
    play_all: Callable[[list[tuple[str, Path]]], dict[str, dict[str, object]]],
    controls: bool = True,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    """`run`, with the grader's own check first in the same boot when `controls`.

    Returns the candidate rows and the grader's record, whose "grader" is "ok",
    "failed: <why>" or "skipped". A failed grader leaves every row undelivered.
    """
    out.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    plan: list[tuple[str, Path]] = []
    uploaded: list[dict[str, object]] = []
    miss = level_miss = None
    if controls:
        miss = planted_miss()
        level_miss = planted_level_miss()
        (out / "planted_miss.course").write_bytes(miss.data)
        (out / "planted_level_miss.course").write_bytes(level_miss.data)
        for code in (CONTROL_CODE, PLANTED_MISS_CODE, PLANTED_LEVEL_MISS_CODE):
            folder = out / "grader" / code
            folder.mkdir(parents=True, exist_ok=True)
            plan.append((code, folder))
    for c in cands:
        (out / f"{c.name}.course").write_bytes(c.data)
        code = upload(c.data)
        # Rewritten per upload: the night runner counts uploads from it (s58-t2).
        uploaded.append({"name": c.name, "code": code, "sha256": c.sha256})
        (out / "uploads.json").write_text(json.dumps(
            {"candidates": len(cands), "uploaded": uploaded}, indent=2) + "\n")
        folder = out / code
        folder.mkdir(exist_ok=True)
        plan.append((code, folder))
        rows.append({
            "name": c.name, "code": code, "file": f"{c.name}.course", "sha256": c.sha256,
            "pieces": len(c.route.middle),
            "tiles": [[k.name, [p.y, p.x], r] for k, p, r in c.route.tiles],
        })
        print(f"{c.name}: uploaded {code} ({len(c.route.middle)} middle pieces)", file=sys.stderr)
    records = play_all(plan)
    graded, plan = plan[: len(plan) - len(rows)], plan[len(plan) - len(rows):]
    for row, (code, _folder) in zip(rows, plan, strict=True):
        record = records.get(code, {"error": "not played"})
        row["run"] = {k: v for k, v in record.items() if k in ("attempt", "error", "frames")}
    # Written before any judging, so a judge that fails cannot lose the codes (s55-t32).
    (out / "played.json").write_text(json.dumps(rows, indent=2) + "\n")
    grader: dict[str, object] = {"grader": "skipped"}
    if miss is not None and level_miss is not None:
        (control_code, control_dir), (miss_code, miss_dir), (lm_code, lm_dir) = graded
        control_record = records.get(control_code, {"error": "not played"})
        miss_record = records.get(miss_code, {"error": "not played"})
        lm_record = records.get(lm_code, {"error": "not played"})
        control_problems = grade_control(control_dir, control_record)
        miss_problems, miss_verdict = grade_planted_miss(miss, miss_dir, miss_record)
        lm_problems, lm_verdict = grade_planted_miss(level_miss, lm_dir, lm_record, lm_code)
        problems = control_problems + miss_problems + lm_problems
        grader = {
            "grader": "failed: " + "; ".join(problems) if problems else "ok",
            "control": {"code": control_code, "folder": str(control_dir.relative_to(out)),
                        "placement": control_record.get("placement"),
                        "error": control_record.get("error"),
                        "problems": control_problems},
            "planted_miss": {"code": miss_code, "file": "planted_miss.course",
                             "sha256": miss.sha256,
                             "folder": str(miss_dir.relative_to(out)), **miss_verdict,
                             "problems": miss_problems},
            "planted_level_miss": {"code": lm_code, "file": "planted_level_miss.course",
                                   "sha256": level_miss.sha256,
                                   "folder": str(lm_dir.relative_to(out)), **lm_verdict,
                                   "problems": lm_problems},
        }
    for row, c, (code, folder) in zip(rows, cands, plan, strict=True):
        record = records.get(code, {"error": "not played"})
        try:
            row.update(judge(c, folder, record))
        except Exception as exc:  # recorded as this candidate's verdict; never handed out
            row.update({"verdict": "error", "source": f"{type(exc).__name__}: {exc}",
                        "delivered": False})
        if c.route.rails:
            row["rails"] = [
                {"from": i, "direction": d, "drop": drop} for i, d, drop in c.route.rails
            ]
            row["heights"] = list(c.route.heights)
    if str(grader["grader"]).startswith("failed"):
        for row in rows:  # the boot's grader is not trusted, so no verdict in it is
            if row["delivered"]:
                row["delivered"] = False
                row["withheld"] = "grader failed its own check in this boot"
    return rows, grader


def hand_out(rows: Sequence[dict[str, object]], count: int) -> list[dict[str, object]]:
    """The rows to hand out: every delivered row, verified ones first, at most `count`.

    "Delivered row" is the row's own flag: its label may be handed out. The rows
    returned are the ones that are handed out, and `main` writes their codes as
    deliver.json's top-level `delivered` list. A flagged row cut by `count` keeps its
    flag and is in no list (s59-t75).
    """
    rank = {label.value: i for i, label in enumerate(HANDED_OUT)}
    picked = [r for r in rows if r["delivered"]]
    return sorted(picked, key=lambda r: rank.get(str(r.get("label")), 0))[:count]


def play_in_one_boot(plan: list[tuple[str, Path]]) -> dict[str, dict[str, object]]:
    """Every code in one emulator session, two tries each (#21), frames kept. Each
    record keeps every failed try's error fields and evidence (s59-t33,
    `probe_finish_frames.two_tries`)."""
    from scripts.emulator import session
    from scripts.probe_finish_frames import clean_up, load_by_link, two_tries, watch

    records: dict[str, dict[str, object]] = {}
    with session(out=lambda line: print(line, file=sys.stderr)) as ctx:
        for code, folder in plan:

            def play(attempt: int, code: str = code, folder: Path = folder) -> dict[str, object]:
                print(f"{code}: playing, attempt {attempt}", file=sys.stderr)
                played = {"placement": load_by_link(ctx, code, folder), **watch(ctx, folder)}
                clean_up(ctx)
                return played

            record = two_tries(ctx, code, play)
            (folder / "frames.json").write_text(json.dumps(record, indent=2))
            records[code] = record
    return records


def play_record(folder: Path) -> dict[str, object] | None:
    """The play record (frames.json) in `folder`; None when there is none, so the boot
    never reached that code. One on disk that does not read as a record is a play that
    failed for a reason no record says (s59-t37): `{"error": ...}`, as `play_and_judge`
    records a code that was never played, so its cause reads `unknown`."""
    path = folder / "frames.json"
    if not path.is_file():
        return None
    try:
        record = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        return {"error": f"play record unreadable ({type(exc).__name__}: {exc})"}
    if not isinstance(record, dict):
        return {"error": f"play record unreadable (a {type(record).__name__}, not a record)"}
    return record


def play_records(out: Path) -> list[dict[str, object]]:
    """The play records (frames.json) a run left in `out`, in the order its boot played
    them: the grader's three codes, then the candidates as uploads.json lists them. A
    code its boot never reached has none, and is left out. The night reads a dead
    boot's first failure from these (s59-t33)."""
    folders = [out / "grader" / code
               for code in (CONTROL_CODE, PLANTED_MISS_CODE, PLANTED_LEVEL_MISS_CODE)]
    try:
        uploaded = json.loads((out / "uploads.json").read_text())["uploaded"]
        folders += [out / str(u["code"]) for u in uploaded]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return [r for r in map(play_record, folders) if r is not None]


def print_dry_run(cands: Sequence[Candidate], plan: CoverPlan | None) -> None:
    """The picks, one per line, and with `--cover` what each covers and what none can."""
    if plan is not None:
        pool = plan.pool
        print(f"missing: {len(pool.missing)} placement(s) no handed-out course holds")
    for i, c in enumerate(cands):
        tiles = " ".join(f"{k.name}@({p.y},{p.x})r{r}" for k, p, r in c.route.tiles)
        rails = f" rails={list(c.route.rails)}" if c.route.rails else ""
        aim = ""
        if plan is not None:
            gain = plan.covers[i]
            aim = (" covers: " + ", ".join(sorted(label(p) for p in gain))) if gain else (
                " covers: nothing missing (spread fill)")
        print(f"{c.name} {c.sha256[:12]} {tiles}{rails}{aim}")
    if plan is None:
        return
    covered = set().union(*plan.covers) if plan.covers else set()
    reachable = set(plan.pool.routes)
    print(f"covered by these picks: {len(covered)} of {len(plan.pool.missing)}")
    if reachable - covered:
        print("reachable, past --candidates: "
              + ", ".join(sorted(label(p) for p in reachable - covered)))
    if plan.pool.refused:
        print("no route deliver would play (filters or rules refuse every one tried): "
              + ", ".join(sorted(label(p) for p in plan.pool.refused)))


def build_parser() -> argparse.ArgumentParser:
    """deliver's command line; the night runner checks its rounds against it (s58-t2)."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    parser.add_argument("--set", default="vertical-starter", choices=sorted(SETS))
    parser.add_argument("--pieces", default=None, help="the build palette, KIND=N,...")
    parser.add_argument("--count", type=int, default=3, help="share codes wanted")
    parser.add_argument("--candidates", type=int, default=None,
                        help="courses to play (default: twice --count)")
    parser.add_argument("--max-pieces", type=int, default=3)
    parser.add_argument("--rails", action="store_true",
                        help="also start routes from a raised launch pad down a rail")
    parser.add_argument("--with-rail", action="store_true",
                        help="only routes starting down a rail (implies --rails)")
    parser.add_argument("--levels", action="store_true",
                        help="also start routes on a level, down a drop piece into a catch; "
                             "handed out verified, or unverified valid when the trail "
                             "reader cannot tell, as when the goal is hidden under the "
                             "level (D134)")
    parser.add_argument("--with-climb", action="store_true",
                        help="only routes where a cannon lifts the marble up a rail "
                             "(implies --rails)")
    parser.add_argument("--max-rails", type=int, default=1, help="most rails per route")
    parser.add_argument("--min-rails", type=int, default=0, help="fewest rails per route")
    parser.add_argument("--no-controls", action="store_true",
                        help="skip the per-boot control and planted misses (debugging only; "
                             "the grader is then unchecked)")
    parser.add_argument("--with", dest="using", default=None,
                        help="only routes holding at least one of these kinds, KIND,...")
    parser.add_argument("--cover", action="store_true",
                        help="aim the picks at placements no handed-out course holds yet "
                             "(night_coverage), then fill with the usual spread sampling")
    parser.add_argument("--seed", type=int, default=None,
                        help="draw other picks from the same settings; the same seed draws "
                             "the same ones (the night runner gives each round its own)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the picks (and with --cover what each covers); "
                             "no upload, no emulator")
    parser.add_argument("--out", type=Path, default=None,
                        help="this run's folder (default: screenshots/deliver/<stamp>); "
                             "the night runner names it before the run starts")
    return parser


def main(
    argv: list[str] | None = None,
    *,
    upload: Uploader | None = None,
    play_all: Callable[[list[tuple[str, Path]]], dict[str, dict[str, object]]] | None = None,
    out_root: Path = OUT,
) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    inventory = SETS[args.set]
    if args.pieces is not None:
        try:
            inventory = palette(inventory, parse_pieces(args.pieces))
        except ValueError as exc:
            parser.error(f"--pieces: {exc}")
    n = args.candidates if args.candidates is not None else 2 * args.count
    using: frozenset[TileKind] = frozenset()
    if args.using:
        try:
            using = frozenset(TileKind[k.strip().upper()] for k in args.using.split(","))
        except KeyError as exc:
            parser.error(f"--with: no piece called {exc}")

    earlier = EarlierHandOuts(handed_out_builds(out_root))
    flags: dict = {"rails": args.rails or args.with_rail or args.min_rails > 0 or args.with_climb,
                   "rail_only": args.with_rail, "max_rails": args.max_rails,
                   "min_rails": args.min_rails, "levels": args.levels,
                   "climb_only": args.with_climb, "seed": args.seed,
                   "fresh": earlier.new_build}
    plan = None
    if args.cover:
        plan = cover_candidates(inventory, n, args.max_pieces, using, root=out_root, **flags)
        cands = plan.candidates
    else:
        cands = candidates(inventory, n, args.max_pieces, using, **flags)
    if earlier.left_out:
        print(f"left out {earlier.left_out} pick(s) an earlier run already handed out; "
              f"{len(cands)} of {n} candidates picked", file=sys.stderr)
    if args.dry_run:
        print_dry_run(cands, plan)
        return 0
    if not cands:
        print("no route left to play: an earlier run handed out every pick"
              if earlier.left_out else "no VALID route in this palette", file=sys.stderr)
        return EXIT_SHORT
    if upload is None:
        from traxgen.uploader import upload_course_with_retry

        def upload(data: bytes) -> str:
            return upload_course_with_retry(data)[0]

    out = args.out or out_root / time.strftime("%Y%m%d-%H%M%S")
    rows, grader = play_and_judge(cands, out, upload=upload,
                                  play_all=play_all or play_in_one_boot,
                                  controls=not args.no_controls)
    failed = str(grader["grader"]).startswith("failed")
    # These are the hand-outs, and their codes are the file's top-level `delivered` list
    # below. It is not the rows whose own `delivered` flag is true: those qualified, and
    # `hand_out` cut them at `--count`. Readers count hand-outs from this list (s59-t75).
    delivered = [] if failed else hand_out(rows, args.count)
    (out / "deliver.json").write_text(json.dumps(
        {"palette": inventory.name, "count": args.count, **grader, "rows": rows,
         "delivered": [r["code"] for r in delivered],
         "unverified": [r["code"] for r in delivered
                        if r.get("label") == FinishLabel.UNVERIFIED_VALID.value],
         **{m: [r["code"] for r in delivered if r.get(m)] for m in MARKS}},
        indent=2) + "\n")
    for r in rows:
        print(f"{r['name']} {r['code']}: {r.get('label')} ({r.get('label_reason')}); "
              f"verdict {r['verdict']} ({r['source']}); burst {r.get('burst')}",
              file=sys.stderr)
    print(f"manifest: {out / 'deliver.json'}", file=sys.stderr)
    print(f"grader: {grader['grader']}", file=sys.stderr)
    if failed:
        print("delivered nothing: the grader failed its own check", file=sys.stderr)
        return EXIT_GRADER_FAILED
    print(f"delivered {len(delivered)} of {args.count} wanted ({len(rows)} played)",
          file=sys.stderr)
    for r in delivered:
        marks = marks_of(r)
        unverified = r.get("label") == FinishLabel.UNVERIFIED_VALID.value
        tail = f" {r['label']}{mark_words(marks)}" if unverified or marks else ""
        print(f"{r['code']}{tail}")
    return 0 if len(delivered) >= args.count else EXIT_SHORT


if __name__ == "__main__":
    raise SystemExit(main())
