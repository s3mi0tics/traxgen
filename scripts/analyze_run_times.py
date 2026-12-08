"""How long does a marble's run take, by route? Offline, over saved runs (s55-t45).

    uv run python -m scripts.analyze_run_times            # the table
    uv run python -m scripts.analyze_run_times --runs     # plus one line per run

Phase 2 groundwork for race mode (vision.md): before any per-piece time model,
measure what the saved frames can say about run duration and how precisely.

**Timing.** `probe_finish_frames.watch` saves `before.png`, taps play, then saves
`after_NN.png` back to back; `frames.json` carries a per-frame `stop_square`
(the play button shows the stop square while the run lasts). Since s55-t59 it
also carries the clock: `tap_time` and `frame_times`, seconds from the moment the
before capture returned. A run that has them is timed from those, and its start
is the tap, known exactly ("from tap"; s55-t65). Older runs have no clock in
frames.json; each PNG's mtime is written right after its capture returns, so for
them mtimes are the per-frame clock. The run ended between the last stop-square frame and the next
frame, so the end is known to half the frame spacing (~0.25 s). The start is
not: every run's first frame already shows the stop square, ~1.35 s after
`before.png` (the tap plus one capture). The tables therefore measure the end
from the first frame, which drops a stalled tap, and print the end measured
from `before.png` beside it ("tap"). The true duration is the first-frame figure
plus an unknown head of up to ~1.3 s, roughly the same for every run, so
differences between routes are better known than absolute durations. The stop
square also stays up through the finish burst (s52-t2), so a finishing run's
duration includes the celebration's start.

**Stalled brackets.** The bracket is one frame interval wide, so its precision is
the frame spacing, not a fixed figure: 0.48-0.93 s on the runs so far, and 1.1 s
on a probe run at wider spacing. A capture that stalls at the run's end widens it
further. A bracket wider than STALL_FACTOR x the run's own median spacing is
flagged `stalled` and left out of the tables, whose +- column claims half the
frame spacing; the run is counted, and listed with --runs (s55-t65).

Courses come from manifests under `screenshots/` that pair a share code with a
course file (deliver.json, cases.json, boards.json), and from
`ring_board/routes.json`, rebuilt and checked by sha256.

Path: traxgen/scripts/analyze_run_times.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

from traxgen.android import DEFAULT_SCREENSHOT_DIR
from traxgen.domain import Course
from traxgen.heights import tile_heights
from traxgen.hex import HexVector
from traxgen.parser import parse_course
from traxgen.types import TileKind

SCREENS = Path(DEFAULT_SCREENSHOT_DIR)
CODE_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")

# Structure, not track: what holds a piece up rather than what the marble rides.
STRUCTURE = frozenset({
    TileKind.STACKER, TileKind.STACKER_SMALL, TileKind.STACKER_BATCH,
    TileKind.STACKER_TOWER_CLOSED, TileKind.STACKER_TOWER_OPENED,
    TileKind.LIGHT_BASE, TileKind.LIGHT_STACKER, TileKind.LIGHT_STACKER_SMALL,
    TileKind.LIGHT_STACKER_BATCH, TileKind.NONE,
})
GOALS = frozenset({TileKind.GOAL_RAIL, TileKind.GOAL_BASIN, TileKind.FINISH_TRIGGER,
                   TileKind.FINISH_ARENA})

# A closing bracket wider than this many of the run's own median frame spacings is
# a stalled capture. On the 118 ended runs with a known course at s55-t65, every
# bracket but one fell at 0.75-1.15 spacings; the one was 1.69 (L7V5EGGF6V: 1.11 s
# against 0.66 s spacing, two slow captures in a row).
STALL_FACTOR = 1.5


def is_code(name: str) -> bool:
    """True for a ten-character share code."""
    return len(name) == 10 and set(name) <= CODE_CHARS


@dataclass(frozen=True, slots=True)
class Timing:
    """One run's duration as the frames bound it, in seconds from `before.png`.

    With a recorded clock (s55-t59) the origin is when the before capture returned,
    which is `before.png`'s mtime to within the file write.
    """

    frames: int
    stop_frames: int
    median_interval: float | None
    count_estimate: float | None  # stop-square frames x median interval
    first: float | None           # the first frame's mtime: the tap's latency plus one capture
    low: float | None             # last stop-square frame's mtime
    high: float | None            # the next frame's mtime; None if the run never ended
    ran: bool                     # any stop-square frame at all
    ended: bool                   # a frame without the stop square after the last one with it
    gapped: bool                  # stop-square frames not contiguous
    on_first: bool                # the first frame already shows the stop square
    tap: float | None = None      # when the play tap returned; recorded clocks only

    @property
    def recorded(self) -> bool:
        """True when the times came from frames.json's own clock, not from file times."""
        return self.tap is not None

    @property
    def after_tap(self) -> float | None:
        """The run's end measured from the play tap; recorded clocks only."""
        return None if self.mid is None or self.tap is None else self.mid - self.tap

    @property
    def stalled(self) -> bool:
        """The closing bracket is much wider than this run's own frame spacing."""
        w, m = self.width, self.median_interval
        return w is not None and m is not None and w > STALL_FACTOR * m

    @property
    def mid(self) -> float | None:
        return None if self.low is None or self.high is None else (self.low + self.high) / 2

    @property
    def after_first(self) -> float | None:
        """The run's end, measured from the first frame rather than from the tap."""
        return None if self.mid is None or self.first is None else self.mid - self.first

    @property
    def width(self) -> float | None:
        return None if self.low is None or self.high is None else self.high - self.low


