"""Prototype: does the goal rail's own rotation separate a climb from a stopped-at-the-foot
miss? (s54-t7, runner "sonnet".)

Path: traxgen/scripts/eval_goal_rail_sonnet.py

s54-t6 found a false finish: `trail.judge_trail` reads a GOAL_RAIL goal by distance from
the cell's screen centre alone (`IN_GOAL_PX`), and a marble that stops against the foot of
a wrongly-turned rail can land inside that radius -- `NEJM79WSO7` does, at 11.2 px, while
the app's own finish burst saw nothing. This script does **not** touch `traxgen/trail.py`;
it reuses its trail-end extraction (`trail.read`) unchanged and prototypes a replacement
**decision** for GOAL_RAIL ends only. GOAL_BASIN keeps today's distance rule exactly.

The rule: `graph.goal_rotation_for` says which world direction a goal rail at a given
rotation catches from, so a rail's own screen pixels in `before.png` should be elongated
along that same world direction (the marble climbs away from where it entered). The rule
masks the rail's green plastic in a window around the goal cell, projects that mask onto
the screen vector for the catching direction, and calls a trail end a finish only once it
sits in the **far half** of that projected span -- past the mid-point, not at the foot.

    uv run python -m scripts.eval_goal_rail_sonnet [<dataset.json>]

Default dataset path is the one s54-t7's builder produced this session. The colour test
(`_is_rail_green`) is calibrated by eye against five non-miss frames (`CM6U8242HX`,
`5O3ZSS2LTE`, `K755C9FBKM`, `NXRDV4EKOK`, `X6XXWZV7FS`) -- never against `NEJM79WSO7`.
The decision threshold is **fit programmatically** from the dataset's own finish-labelled
GOAL_RAIL ends, restricted to courses with exactly one launch pad and one goal (so no
near-pad trail-attribution ambiguity, D052/#52-t4-style, can be hiding in the fit set);
the threshold is the minimum far-half fraction seen among those, printed at the top of the
table. `NEJM79WSO7` and `WLTPUBTGFJ` are never part of that fit set -- the first is this
session's miss, and the second (not present in this dataset) is s54-t7's other named miss.

**Finding, read from the table below (see Close):** on this dataset, every value this rule
produces for a GOAL_RAIL end agrees with `trail.read`'s existing `IN_GOAL_PX` distance
rule, `NEJM79WSO7` included. The within-rotation gap that first looked promising (this
course's own rotation-1 projection sits noticeably below three other rotation-1 finishes)
is real but too small to survive once the fit also has to keep the rotation-4 and
rotation-2 finishes elsewhere in the dataset, which sit close to the same fraction. So this
prototype is evidence *against* trusting the rail's rotation alone to settle D117's open
question -- not a working fix.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image

from traxgen.graph import goal_rotation_for
from traxgen.hex import HexVector
from traxgen.ring_board import screen_position
from traxgen.trail import Cell, TrailEnd
from traxgen.trail import read as trail_read

DEFAULT_DATASET = Path(
    "/private/tmp/claude-501/-Users-colbykauk-Claude-Projects-traxgen/"
    "805b8b99-10e4-4606-adde-219501ed26a0/scratchpad/s54t7/dataset.json"
)

# Window, centred on the goal cell's screen position, searched for the rail's own green
# plastic. Wide enough to hold the whole piece (observed footprints span roughly 65-95 px
# end to end on CM6U8242HX, 5O3ZSS2LTE, K755C9FBKM, NXRDV4EKOK, X6XXWZV7FS) without
# reaching into a neighbouring cell's decorative rim (one cell is ~62-92 px away,
# depending on screen direction).
FOOTPRINT_WINDOW_PX = 45


def _is_rail_green(r: int, g: int, b: int) -> bool:
    """A GOAL_RAIL's plastic, as sampled on the five non-miss frames named in the module
    docstring: green channel both well above red (the grey/white baseplate and its
    decorative rim have r ~ g) and well above blue (the rail's teal/blue accent stripe has
    b > g), and bright enough to exclude the muted olive rim colour."""
    return g > r + 15 and g > b + 40 and g > 140


@dataclass(frozen=True, slots=True)
class Footprint:
    """The rail's masked pixels in `before.png`, projected onto `axis` (unit vector, screen
    px), relative to the goal cell's own screen centre."""

    min_proj: float
    max_proj: float
    axis: tuple[float, float]
    centre: tuple[float, float]

    def fraction(self, point: tuple[float, float]) -> float | None:
        """Where `point` falls along the footprint's own span: 0 at the near (entry) edge,
        1 at the far (climbed) edge. None if the footprint had no extent to divide by."""
        span = self.max_proj - self.min_proj
        if span <= 0:
            return None
        dx, dy = point[0] - self.centre[0], point[1] - self.centre[1]
        proj = dx * self.axis[0] + dy * self.axis[1]
        return (proj - self.min_proj) / span


