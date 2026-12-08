# Path: traxgen/scripts/probe_spiral_height.py
"""A SPIRAL 6 small stackers above its CATCH, at two level heights, with 7-above controls (s58-t17).

    uv run python -m scripts.probe_spiral_height             # build and write, no upload
    uv run python -m scripts.probe_spiral_height --upload    # also upload each course
    uv run python -m scripts.probe_spiral_height --judge     # read each course's newest run

23 app-saved courses stop the checker at a SPIRAL 6 above its CATCH (s58-t10). s55
measured a drop piece 7 above its CATCH only: a level at layer_height 2.16 (6 small
stackers; its tiles stand at 7, D128) over a CATCH on the baseplate (D125). The
corpus' gap of 6 is a CATCH raised on small stackers under a level: commonest a level
at 2.52 over a CATCH 2 up, then a level at 2.16 over a CATCH 1 up.

Each case is one course, from `height_pieces`' measured `spiral_side2_adjacent`: a
STARTER on the level beside a SPIRAL it enters by side 2, a CATCH below the SPIRAL,
and a GOAL_BASIN beside the CATCH on its way out, at the CATCH's height. One change:
the SPIRAL stands at the level's NW corner, not its E one, so the goal is in clear
view (at the E corner the trail reader finds it drawn under the level). One test per
course, because the trail reader reads a level course with one pad and one goal.

- `gap7_level6`: the measured case, moved to the NW corner. Control.
- `gap6_level6`: the CATCH and its basin 1 up. The one-term change.
- `gap7_level7`: a level at 2.52, the CATCH and basin 1 up. Control for the next one;
  the checker already calls it VALID, unplayed.
- `gap6_level7`: a level at 2.52, the CATCH and basin 2 up. The corpus' commonest form.

Declared before any run, per course, in the manifest's `holds` and `fails`:

- The rule holds (the SPIRAL drops its marble into a CATCH 6 below, as into one 7
  below): the trail out of the CATCH ends in the GOAL_BASIN. The checker, with
  LEVEL_DROP_GAP read as 6, calls the gap-6 courses VALID.
- It fails: no trail leaves the CATCH. The pad's trail stops at the SPIRAL's cell,
  which is the CATCH's cell, and nothing reaches the GOAL_BASIN.

The two differ in one named cell: the GOAL_BASIN's (`differs_at`).

Output: screenshots/spiral_height/<case>.course and cases.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass, replace
from pathlib import Path

from scripts.height_pieces import LEVEL_ID, NW, Test, build, off, rot_for, starter_rot
from traxgen.android import DEFAULT_SCREENSHOT_DIR, placement_of
from traxgen.domain import Course
from traxgen.heights import LEVEL_RAISE, SMALL_HEIGHT
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.route_search import basin_rotation
from traxgen.serializer import serialize_course
from traxgen.track_graph import check_course
from traxgen.types import TileKind as K
from traxgen.validator import validate

OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "spiral_height"

CORNER = NW
PAD = off(CORNER)                    # on the level, between its centre and the corner
SPIRAL = off(CORNER, CORNER)         # the level's NW corner; the CATCH is below it
GOAL = off(CORNER, CORNER, CORNER)   # off the level, on the CATCH's way out


@dataclass(frozen=True)
class Case:
    """One course: the level's layer at `level_small`, the CATCH and basin `catch_small` up."""

    name: str
    level_small: int
    catch_small: int
    declared: str

    @property
    def gap(self) -> int:
        """How far the SPIRAL stands above its CATCH, in small stackers (D128)."""
        return self.level_small + LEVEL_RAISE - self.catch_small


CASES: tuple[Case, ...] = (
    Case("gap7_level6", 6, 0, "finished"),
    Case("gap6_level6", 6, 1, "any"),
    Case("gap7_level7", 7, 1, "finished"),
    Case("gap6_level7", 7, 2, "any"),
)


def spec_of(case: Case) -> Test:
    feed = (CORNER + 3) % 6  # the side of the SPIRAL the marble comes in by, in world terms
    base = ((K.CATCH, SPIRAL, rot_for(2, CORNER), case.catch_small),
            (K.GOAL_BASIN, GOAL, basin_rotation(CORNER), case.catch_small))
    level = ((K.STARTER, PAD, starter_rot(CORNER)), (K.SPIRAL, SPIRAL, rot_for(2, feed)))
    return Test(case.name, base, level, rule=f"SPIRAL {case.gap} above its CATCH",
                declared=case.declared)


