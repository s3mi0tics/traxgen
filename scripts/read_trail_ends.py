"""Where each marble's trail ends, read from the frame before play and the last frame (s52-t4).

The reading itself lives in `traxgen/trail.py` since s53-t7, where `render_course`
uses it to decide the finish; this is the command line over saved frames.

Path: traxgen/scripts/read_trail_ends.py

Plan item 24 (b): a second finish reading beside the sparkle count, for runs
whose frames were too far apart to catch the burst (s52-t2). Standard square
only: cells reach the screen through `ring_board.screen_position` (D100).

    uv run python -m scripts.read_trail_ends <frames dir> <manifest.json> [<key>]

The manifest is any `screenshots/ring_board/*.json` this project writes: tiles
as [kind, [y, x], rotation], under `tests`, `rings`, or the named key. A ring's
goals are goal rails; a GOAL_BASIN is read where it is drawn (`trail.piece_point`).
"""

from __future__ import annotations

import glob
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image

from traxgen.trail import Cell, read


def _layout(
    manifest: Any, key: str | None
) -> tuple[list[tuple[str, Cell]], list[Cell], list[Cell]]:
    """The manifest's launch pads, goals, and the goals that are GOAL_BASINs."""
    node = manifest[key] if key else manifest
    if "rings" in node:
        pads = [(f"rot{r['rotation']}", tuple(r["starter"])) for r in node["rings"]]
        goals = [tuple(g) for r in node["rings"] for g in r["goals"].values()]
        return pads, goals, []  # type: ignore[return-value]
    single = [{"name": key or "course", "tiles": node.get("tiles", [])}]
    groups = node.get("tests", single)
    pads = [(t["name"], tuple(c)) for t in groups for k, c, _ in t["tiles"] if k == "STARTER"]
    goals = [tuple(c) for t in groups for k, c, _ in t["tiles"]
             if k in ("GOAL_RAIL", "GOAL_BASIN")]
    basins = [tuple(c) for t in groups for k, c, _ in t["tiles"] if k == "GOAL_BASIN"]
    return pads, goals, basins  # type: ignore[return-value]


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print(__doc__)
        return 2
    frames, manifest = Path(argv[0]), json.loads(Path(argv[1]).read_text())
    pads, goals, basins = _layout(manifest, argv[2] if len(argv) == 3 else None)
    after = sorted(glob.glob(str(frames / "after_*.png")))
    if not after:
        print(f"no after_*.png in {frames}")
        return 2
    for t in read(
        Image.open(frames / "before.png"), Image.open(after[-1]), pads, goals, basins=basins
    ):
        where = (
            "no trail" if t.end is None else f"end {t.end} -> goal {t.goal} at {t.distance_px} px"
        )
        verdict = "" if t.end is None else ("  IN GOAL" if t.in_goal else "  not in goal")
        print(f"{t.pad:12s} {where} ({t.pixels} px){verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