def timing(stop: Sequence[bool], median_interval: float | None,
           stamps: Sequence[float] | None, tap: float | None = None) -> Timing:
    """The duration bracket from the per-frame stop-square flags and frame times.

    `stamps` are the frames' times relative to before.png (or the recorded clock's
    origin), or None; `tap` is the recorded tap time on the same clock, if any.
    """
    n = len(stop)
    on = [i for i, s in enumerate(stop) if s]
    ran = bool(on)
    last = on[-1] if on else None
    ended = last is not None and last + 1 < n
    gapped = ran and (on[-1] - on[0] + 1) != len(on)
    count = len(on) * median_interval if median_interval and ran else None
    first = low = high = None
    if stamps is not None and len(stamps) == n:
        first = stamps[0] if n else None
        if last is not None:
            low = stamps[last]
            high = stamps[last + 1] if ended else None
    return Timing(n, len(on), median_interval, count, first, low, high, ran, ended, gapped,
                  bool(stop) and stop[0], tap if stamps is not None else None)


def frame_stamps(folder: Path, frames: int) -> list[float] | None:
    """Each after_NN.png's mtime minus before.png's, or None if any is missing."""
    before = folder / "before.png"
    paths = [folder / f"after_{i:02d}.png" for i in range(frames)]
    if not before.exists() or not all(p.exists() for p in paths):
        return None
    t0 = before.stat().st_mtime
    stamps = [p.stat().st_mtime - t0 for p in paths]
    if any(b <= a for a, b in pairwise(stamps)) or stamps[0] <= 0:
        return None  # a frame rewritten later (s42-t4) would break the clock
    return stamps


def recorded_clock(rec: dict, frames: int) -> tuple[list[float], float] | None:
    """frames.json's own clock (s55-t59): (frame_times, tap_time), or None if absent or bad.

    Bad means not one time per frame, not increasing, or a tap not before the first frame.
    """
    times, tap = rec.get("frame_times"), rec.get("tap_time")
    if not isinstance(times, list) or len(times) != frames or not isinstance(tap, int | float):
        return None
    if not all(isinstance(t, int | float) for t in times):
        return None
    stamps = [float(t) for t in times]
    if any(b <= a for a, b in pairwise(stamps)) or not 0 <= tap < stamps[0]:
        return None
    return stamps, float(tap)


