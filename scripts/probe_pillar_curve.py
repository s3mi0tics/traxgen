# scripts/probe_pillar_curve.py
"""A CURVE on a level cell above a pillar, and a control above none (s59-t8, call 6).

    uv run python -m scripts.probe_pillar_curve             # build and check, no upload
    uv run python -m scripts.probe_pillar_curve --upload    # upload each course with no code yet
    uv run python -m scripts.probe_pillar_curve --judge     # read each course's newest run

The checker refuses any piece on a level cell above a pillar: s55-t37's board, a DROP
there, was drawn empty. App-saved courses put a CURVE there often (s58-t10: 2,045 of
8,753 level tiles), and Colby's call 6 (s59) waits for one render of it.

Two courses, one test each, on `height_pieces`' level (a LARGE_LAYER at 6 small
stackers, its tiles at 7, on pillars at its NE, W and SE corners). Each is a STARTER
on the level, a CURVE on a level corner and a GOAL_BASIN on the level beside it:

- `pillar_curve`: the CURVE on the SE corner, a pillar's top cell.
- `level_curve`: the same route turned one corner on, the CURVE on the SW corner,
  above no pillar. The control: no render has played a CURVE on a level at all, so a
  miss on both courses is the level, not the pillar.

Declared before any run, for both: finished, the trail ending in the GOAL_BASIN.

The share codes are pinned in `CASES` rather than in a manifest under screenshots/,
so the judge reads the same courses from any checkout of the repo.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass, replace
from pathlib import Path

from scripts.height_pieces import SE, SW, Off, Test, build, off, starter_rot
from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.domain import Course
from traxgen.graph import PlacedTile, placed_tiles
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.route_search import MIDDLE_TRACKS, _steps, basin_rotation
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackVerdict, check_course
from traxgen.types import TileKind as K
from traxgen.validator import validate

FRAMES_ROOT = Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"


@dataclass(frozen=True)
class Case:
    """One course: the route around level corner `corner` (a direction), its bytes and code."""

    name: str
    corner: int
    sha256: str
    code: str | None
    declared: str = "finished"


# SE and SW, because the route then runs down the screen, away from the raised pad
# (on the NE corner it would run up the screen, behind it). Both courses put the level
# at the same centre, (-3, 2). Uploaded 2026-12-17 (s59-t8).
CASES: tuple[Case, ...] = (
    Case("pillar_curve", SE,
         "24b80ed7cde6da3092350de60a05bda5e81da1800a4557cc7872c58720722f17", "VL4BDE5IV2"),
    Case("level_curve", SW,
         "64eabc08db8e69c6456d40c8e8f223f6e607dce8ba1de8232324849c474706ad", "4AZJZQAS4C"),
)


def route(corner: int) -> tuple[Off, Off, Off]:
    """The launch pad, CURVE and GOAL_BASIN cells, level-local: the CURVE on the corner,
    the pad and the basin on the corner's two neighbours along the level's edge."""
    return off(corner, (corner + 1) % 6), off(corner, corner), off(corner, (corner - 1) % 6)


def spec_of(case: Case) -> Test:
    pad, curve, goal = route(case.corner)
    into = HexVector(*pad).direction_to(HexVector(*curve))
    out = HexVector(*curve).direction_to(HexVector(*goal))
    assert into is not None and out is not None
    rotation = next(r for r, leave in _steps(MIDDLE_TRACKS[K.CURVE], into) if leave == out)
    level = ((K.STARTER, pad, starter_rot(into)), (K.CURVE, curve, rotation),
             (K.GOAL_BASIN, goal, basin_rotation(out)))
    return Test(case.name, (), level, rule="CURVE on a level corner", declared=case.declared)


def build_case(case: Case) -> Course:
    course: Course = build(spec_of(case))[1]  # `height_pieces.build` is unannotated
    return course


def on_pillar_tops(course: Course) -> list[PlacedTile]:
    """The tiles standing on a level cell above a pillar."""
    tops = {(p.upper_layer_id, p.upper_cell_local_position)
            for p in course.pillar_construction_data}
    return [t for t in placed_tiles(course) if (t.layer_id, t.local_pos) in tops]


def check_with_curve_tops(course: Course) -> TrackVerdict:
    """`check_course` with a CURVE on a pillar's top cell allowed: the pillars under a
    CURVE are left out of the check, so any other piece on a pillar top is still
    refused. The walk reads pillars nowhere else."""
    curves = {(t.layer_id, t.local_pos) for t in on_pillar_tops(course) if t.kind is K.CURVE}
    pillars = tuple(p for p in course.pillar_construction_data
                    if (p.upper_layer_id, p.upper_cell_local_position) not in curves)
    return check_course(replace(course, pillar_construction_data=pillars))


def errors(course: Course) -> list[str]:
    return [f"{v.rule.name}: {v.message}" for v in validate(course, PRO_VERTICAL_STARTER_SET)
            if v.severity.name == "ERROR"]


def judge(frames_root: Path) -> list[str]:
    """One line per course: the trail's verdict on its newest run, the burst, the declared."""
    from scripts.probe_trail_cases import newest_run
    from traxgen.parser import parse_course
    from traxgen.trail import read_run

    out = []
    for case in CASES:
        data = serialize_course(build_case(case))
        if hashlib.sha256(data).hexdigest() != case.sha256:
            out.append(f"{case.name}: the course no longer builds to its pinned sha256")
            continue
        run = newest_run(frames_root / case.code) if case.code else None
        meta = json.loads((run / "frames.json").read_text()) if run else {}
        if run is None or "error" in meta or not meta.get("frames"):
            out.append(f"{case.name} {case.code}: no run ({meta.get('error', 'no frames')})")
            continue
        frames = [(run / f"after_{i:02d}.png").read_bytes() for i in range(int(meta["frames"]))]
        trail = read_run((run / "before.png").read_bytes(), frames, parse_course(data))
        reading = {True: "finished", False: "not finished", None: "unread"}[trail.finished]
        out.append(f"{case.name} {case.code} [{run.name}]: placement {placement_of(meta)}; "
                   f"trail {trail.reason}; burst {meta.get('finish')} "
                   f"({meta.get('finish_sparkles')} sparkles); reads as: {reading}; "
                   f"declared {case.declared}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true")
    parser.add_argument("--judge", action="store_true")
    args = parser.parse_args(argv)
    if args.judge:
        for line in judge(FRAMES_ROOT):
            print(line)
        return 0
    for case in CASES:
        course = build_case(case)
        data = serialize_course(course)
        sha = hashlib.sha256(data).hexdigest()
        allowed = check_with_curve_tops(course)
        code = case.code
        if args.upload and code is None:
            if sha != case.sha256 or errors(course) or allowed.status.name != "VALID":
                print(f"{case.name}: not uploaded (pin its sha256, and it must validate and "
                      "read VALID first)")
            else:
                from traxgen.uploader import upload_course_with_retry

                code, _attempts = upload_course_with_retry(data)
        tops = [t.kind.name for t in on_pillar_tops(course)]
        print(f"{case.name}: {len(data)} B sha256 {sha} (pinned: {sha == case.sha256}); "
              f"on pillar tops {tops or 'none'}; checker {check_course(course).status.name}; "
              f"with CURVE tops allowed {allowed.status.name} ({allowed.reason}); "
              f"errors {errors(course) or 'none'}; code {code}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