def build_case(case: Case) -> tuple[HexVector, Course]:
    """The course, its level at `level_small` (`height_pieces.build` puts it at 6)."""
    centre, course = build(spec_of(case))
    layers = tuple(
        replace(layer, layer_height=case.level_small * SMALL_HEIGHT)
        if layer.layer_id == LEVEL_ID else layer
        for layer in course.layer_construction_data
    )
    return centre, replace(course, layer_construction_data=layers)


def readings(case: Case, centre: HexVector) -> dict[str, object]:
    """The case's cells and its two declared readings, in world cells."""

    def at(o: tuple[int, int]) -> list[int]:
        cell = centre + HexVector(*o)
        return [cell.y, cell.x]

    p, s, g = at(PAD), at(SPIRAL), at(GOAL)
    return {
        "pad": p, "spiral": s, "catch": s, "goal": g, "differs_at": g,
        "holds": f"the trail out of the CATCH at {s} ends in the GOAL_BASIN at {g}",
        "fails": (f"no trail leaves the CATCH at {s}: the trail from pad {p} stops at the "
                  f"SPIRAL in that cell, and nothing ends in the GOAL_BASIN at {g} (a pale play "
                  "button, the app refusing the stack, is this reading too)"),
    }


def errors(course: Course) -> list[str]:
    return [f"{v.rule.name}: {v.message}" for v in validate(course, PRO_VERTICAL_STARTER_SET)
            if v.severity.name == "ERROR"]


def judge(rows: list[dict[str, object]], out_dir: Path, frames_root: Path) -> list[str]:
    """One line per course: the trail's verdict, the burst, and which reading it is."""
    from scripts.probe_trail_cases import newest_run
    from traxgen.parser import parse_course
    from traxgen.trail import read_run

    out = []
    for row in rows:
        code = row.get("code")
        data = (out_dir / str(row["file"])).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            out.append(f"{row['name']}: course file does not match the manifest")
            continue
        run = newest_run(frames_root / str(code)) if code else None
        meta = json.loads((run / "frames.json").read_text()) if run else {}
        if run is None or "error" in meta or not meta.get("frames"):
            out.append(f"{row['name']} {code}: no run ({meta.get('error', 'no frames')})")
            continue
        frames = [(run / f"after_{i:02d}.png").read_bytes() for i in range(int(meta["frames"]))]
        trail = read_run((run / "before.png").read_bytes(), frames, parse_course(data))
        reading = {True: "holds", False: "fails", None: "unread"}[trail.finished]
        out.append(f"{row['name']} {code} [{run.name}]: placement {placement_of(meta)}; trail "
                   f"{trail.reason}; burst {meta.get('finish')} ({meta.get('finish_sparkles')} "
                   f"sparkles); reads as: rule {reading}; declared {row['declared']}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--upload", action="store_true")
    parser.add_argument("--judge", action="store_true")
    args = parser.parse_args(argv)
    manifest = OUT_DIR / "cases.json"
    if args.judge:
        for text in judge(json.loads(manifest.read_text()), OUT_DIR,
                          Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"):
            print(text)
        return 0
    known = {r["sha256"]: r["code"] for r in (json.loads(manifest.read_text())
             if manifest.exists() else []) if r.get("code")}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for case in CASES:
        centre, course = build_case(case)
        data = serialize_course(course)
        sha = hashlib.sha256(data).hexdigest()
        verdict = check_course(course)
        row: dict[str, object] = {
            "name": case.name, "file": f"{case.name}.course", "sha256": sha,
            "level_small": case.level_small, "catch_small": case.catch_small, "gap": case.gap,
            "declared": case.declared, **readings(case, centre),
            "checker": f"{verdict.status.name} ({verdict.reason})", "errors": errors(course),
        }
        if sha in known:
            row["code"] = known[sha]
        elif args.upload and not row["errors"]:
            from traxgen.uploader import upload_course_with_retry

            row["code"], _attempts = upload_course_with_retry(data)
        (OUT_DIR / str(row["file"])).write_bytes(data)
        rows.append(row)
        print(f"{case.name}: {len(data)} B sha256 {sha[:12]} checker {row['checker']} "
              f"errors {row['errors'] or 'none'} {row.get('code', '')}")
    manifest.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"manifest: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