@dataclass(frozen=True, slots=True)
class Features:
    """What a route holds that might take time."""

    pads: int
    pieces: int        # track tiles: everything but structure, pads and goals
    kinds: tuple[str, ...]
    rails: int
    rail_cells: int    # total rail length, in cells
    pad_height: int    # the launch pad's height, small stackers
    goal_height: int
    cannon: bool
    level: bool        # anything on a level plate

    @property
    def fall(self) -> int:
        return self.pad_height - self.goal_height

    @property
    def shape(self) -> str:
        """A short route label for grouping."""
        rails = f"{self.rails} rail{'s' if self.rails != 1 else ''} ({self.rail_cells} cells)"
        return f"{self.pieces} piece{'s' if self.pieces != 1 else ''}, {rails}"


def features(course: Course) -> Features:
    """A course's timing-relevant features, read off its tiles and rails."""
    tiles = [(k, cell, h) for k, cell, h in tile_heights(course) if k not in STRUCTURE]
    pads = [h for k, _, h in tiles if k is TileKind.STARTER]
    goals = [h for k, _, h in tiles if k in GOALS]
    track = sorted(k.name for k, _, _ in tiles if k is not TileKind.STARTER and k not in GOALS)
    layers = {layer.layer_id: layer.world_hex_position for layer in course.layer_construction_data}
    cells = 0
    for rail in course.rail_construction_data:
        ends: list[HexVector] = []
        for end in (rail.exit_1_identifier, rail.exit_2_identifier):
            base = layers.get(end.retainer_id, HexVector(0, 0))
            ends.append(base + end.cell_local_hex_pos)
        a, b = ends
        cells += max(abs(a.y - b.y), abs(a.x - b.x), abs(a.y - b.y + a.x - b.x))
    return Features(
        pads=len(pads), pieces=len(track), kinds=tuple(track),
        rails=len(course.rail_construction_data), rail_cells=cells,
        pad_height=max(pads, default=0), goal_height=min(goals, default=0),
        cannon=any("CANNON" in k.name for k, _, _ in tiles),
        level=any(layer.layer_kind.name in ("LARGE_LAYER", "SMALL_LAYER")
                  for layer in course.layer_construction_data),
    )


# --- where the data is ---------------------------------------------------------

def _entries(doc: object) -> Iterator[dict]:
    if isinstance(doc, list):
        yield from (e for e in doc if isinstance(e, dict))
    elif isinstance(doc, dict):
        yield from _entries(doc.get("rows", []))


def _board_entries(doc: object, manifest: Path) -> Iterator[tuple[str, Path, str | None]]:
    """(code, course file, sha256) for the manifest shapes `_entries` does not read.

    "boards": a list of entries; "pairs": entries nested under "with" and "without";
    a single top-level object, whose file is named by "file" or sits beside the
    manifest with the same stem and a .course suffix. Each is a (code, file) record;
    the sha256, where there is one, is checked by the caller.
    """
    if not isinstance(doc, dict):
        return
    cands: list[object] = [doc]
    cands += doc["boards"] if isinstance(doc.get("boards"), list) else []
    for pair in doc["pairs"] if isinstance(doc.get("pairs"), list) else []:
        if isinstance(pair, dict):
            cands += [pair.get("with"), pair.get("without")]
    for e in cands:
        if not isinstance(e, dict) or not isinstance(e.get("code"), str):
            continue
        name = e.get("file")
        path = manifest.parent / name if isinstance(name, str) else manifest.with_suffix(".course")
        yield e["code"], path, e.get("sha256")


def _manifests(screens: Path) -> Iterator[tuple[Path, object]]:
    for manifest in sorted(screens.rglob("*.json")):
        if manifest.name in ("frames.json", "played.json"):
            continue
        try:
            yield manifest, json.loads(manifest.read_text())
        except (OSError, ValueError):
            continue