def _catching_direction(rotation: int) -> int:
    """The world direction a GOAL_RAIL at `rotation` catches from (`graph.goal_rotation_for`
    run backwards): the marble's line of travel continues past the cell centre in this same
    direction once it climbs, which is the rail's own long axis on screen."""
    return next(d for d in range(6) if goal_rotation_for(d) == rotation)


def rail_footprint(before: Image.Image, goal_cell: Cell, rotation: int) -> Footprint | None:
    """The goal rail's green footprint around `goal_cell`, or None if none was found."""
    gy, gx = goal_cell
    centre = screen_position(HexVector(y=gy, x=gx))
    direction = _catching_direction(rotation)
    far = screen_position(HexVector(y=gy, x=gx).neighbor(direction))
    ax, ay = far[0] - centre[0], far[1] - centre[1]
    mag = (ax * ax + ay * ay) ** 0.5
    axis = (ax / mag, ay / mag)

    px = before.load()
    w, h = before.size
    projections: list[float] = []
    cx, cy = int(centre[0]), int(centre[1])
    for dy in range(-FOOTPRINT_WINDOW_PX, FOOTPRINT_WINDOW_PX + 1):
        yy = cy + dy
        if not 0 <= yy < h:
            continue
        for dx in range(-FOOTPRINT_WINDOW_PX, FOOTPRINT_WINDOW_PX + 1):
            xx = cx + dx
            if not 0 <= xx < w:
                continue
            r, g, b = px[xx, yy][:3]
            if _is_rail_green(r, g, b):
                projections.append(dx * axis[0] + dy * axis[1])
    if not projections:
        return None
    return Footprint(min(projections), max(projections), axis, centre)


@dataclass(frozen=True, slots=True)
class GoalInfo:
    kind: str
    rotation: int


def _goal_lookup(entry: dict[str, Any]) -> dict[Cell, GoalInfo]:
    return {
        (g["cell"][0], g["cell"][1]): GoalInfo(g["kind"], g["rotation"]) for g in entry["goals"]
    }


def _pad_name(cell: Cell) -> str:
    return f"{cell[0]},{cell[1]}"


def _end_in_goal_rail(
    before: Image.Image, end: TrailEnd, rotation: int, threshold: float
) -> tuple[bool, str]:
    """The new rule's verdict for one GOAL_RAIL end, and the numbers it used."""
    assert end.end is not None and end.goal is not None
    fp = rail_footprint(before, end.goal, rotation)
    if fp is None:
        # No rail pixels found (e.g. the goal is off-screen or occluded) -- fall back to
        # today's distance rule rather than guessing.
        return end.in_goal, f"no footprint, fell back to distance {end.distance_px}px"
    frac = fp.fraction((float(end.end[0]), float(end.end[1])))
    if frac is None:
        return end.in_goal, "zero-span footprint, fell back to distance"
    return frac >= threshold, f"frac={frac:.3f} (threshold {threshold:.3f})"


def _fit_threshold(
    dataset: list[dict[str, Any]],
) -> tuple[float, list[str]]:
    """The far-half fraction threshold, fit on GOAL_RAIL ends from finish-labelled pads on
    courses with exactly one launch pad and one goal -- the only entries where a trail end's
    pad/goal attribution cannot be ambiguous (D052-family near-pad contamination needs a
    second pad or a second goal to confuse). `NEJM79WSO7` is never in this set: it is the
    course under test, not a finish."""
    fracs: list[float] = []
    sources: list[str] = []
    for entry in dataset:
        if len(entry.get("starters", [])) != 1 or len(entry.get("goals", [])) != 1:
            continue
        goal = entry["goals"][0]
        if goal["kind"] != "GOAL_RAIL":
            continue
        truths = {tuple(p["pad"]): p["truth"] for p in entry["pads"]}
        before = Image.open(entry["before"]).convert("RGB")
        last = Image.open(entry["last"]).convert("RGB")
        pads = [(_pad_name((s["cell"][0], s["cell"][1])), (s["cell"][0], s["cell"][1]))
                for s in entry["starters"]]
        goals = [(goal["cell"][0], goal["cell"][1])]
        for end in trail_read(before, last, pads, goals):
            if end.end is None or end.goal is None:
                continue
            pad_cell = next(c for name, c in pads if name == end.pad)
            if truths.get(pad_cell) != "finished":
                continue
            fp = rail_footprint(before, end.goal, goal["rotation"])
            if fp is None:
                continue
            frac = fp.fraction((float(end.end[0]), float(end.end[1])))
            if frac is None:
                continue
            fracs.append(frac)
            sources.append(f"{entry['code']} pad {end.pad}")
    if not fracs:
        raise ValueError("no single-pad/single-goal finishing GOAL_RAIL end to fit on")
    floor = min(fracs)
    return floor, [s for s, f in zip(sources, fracs, strict=True) if f == floor]


