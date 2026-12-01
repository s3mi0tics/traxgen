"""A palette in, share codes whose marble finished in the app out (s55-t7).

    uv run python -m scripts.deliver                                   # 3 codes from Colby's set
    uv run python -m scripts.deliver --count 5 --candidates 8 --max-pieces 4
    uv run python -m scripts.deliver --pieces STARTER=1,GOAL_RAIL=1,CURVE=6,CROSS=2

The user story (vision.md) end to end:

1. search the standard square for routes the graph checker calls VALID within the
   palette, clear of the toolbar, and pick `--candidates` of them spread across the
   longest ones rather than the first few, which share a launch pad;
2. validate each strictly, write it, upload it;
3. play them all in one emulator boot (`probe_finish_frames`' load, watch and
   cleanup, frames kept), two tries per course;
4. judge each run by where its trail ends, read with its own course file
   (`trail.judge_trail`), the burst beside it (`trail.decide_finish`);
5. hand out the codes that finished **by trail**, at most `--count`. A burst guess,
   an unread trail or a failed load is never handed out. A level course (a drop
   piece over a CATCH) is read by trail too since s55-t40, and handed out on the
   same terms; a pick the trail reader would refuse is skipped before upload.

Output: screenshots/deliver/<stamp>/ with each course, its frames, played.json (codes
and runs, written before judging) and deliver.json (with the verdicts).
The last stdout lines are the delivered share codes, one per line. Exit 0 when at
least `--count` were delivered, 3 when fewer.

Path: traxgen/scripts/deliver.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from traxgen.__main__ import SETS, palette, parse_pieces
from traxgen.android import DEFAULT_SCREENSHOT_DIR, FinishStatus, judge_finish
from traxgen.domain import Course
from traxgen.inventory import Inventory
from traxgen.plates import STANDARD_SQUARE
from traxgen.ring_board import under_toolbar
from traxgen.route_search import Route, _candidates, _is_valid, _plates, course_of, order_key
from traxgen.serializer import serialize_course
from traxgen.trail import (
    TrailReading,
    TrailUnreadableError,
    decide_finish,
    judge_trail,
    trail_layout,
)
from traxgen.types import TileKind
from traxgen.validator import validate_strict

OUT = Path(DEFAULT_SCREENSHOT_DIR) / "deliver"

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


def spread(
    routes: Sequence[Route], n: int, valid: Callable[[Route], bool] = lambda _r: True
) -> list[Route]:
    """`n` routes evenly spaced through the longest ones, in `order_key` order.

    The sorted list groups routes by launch pad, so its first `n` are near-copies
    beside one pad; spacing them out reaches different pads and turns. `valid` is
    asked only about the picks: from each evenly spaced place, the first route on
    that passes is taken (s55-t36), so a run checks `n` routes, not every one.
    """
    ordered = sorted(routes, key=order_key)
    if not ordered:
        return []
    longest = len(ordered[0].middle)
    pool = [r for r in ordered if len(r.middle) == longest]
    if len(pool) < n:
        pool = ordered
    picks: list[Route] = []
    taken: set[int] = set()
    for i in range(min(n, len(pool))):
        start = i * len(pool) // n
        for j in range(start, start + len(pool)):
            k = j % len(pool)
            if k not in taken and valid(pool[k]):
                taken.add(k)
                picks.append(pool[k])
                break
    return picks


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


def candidates(
    inventory: Inventory, n: int, max_middle: int, using: frozenset[TileKind] = frozenset(),
    *, rails: bool = False, rail_only: bool = False, max_rails: int = 1, min_rails: int = 0,
    levels: bool = False, climb_only: bool = False,
) -> list[Candidate]:
    """`n` spread routes as strictly valid courses, each with its bytes; with `using`,
    only routes holding at least one of those kinds; with `rail_only`, only routes
    starting down a rail (which needs `rails`)."""
    found = _candidates(
        inventory, _plates(STANDARD_SQUARE), max_middle, rails, max_rails,
        max(min_rails, 1 if rail_only else 0), levels,
    )
    routes = spread(
        [r for r in found
         if readable(r)
         and (not using or {k for k, _, _ in r.tiles} & using)
         and (not rail_only or r.rails)
         and (not climb_only or any(drop < 0 for _, _, drop in r.rails))],
        n,
        lambda r: _is_valid(r, inventory, STANDARD_SQUARE) and trail_readable(r),
    )
    out = []
    for i, route in enumerate(routes, 1):
        course = course_of(route, plate_offsets=STANDARD_SQUARE, title=f"traxgen-deliver-{i}")
        validate_strict(course, inventory)
        out.append(Candidate(f"c{i}", route, course, serialize_course(course)))
    return out


def judge(candidate: Candidate, folder: Path, record: dict[str, object]) -> dict[str, object]:
    """The verdict on one played course, read from its saved frames and its own bytes."""
    if "error" in record:
        return {"verdict": "no run", "source": str(record["error"]), "delivered": False}
    n = int(record["frames"])  # type: ignore[arg-type]
    before = (folder / "before.png").read_bytes()
    shots = [(folder / f"after_{i:02d}.png").read_bytes() for i in range(n)]
    if not shots:
        return {"verdict": "no run", "source": "no frames after play", "delivered": False}
    try:
        trail = judge_trail(before, shots[-1], trail_layout(candidate.course))
    except TrailUnreadableError as exc:
        # The burst answers, labelled a guess; never handed out (#42).
        trail = TrailReading(None, f"trail not read: {exc}")
    burst = judge_finish(before, shots)
    status, source = decide_finish(trail, burst)
    return {
        "verdict": status.value,
        "source": source,
        "burst": f"{burst.status.value}, {burst.peak_sparkles} sparkles",
        "ends": [
            None if e.end is None else {"pad": e.pad, "distance_px": e.distance_px,
                                        "heading": e.heading, "goal": e.goal}
            for e in trail.ends
        ],
        "delivered": status is FinishStatus.FINISHED and trail.finished is True,
    }


def run(
    cands: Sequence[Candidate],
    out: Path,
    *,
    upload: Uploader,
    play_all: Callable[[list[tuple[str, Path]]], dict[str, dict[str, object]]],
) -> list[dict[str, object]]:
    """Write, upload, play and judge every candidate; one manifest row each."""
    out.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    plan: list[tuple[str, Path]] = []
    for c in cands:
        (out / f"{c.name}.course").write_bytes(c.data)
        code = upload(c.data)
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
    for row, (code, _folder) in zip(rows, plan, strict=True):
        record = records.get(code, {"error": "not played"})
        row["run"] = {k: v for k, v in record.items() if k in ("attempt", "error", "frames")}
    # Written before any judging, so a judge that fails cannot lose the codes (s55-t32).
    (out / "played.json").write_text(json.dumps(rows, indent=2) + "\n")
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
    return rows


def play_in_one_boot(plan: list[tuple[str, Path]]) -> dict[str, dict[str, object]]:
    """Every code in one emulator session, two tries each (#21), frames kept."""
    from scripts.emulator import session
    from scripts.probe_finish_frames import clean_up, keep_evidence, load_by_link, watch

    records: dict[str, dict[str, object]] = {}
    with session(out=lambda line: print(line, file=sys.stderr)) as ctx:
        for code, folder in plan:
            record: dict[str, object] = {}
            for attempt in (1, 2):
                print(f"{code}: playing, attempt {attempt}", file=sys.stderr)
                try:
                    validity = load_by_link(ctx, code, folder)
                    record = {"attempt": attempt, "validity": validity, **watch(ctx, folder)}
                    clean_up(ctx)
                    break
                except Exception as exc:  # one bad load must not cost the others
                    error = f"{type(exc).__name__}: {exc}"
                    record = {"attempt": attempt, "error": error,
                              "evidence": keep_evidence(ctx, f"{code} attempt {attempt}: {error}")}
            (folder / "frames.json").write_text(json.dumps(record, indent=2))
            records[code] = record
    return records


def main(
    argv: list[str] | None = None,
    *,
    upload: Uploader | None = None,
    play_all: Callable[[list[tuple[str, Path]]], dict[str, dict[str, object]]] | None = None,
    out_root: Path = OUT,
) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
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
                             "handed out only when finished by trail (s55-t40)")
    parser.add_argument("--with-climb", action="store_true",
                        help="only routes where a cannon lifts the marble up a rail "
                             "(implies --rails)")
    parser.add_argument("--max-rails", type=int, default=1, help="most rails per route")
    parser.add_argument("--min-rails", type=int, default=0, help="fewest rails per route")
    parser.add_argument("--with", dest="using", default=None,
                        help="only routes holding at least one of these kinds, KIND,...")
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

    cands = candidates(inventory, n, args.max_pieces, using,
                       rails=args.rails or args.with_rail or args.min_rails > 0 or args.with_climb,
                       rail_only=args.with_rail, max_rails=args.max_rails,
                       min_rails=args.min_rails, levels=args.levels,
                       climb_only=args.with_climb)
    if not cands:
        print("no VALID route in this palette", file=sys.stderr)
        return 3
    if upload is None:
        from traxgen.uploader import upload_course_with_retry

        def upload(data: bytes) -> str:
            return upload_course_with_retry(data)[0]

    out = out_root / time.strftime("%Y%m%d-%H%M%S")
    rows = run(cands, out, upload=upload, play_all=play_all or play_in_one_boot)
    delivered = [r for r in rows if r["delivered"]][: args.count]
    (out / "deliver.json").write_text(json.dumps(
        {"palette": inventory.name, "count": args.count, "rows": rows,
         "delivered": [r["code"] for r in delivered]}, indent=2) + "\n")
    for r in rows:
        print(f"{r['name']} {r['code']}: {r['verdict']} ({r['source']}); burst {r.get('burst')}",
              file=sys.stderr)
    print(f"manifest: {out / 'deliver.json'}", file=sys.stderr)
    print(f"delivered {len(delivered)} of {args.count} wanted ({len(rows)} played)",
          file=sys.stderr)
    for r in delivered:
        print(r["code"])
    return 0 if len(delivered) >= args.count else 3


if __name__ == "__main__":
    raise SystemExit(main())