def course_index(screens: Path = SCREENS) -> dict[str, tuple[bytes, str]]:
    """Share code -> (course bytes, where it came from), from every manifest found.

    Reads listed manifests (`deliver.json` and kin), then `ring_board/routes.json`
    rebuilt, then the "boards", "pairs" and single-object shapes (s58-t62). The first
    course found for a code stands (s58-t52's rule); a course whose bytes do not hash
    to the manifest's sha256 is never taken.
    """
    found: dict[str, tuple[bytes, str]] = {}
    manifests = list(_manifests(screens))

    def take(code: str, path: Path, want: object) -> None:
        if code in found or not is_code(code) or not path.is_file():
            return
        data = path.read_bytes()
        if want is None or hashlib.sha256(data).hexdigest() == want:
            found[code] = (data, str(path.relative_to(screens)))

    for manifest, doc in manifests:
        for e in _entries(doc):
            code, name = e.get("code"), e.get("file")
            if isinstance(code, str) and isinstance(name, str):
                take(code, manifest.parent / name, e.get("sha256"))
    found.update({k: v for k, v in _routes(screens).items() if k not in found})
    for manifest, doc in manifests:
        for code, path, want in _board_entries(doc, manifest):
            take(code, path, want)
    return found


def _routes(screens: Path) -> dict[str, tuple[bytes, str]]:
    """ring_board/routes.json's codes, rebuilt and kept only where the sha256 matches."""
    path = screens / "ring_board" / "routes.json"
    if not path.is_file():
        return {}
    from scripts.search_routes import course_of
    from traxgen.route_search import Route
    from traxgen.serializer import serialize_course

    out: dict[str, tuple[bytes, str]] = {}
    for e in json.loads(path.read_text()):
        tiles = tuple((TileKind[k], HexVector(*cell), r) for k, cell, r in e["tiles"])
        data = serialize_course(course_of(Route(tiles=tiles)))
        if hashlib.sha256(data).hexdigest() == e.get("sha256"):
            out[e["code"]] = (data, "ring_board/routes.json (rebuilt)")
    return out


@dataclass(frozen=True, slots=True)
class Run:
    code: str
    folder: str
    timing: Timing
    finish: str | None


def runs(screens: Path = SCREENS) -> Iterator[Run]:
    """Every saved frames.json whose folder (or its parent) is named by a share code."""
    for path in sorted(screens.rglob("frames.json")):
        folder = path.parent
        code = folder.name if is_code(folder.name) else folder.parent.name
        if not is_code(code):
            continue
        try:
            rec = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        stop = rec.get("stop_square")
        if not isinstance(stop, list) or not stop:
            continue
        clock = recorded_clock(rec, len(stop))
        if clock is not None:
            t = timing(stop, rec.get("median_interval"), clock[0], tap=clock[1])
        else:
            t = timing(stop, rec.get("median_interval"), frame_stamps(folder, len(stop)))
        yield Run(code, str(folder.relative_to(screens)), t, rec.get("finish"))


# --- the table -------------------------------------------------------------------

# A first frame later than this after before.png means the tap or the first
# capture stalled (most runs land at 1.2-1.6 s); such runs are kept but flagged.
SLOW_FIRST = 2.0


@dataclass(frozen=True, slots=True)
class Row:
    label: str
    runs: int
    courses: int
    median: float  # run end after the first frame, bracket midpoint
    low: float
    high: float
    tap_median: float  # the same end measured from before.png instead
    width: float  # median bracket width


def summarise(label: str, items: Sequence[tuple[str, Timing]],
              end: Callable[[Timing], float | None] = lambda t: t.after_first) -> Row:
    """One table row over (code, timing) pairs that each carry a closed bracket.

    `end` picks the measure: after the first frame by default, or `after_tap`.
    """
    ends = [e for _, t in items if (e := end(t)) is not None]
    taps = [t.mid for _, t in items if t.mid is not None]
    widths = [t.width for _, t in items if t.width is not None]
    if not ends:
        raise ValueError(f"{label}: no run with a closed bracket")
    return Row(label, len(ends), len({c for c, _ in items}), statistics.median(ends),
               min(ends), max(ends), statistics.median(taps), statistics.median(widths))