def evaluate(dataset_path: Path) -> None:
    dataset = json.loads(dataset_path.read_text())
    threshold, floor_sources = _fit_threshold(dataset)
    print(
        f"threshold (far-half fraction) = {threshold:.3f}, fit on "
        f"{', '.join(floor_sources)} (single-pad/single-goal finishes only)\n"
    )

    rows: list[tuple[str, str, str, str, str, str, str]] = []
    counts = {"tp": 0, "fn": 0, "fp": 0, "tn": 0, "unreadable": 0}

    for entry in dataset:
        code = entry["code"]
        goals = _goal_lookup(entry)
        before = Image.open(entry["before"]).convert("RGB")
        last = Image.open(entry["last"]).convert("RGB")
        pads = [(_pad_name((s["cell"][0], s["cell"][1])), (s["cell"][0], s["cell"][1]))
                for s in entry["starters"]]
        goal_cells = list(goals.keys())
        ends_by_pad: dict[Cell, list[TrailEnd]] = {}
        for end in trail_read(before, last, pads, goal_cells):
            pad_cell = next(c for name, c in pads if name == end.pad)
            ends_by_pad.setdefault(pad_cell, []).append(end)

        current = entry["current"]["pads"]
        for p in entry["pads"]:
            pad_cell = (p["pad"][0], p["pad"][1])
            truth = p["truth"]
            pad_key = _pad_name(pad_cell)
            cur_pad = current.get(pad_key, {})
            cur_verdict = (
                "unreadable" if cur_pad.get("in_goal") is None
                else ("finished" if cur_pad.get("in_goal") else "missed")
            )

            ends = ends_by_pad.get(pad_cell, [])
            real_ends = [e for e in ends if e.end is not None]
            if not real_ends:
                my_verdict = "unreadable"
                numbers = "no trail found"
            else:
                verdicts: list[bool] = []
                number_bits: list[str] = []
                for end in real_ends:
                    assert end.goal is not None
                    info = goals.get(end.goal)
                    if info is None:
                        verdicts.append(end.in_goal)
                        number_bits.append(f"unknown goal kind, distance {end.distance_px}px")
                        continue
                    if info.kind == "GOAL_BASIN":
                        verdicts.append(end.in_goal)
                        number_bits.append(f"GOAL_BASIN distance {end.distance_px}px")
                    else:
                        in_goal, why = _end_in_goal_rail(before, end, info.rotation, threshold)
                        verdicts.append(in_goal)
                        number_bits.append(why)
                my_verdict = "finished" if all(verdicts) else "missed"
                numbers = "; ".join(number_bits)

            if my_verdict == "unreadable":
                counts["unreadable"] += 1
            elif truth == "finished" and my_verdict == "finished":
                counts["tp"] += 1
            elif truth == "finished" and my_verdict == "missed":
                counts["fn"] += 1
            elif truth == "missed" and my_verdict == "finished":
                counts["fp"] += 1
            elif truth == "missed" and my_verdict == "missed":
                counts["tn"] += 1

            source = p["source"]
            rows.append((
                code, pad_key, truth,
                source[:50] + ("..." if len(source) > 50 else ""),
                cur_verdict, my_verdict, numbers,
            ))

    header = ("code", "pad", "truth", "source", "current", "mine", "numbers")
    widths = [12, 8, 9, 53, 11, 11, 0]
    print("  ".join(h.ljust(w) if w else h for h, w in zip(header, widths, strict=True)))
    for row in rows:
        print("  ".join(c.ljust(w) if w else c for c, w in zip(row, widths, strict=True)))

    print()
    print(
        f"confusion (finished=positive): tp={counts['tp']} fn={counts['fn']} "
        f"fp={counts['fp']} tn={counts['tn']} unreadable={counts['unreadable']}"
    )


def main(argv: list[str]) -> int:
    dataset_path = Path(argv[0]) if argv else DEFAULT_DATASET
    evaluate(dataset_path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
