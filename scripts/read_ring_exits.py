"""Read a goal-less ring board: which side did each ring's marble leave its piece by? (s55-t21)

    uv run python -m scripts.read_ring_exits THREEWAY
    uv run python -m scripts.read_ring_exits CURVE --frames screenshots/finish_frames/5H5NQ7HT7D

A ring is one piece at one rotation with its launch pad on the piece's SE side
(`ring_board.STARTER_SIDE`), so the marble enters every ring by world side 5,
piece side (5 - rotation) % 6 (D097). On a goal-less board nothing catches it, so its
trail runs out of the piece and away. Around the piece's screen point (the
fixed standard-square map, D100), each of the six sides points one screen
direction. The side holding the most new trail pixels in an annulus around the
piece, the pad's own side left out, is the side the marble left by.

Readings: an exit side; `held` when trail reaches the piece and none leaves it;
`no marble` when no trail is near the pad, since the app loads a marble only
where the pad has a valid connection (s44). Checked against the CURVE and CROSS
boards, whose tracks are measured (D097, D099), before it is trusted.

Reads screenshots/ring_board/<KIND>-nogoals.json and the newest run of its code
under screenshots/finish_frames/.

Path: traxgen/scripts/read_ring_exits.py
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image

from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.hex import HEX_DIRECTIONS, HexVector
from traxgen.ring_board import STARTER_SIDE, screen_position
from traxgen.trail import trail_mask

RING_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "ring_board"
FRAME_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"
INNER_PX = 35.0  # past the piece's own body
OUTER_PX = 110.0  # inside the next cell out, short of the next ring (4 cells away)
MIN_PIXELS = 60  # trail pixels that count as a trail, on a side or beside the pad
ENTERED = STARTER_SIDE


def side_vectors(centre: HexVector) -> list[tuple[float, float]]:
    """Unit screen vectors from the piece towards each of its six sides."""
    cx, cy = screen_position(centre)
    out = []
    for dy, dx in HEX_DIRECTIONS:
        x, y = screen_position(HexVector(y=centre.y + dy, x=centre.x + dx))
        n = math.hypot(x - cx, y - cy)
        out.append(((x - cx) / n, (y - cy) / n))
    return out


def read_ring(trail: set[tuple[int, int]], centre: HexVector) -> str:
    """The exit side of one ring, `held`, or `no marble`."""
    cx, cy = screen_position(centre)
    units = side_vectors(centre)
    counts = [0] * 6
    for x, y in trail:
        d = math.dist((x, y), (cx, cy))
        if not INNER_PX <= d <= OUTER_PX:
            continue
        side = max(range(6), key=lambda s: ((x - cx) * units[s][0] + (y - cy) * units[s][1]) / d)
        counts[side] += 1
    # No trail anywhere around the piece: no marble loaded. Read at the piece, not
    # at the pad, whose raised top hides the trail's start and near which a
    # neighbouring ring's trail can pass.
    if sum(counts) < MIN_PIXELS:
        return "no marble"
    counts[STARTER_SIDE] = 0
    best = max(range(6), key=lambda s: counts[s])
    return str(best) if counts[best] >= MIN_PIXELS else "held"


def newest(code: str) -> Path:
    from scripts.probe_trail_cases import newest_run

    run = newest_run(FRAME_DIR / code)
    if run is None:
        raise FileNotFoundError(f"no saved run for {code}")
    return run


def read_board(kind: str, frames: Path | None = None) -> list[dict[str, object]]:
    manifest = json.loads((RING_DIR / f"{kind}-nogoals.json").read_text())
    run = frames or newest(str(manifest["code"]))
    n = json.loads((run / "frames.json").read_text())["frames"]
    mask = trail_mask(Image.open(run / "before.png"), Image.open(run / f"after_{n - 1:02d}.png"))
    w = mask.width
    trail = {(i % w, i // w) for i, v in enumerate(mask.tobytes()) if v}
    rows = []
    for ring in manifest["rings"]:
        centre = HexVector(*ring["centre"])
        exit_ = read_ring(trail, centre)
        rotation = int(ring["rotation"])
        rows.append({
            "rotation": rotation,
            "entered_piece_side": (ENTERED - rotation) % 6,
            "exit_world": exit_,
            "exit_piece_side": (int(exit_) - rotation) % 6 if exit_.isdigit() else exit_,
        })
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("kind")
    parser.add_argument("--frames", type=Path, default=None)
    args = parser.parse_args(argv)
    for row in read_board(args.kind, args.frames):
        print(f"rotation {row['rotation']}: enters piece side {row['entered_piece_side']}, "
              f"leaves world {row['exit_world']} = piece side {row['exit_piece_side']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