def group(pairs: Iterable[tuple[str, Timing, Features]],
          key: Callable[[Features], object]) -> list[Row]:
    """Rows grouped by `key(features)`, sorted by label."""
    buckets: dict[object, list[tuple[str, Timing]]] = defaultdict(list)
    for code, t, f in pairs:
        buckets[key(f)].append((code, t))
    return [summarise(str(k), buckets[k]) for k in sorted(buckets, key=lambda k: (str(type(k)), k))]


def repeat_spread(pairs: Iterable[tuple[str, Timing, Features]]) -> list[tuple[str, int, float]]:
    """Courses played more than once: (code, runs, max - min of their run ends)."""
    by: dict[str, list[float]] = defaultdict(list)
    for code, t, _ in pairs:
        if t.after_first is not None:
            by[code].append(t.after_first)
    return sorted((c, len(v), max(v) - min(v)) for c, v in by.items() if len(v) > 1)


def spearman(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Rank correlation, ties averaged; 0.0 when either side is constant."""
    def ranks(v: Sequence[float]) -> list[float]:
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys)
    mx, my = statistics.fmean(rx), statistics.fmean(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=True))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    return 0.0 if sxx == 0 or syy == 0 else sxy / (sxx * syy) ** 0.5


def fmt(rows: Sequence[Row], title: str) -> str:
    lines = [f"\n{title}", f"  {'group':<40} {'runs':>4} {'crs':>4} {'median':>6} {'min':>5} "
             f"{'max':>5} {'+-':>4} {'tap':>5}"]
    lines += [f"  {r.label:<40} {r.runs:>4} {r.courses:>4} {r.median:>6.2f} {r.low:>5.2f} "
              f"{r.high:>5.2f} {r.width / 2:>4.2f} {r.tap_median:>5.2f}" for r in rows]
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--screens", type=Path, default=SCREENS)
    ap.add_argument("--runs", action="store_true", help="also print one line per run")
    args = ap.parse_args(argv)

    index = course_index(args.screens)
    all_runs = list(runs(args.screens))
    known = [r for r in all_runs if r.code in index]
    feats = {c: features(parse_course(index[c][0])) for c in {r.code for r in known}}
    closed = [r for r in known if r.timing.ended and r.timing.after_first is not None
              and not r.timing.gapped]
    usable = [r for r in closed if not r.timing.stalled]
    single = [(r.code, r.timing, feats[r.code]) for r in usable if feats[r.code].pads == 1]

    print(f"runs saved: {len(all_runs)}; with a known course: {len(known)} "
          f"({len(feats)} courses); ended with a closed bracket: {len(closed)}, "
          f"in the tables (not stalled): {len(usable)}; "
          f"single launch pad: {len(single)}")
    print(f"known-course runs that never showed the stop square: "
          f"{sum(1 for r in known if not r.timing.ran)}; never ended: "
          f"{sum(1 for r in known if r.timing.ran and not r.timing.ended)}; first frame "
          f"already showing the stop square: "
          f"{sum(1 for r in known if r.timing.on_first)} of "
          f"{sum(1 for r in known if r.timing.ran)}; stop square not contiguous: "
          f"{sum(1 for r in known if r.timing.gapped)}; closing bracket stalled (wider than "
          f"{STALL_FACTOR} x the run's frame spacing, left out of the tables): "
          f"{sum(1 for r in closed if r.timing.stalled)}")
    rec = [r for r in all_runs if r.timing.recorded]
    print(f"runs with a recorded clock (tap_time, frame_times): {len(rec)}; with a known "
          f"course: {sum(1 for r in rec if r.code in index)}; in the tables: "
          f"{sum(1 for r in usable if r.timing.recorded)}; the rest are timed by file mtimes")
    firsts = sorted(r.timing.first for r in usable if r.timing.first is not None)
    if firsts:
        print(f"first frame after before.png: median {statistics.median(firsts):.2f} s, "
              f"range {firsts[0]:.2f}-{firsts[-1]:.2f}; slower than {SLOW_FIRST} s: "
              f"{sum(1 for f in firsts if f > SLOW_FIRST)}")
        widths = [r.timing.width for r in usable if r.timing.width is not None]
        print(f"bracket width (frame spacing at the end): median "
              f"{statistics.median(widths):.2f} s, range {min(widths):.2f}-{max(widths):.2f}")

    fin: list[tuple[str, Timing, Features]] = []
    if single:
        fin = [p for p in single if _finish(usable, p) == "finished"]
        miss = [p for p in single if p not in fin]
        parts = [("all single-pad runs", single), ("  finished (burst)", fin),
                 ("  not finished", miss)]
        print(fmt([summarise(label, [(c, t) for c, t, _ in part]) for label, part in parts
                   if part], "Run end after the first frame, s (median of bracket midpoints)"))
    if fin:
        print(fmt(group(fin, lambda f: f.shape), "Finished runs, by route shape"))
        print(fmt(group(fin, lambda f: f.pieces + f.rail_cells),
                  "Finished runs, by path length (track pieces + rail cells)"))
        print(fmt(group(fin, lambda f: f.fall),
                  "Finished runs, by launch-pad height minus goal height (small stackers)"))
        print(fmt(group(fin, lambda f: ("cannon" if f.cannon else "no cannon")
                        + (", level" if f.level else "")),
                  "Finished runs, by cannon / level"))
        print(fmt(group(fin, lambda f: ",".join(f.kinds) or "(none)"),
                  "Finished runs, by track kinds"))
        ends = [t.after_first for _, t, _ in fin]
        for name, x in (("path cells", lambda f: f.pieces + f.rail_cells),
                        ("rails", lambda f: f.rails), ("fall", lambda f: f.fall)):
            print(f"Spearman rank correlation, run end vs {name}: "
                  f"{spearman([x(f) for _, _, f in fin], ends):+.2f} (n={len(fin)})")
        spread = repeat_spread(single)
        if spread:
            print("\nSame course, several runs: spread of run ends")
            for code, n, s in spread:
                print(f"  {code} {feats[code].shape:<34} runs {n}  spread {s:.2f} s")
    tapped = [(r.code, r.timing) for r in usable if r.timing.recorded]
    if tapped:
        print(fmt([summarise("recorded clock, all runs", tapped, end=lambda t: t.after_tap)],
                  "Run end after the play tap (recorded clock; start known exactly)"))
    multi = [(r.code, r.timing) for r in usable if feats[r.code].pads > 1]
    if multi:
        print(fmt([summarise("multi-pad boards (last marble)", multi)],
                  "Several launch pads: the run ends with the last marble"))

    if args.runs:
        print("\nPer run (first frame, then the bracket, from before.png)")
        for r in known:
            t, f = r.timing, feats[r.code]
            first = "-" if t.first is None else f"{t.first:.2f}"
            span = ("-" if t.low is None else
                    f"{t.low:.2f}-{t.high:.2f}" if t.high is not None else f">{t.low:.2f}")
            mark = ("tap " if t.recorded else "") + ("STALLED " if t.stalled else "")
            print(f"  {r.folder:<40} pads {f.pads} {f.shape:<30} stop {t.stop_frames:>2}/"
                  f"{t.frames:<2} {first:>5} {span:>11} {mark}{r.finish or ''}")
    return 0


def _finish(usable: Sequence[Run], pair: tuple[str, Timing, Features]) -> str | None:
    """The burst verdict of the run that carries this timing."""
    return next((r.finish for r in usable if r.timing is pair[1]), None)


if __name__ == "__main__":
    raise SystemExit(main())
