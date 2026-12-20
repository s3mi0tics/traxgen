# Path: traxgen/scripts/probe_step_sample.py
"""Play a sample of the search courses the step-down rule changed (s59-t60).

    uv run python -m scripts.probe_step_sample --sample CHANGED.json   # one pass of the search
    uv run python -m scripts.probe_step_sample --changed CHANGED.json  # the groups, the choice
    uv run python -m scripts.probe_step_sample --changed CHANGED.json --upload
    uv run python -m scripts.probe_step_sample --judge valid           # or: invalid

The step-down rule (s59-t38, `track_graph._Walk._pad_step`): a launch pad higher than the
piece beside one of its ports, no rail joining them. Where that piece's side to the pad
takes no marble in, there is no connection and the course can be VALID; where it takes one
in, the app refuses the layout and the course is INVALID. It was measured on 22 hand-built
boards (`scripts.plan_unknowns`). This probe plays courses the search itself builds.

`--sample` walks the search at deliver's widest depth and checks every `--stride`-th course
with two checkers: main's, and `track_graph` as it stood at `OLD_REV`, just before the rule
merged. A course whose status differs is one the rule changed; they are saved to
CHANGED.json, so one pass is enough. The report groups them by the lower piece, its side
(open or closed) and the pad's height, read by the checker's own step logic
(`plan_unknowns.pad_steps`), and picks `PICKS` of them spread over the groups. `--upload`
uploads the picks and writes `MANIFEST`; `--judge` reads each played pick as deliver's judge
does and says agree, disagree or cannot tell against the rule's reading.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Any

from scripts.plan_unknowns import BOARDS, Shape, pad_steps, shape_of
from scripts.probe_trail_cases import newest_run
from traxgen.android import (
    DEFAULT_SCREENSHOT_DIR,
    FinishReading,
    FinishStatus,
    judge_finish,
    placement_of,
)
from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.graph import placed_tiles
from traxgen.hex import HexVector
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.parser import parse_course
from traxgen.ring_board import under_toolbar
from traxgen.route_search import Route, _candidates, _plates, course_of
from traxgen.serializer import serialize_course
from traxgen.track_graph import TrackStatus, check_course
from traxgen.trail import (
    FinishLabel,
    RunLabel,
    TrailReading,
    TrailUnreadableError,
    goals_under_level,
    label_run,
    layout_and_hidden,
    read_run,
)
from traxgen.types import TileKind
from traxgen.validator import ValidationError, validate_strict

REPO = Path(__file__).resolve().parents[1]
# Main just before s59-t45 merged the step-down rule: the checker the rule is compared to.
OLD_REV = "0cff52df01ce3993ecb12cd1b959ce0e978de4d9"
STRIDE = 97  # prime; about 730 of the rule's 70,904 courses
OUT_DIR = Path(DEFAULT_SCREENSHOT_DIR) / "step_sample"
MANIFEST = OUT_DIR / "manifest.json"
FRAMES_ROOT = Path(DEFAULT_SCREENSHOT_DIR) / "finish_frames"
# Every one of the sample's 20 newly VALID shapes and 12 newly INVALID shapes gets a course;
# the four commonest VALID shapes get a second.
PICKS: dict[TrackStatus, int] = {TrackStatus.VALID: 24, TrackStatus.INVALID: 12}
MAX_UPLOADS = 36
ACTIVE, PALE = "active", "inactive"  # the play button's readings (#57)
# What the rule says a play shows, per course; the round's full outcomes are in the plan.
DECLARED: dict[TrackStatus, str] = {
    TrackStatus.VALID: "a white play button and every trail seen to end in a goal",
    TrackStatus.INVALID: "a pale play button and no play",
}
AGREE, DISAGREE, CANNOT_TELL = "AGREE", "DISAGREE", "CANNOT TELL"


# --- The sample: one pass of the search through both checkers ------------------------------

def checker_before_rule() -> ModuleType:
    """`traxgen.track_graph` as `OLD_REV` holds it, loaded beside main's. At s59-t60 no
    module it imports had changed since `OLD_REV`, so it read a course as main did then;
    `not_the_old_checker` holds it to the played step boards."""
    source = subprocess.run(
        ["git", "-C", str(REPO), "show", f"{OLD_REV}:traxgen/track_graph.py"],
        capture_output=True, check=True,
    ).stdout
    module = ModuleType("track_graph_before_step_rule")
    sys.modules[module.__name__] = module  # dataclasses look their module up by name
    exec(compile(source, f"{OLD_REV[:7]}:traxgen/track_graph.py", "exec"), module.__dict__)
    return module


def not_the_old_checker(old: ModuleType) -> list[str]:
    """Why `old` is not the checker before the rule. Every played step board
    (`plan_unknowns`) must read UNMEASURED there and as the app played it on main."""
    out = []
    for board in BOARDS:
        for case in board.cases:
            course = case.make()
            if case.reads is None or not pad_steps(course):
                continue
            was, now = old.check_course(course).status.name, check_course(course).status
            if was != TrackStatus.UNMEASURED.name or now is not case.reads:
                out.append(f"{case.name}: {was} before, {now.name} on main, "
                           f"played {case.reads.name}")
    return out


def route_row(route: Route) -> dict[str, object]:
    return {
        "tiles": [[kind.name, [cell.y, cell.x], rot] for kind, cell, rot in route.tiles],
        "rails": [list(rail) for rail in route.rails],
        "level": None if route.level is None else [route.level.y, route.level.x],
        "level_tiles": list(route.level_tiles),
    }


def route_of(row: Mapping[str, Any]) -> Route:
    level = row["level"]
    return Route(
        tuple((TileKind[kind], HexVector(y=y, x=x), rot) for kind, (y, x), rot in row["tiles"]),
        tuple((index, direction, drop) for index, direction, drop in row["rails"]),
        None if level is None else HexVector(y=level[0], x=level[1]),
        tuple(row["level_tiles"]),
    )


def search_routes() -> Iterable[Route]:
    """The search at deliver's widest depth: 3 middle pieces, one rail, levels."""
    return _candidates(PRO_VERTICAL_STARTER_SET, _plates(STANDARD_SQUARE), 3, True, 1, 0, True)


def sample(
    routes: Iterable[Route], stride: int, old: ModuleType,
    progress: Callable[[str], None] = lambda _: None,
) -> dict[str, object]:
    """Every `stride`-th route through both checkers; the ones whose status differs, with
    both verdicts. Statuses are compared by name: the two modules' classes never compare
    equal."""
    walked = checked = other_reason = 0
    before: Counter = Counter()
    after: Counter = Counter()
    changed = []
    start = time.monotonic()
    for walked, route in enumerate(routes, 1):
        if walked % 500_000 == 0:
            progress(f"  ... {walked} routes, {len(changed)} changed, "
                     f"{time.monotonic() - start:.0f} s")
        if walked % stride:
            continue
        checked += 1
        course = course_of(route, plate_offsets=STANDARD_SQUARE)
        was, now = old.check_course(course), check_course(course)
        before[was.status.name] += 1
        after[now.status.name] += 1
        if was.status.name == now.status.name:
            other_reason += was.reason != now.reason
            continue
        changed.append({
            "index": walked, **route_row(route),
            "old": was.status.name, "old_reason": was.reason,
            "new": now.status.name, "new_reason": now.reason,
        })
    return {
        "old_rev": OLD_REV, "stride": stride, "walked": walked, "checked": checked,
        "seconds": round(time.monotonic() - start),
        "before": dict(before), "after": dict(after),
        "same_status_other_reason": other_reason, "changed": changed,
    }


# --- Describing and choosing ---------------------------------------------------------------

def unseen(course: Course) -> str | None:
    """Why a play could not show where `course`'s marble ends: a tile under the toolbar
    (deliver plays none), or a goal the camera cannot see, as `trail.read_run` decides it.
    None when the trail reader can see every goal."""
    if any(under_toolbar(tile.world_pos) for tile in placed_tiles(course)):
        return "a tile is drawn under the toolbar"
    try:
        _, hidden = layout_and_hidden(course)
    except TrailUnreadableError as exc:
        return f"the trail is not read: {exc}"
    if hidden:
        return f"goal {hidden[0]} is drawn under the raised part of the route"
    if under := goals_under_level(course):
        return f"goal {under[0]} is drawn under a level"
    return None


@dataclass(frozen=True)
class Sampled:
    """One sampled course the rule changed. `shapes` are the pad steps that decide its new
    reading: the open ones where main refuses the course, else every one (all closed)."""

    index: int  # its place in the search's walk, from 1
    route: Route
    new: TrackStatus
    before: str  # the old checker's status and reason
    shapes: tuple[Shape, ...]
    unseen: str | None

    @property
    def group(self) -> str:
        return " + ".join(str(shape) for shape in self.shapes) or "no pad step"


def describe(row: Mapping[str, Any]) -> Sampled | None:
    """The saved row, described by the checker's own step logic; None for a course that
    does not validate against Colby's set, which deliver would never build."""
    route = route_of(row)
    course = course_of(route, plate_offsets=STANDARD_SQUARE)
    try:
        validate_strict(course, PRO_VERTICAL_STARTER_SET)
    except ValidationError:
        return None
    new = TrackStatus[row["new"]]
    shapes = sorted({shape_of(step) for step in pad_steps(course)}, key=str)
    return Sampled(
        row["index"], route, new, f"{row['old']}: {row['old_reason']}",
        tuple(s for s in shapes if s.opens is (new is TrackStatus.INVALID)), unseen(course),
    )


def choose(rows: Sequence[Sampled], status: TrackStatus, count: int) -> list[Sampled]:
    """`count` of the courses main reads `status`, spread over their groups. The groups
    take turns, the biggest first, one more course each turn. A group's picks are spaced
    evenly through its courses in walk order, never its first ones. A course no play could
    read the ending of (`unseen`) is picked only where its group holds no other."""
    groups: dict[str, list[Sampled]] = {}
    for row in sorted(rows, key=lambda r: r.index):
        if row.new is status:
            groups.setdefault(row.group, []).append(row)
    pools = {g: [r for r in members if r.unseen is None] or members
             for g, members in groups.items()}
    order = sorted(pools, key=lambda g: (-len(groups[g]), g))
    share = dict.fromkeys(order, 0)
    left = min(count, sum(len(pool) for pool in pools.values()))
    while left:
        for g in order:
            if left and share[g] < len(pools[g]):
                share[g] += 1
                left -= 1
    return [pools[g][(2 * i + 1) * len(pools[g]) // (2 * share[g])]
            for g in order for i in range(share[g])]


def named(picks: Sequence[Sampled]) -> list[tuple[str, Sampled, Course]]:
    """Each pick with its name and its course, titled by that name."""
    seen: Counter = Counter()
    out = []
    for pick in picks:
        seen[pick.new] += 1
        name = f"{pick.new.value}-{seen[pick.new]:02d}"
        out.append((name, pick, course_of(pick.route, plate_offsets=STANDARD_SQUARE,
                                          title=f"traxgen-step-{name}")))
    return out


def report(data: Mapping[str, Any], rows: Sequence[Sampled], picks: Sequence[Sampled]) -> list[str]:
    out = [
        f"the search, every {data['stride']}th of {data['walked']} courses: "
        f"{data['checked']} read by both checkers ({data['seconds']} s)",
        f"before the rule ({str(data['old_rev'])[:7]}): {dict(sorted(data['before'].items()))}",
        f"main: {dict(sorted(data['after'].items()))}",
        f"changed: {len(data['changed'])}; same status, another reason: "
        f"{data['same_status_other_reason']}; not buildable from the set: "
        f"{len(data['changed']) - len(rows)}",
    ]
    picked = Counter((p.new, p.group) for p in picks)
    for status in PICKS:
        mine = [r for r in rows if r.new is status]
        hidden = sum(r.unseen is not None for r in mine)
        out.append(f"newly {status.name}: {len(mine)} sampled, {hidden} with an ending no "
                   f"play could read, passed over where the group holds another; "
                   f"{sum(n for (s, _), n in picked.items() if s is status)} picked")
        out.append("   sampled  in view  picked  lower piece, its side to the pad, pad height")
        groups = Counter(r.group for r in mine)
        in_view = Counter(r.group for r in mine if r.unseen is None)
        out += [f"   {n:7d}  {in_view[g]:7d}  {picked[(status, g)]:6d}  {g}"
                for g, n in sorted(groups.items(), key=lambda item: (-item[1], item[0]))]
    for name, pick, _course in named(picks):
        out.append(f"{name}: course {pick.index} of the walk; {pick.group}; "
                   f"{pick.unseen or 'goal in view'}; "
                   f"{' '.join(kind.name for kind, _, _ in pick.route.tiles)}")
    return out


# --- Uploading -----------------------------------------------------------------------------

def publish(
    picks: Sequence[Sampled], *, known: Mapping[str, str],
    upload: Callable[[bytes], str] | None = None, limit: int = MAX_UPLOADS,
    save: Callable[[list[dict[str, object]], dict[str, bytes]], None] = lambda rows, files: None,
) -> tuple[list[dict[str, object]], dict[str, bytes]]:
    """A manifest row per pick, and each course file's bytes. A course whose bytes a code
    already names keeps it; with `upload`, the others are uploaded, at most `limit`, and
    `save` is called after each one, so an upload that fails loses no earlier code."""
    rows: list[dict[str, object]] = []
    files: dict[str, bytes] = {}
    for name, pick, course in named(picks):
        data = serialize_course(course)
        sha = hashlib.sha256(data).hexdigest()
        verdict = check_course(course)
        if verdict.status is not pick.new:  # a sample saved under another checker
            raise ValueError(f"{name}: main reads {verdict.status.name}, not {pick.new.name}")
        files[f"{name}.course"] = data
        rows.append({
            "name": name, "code": known.get(sha), "file": f"{name}.course", "sha256": sha,
            "bytes": len(data), "declared": pick.new.value, "reading": DECLARED[pick.new],
            "group": pick.group,
            "steps": [{"low": s.low.name, "opens": s.opens, "rise": s.rise}
                      for s in pick.shapes],
            "unseen": pick.unseen, "index": pick.index, **route_row(pick.route),
            "before": pick.before, "checker": verdict.status.value,
            "checker_reason": verdict.reason,
        })
    spent = 0
    for row in rows:
        if upload is not None and row["code"] is None and spent < limit:
            row["code"] = upload(files[str(row["file"])])
            spent += 1
            save(rows, files)
    return rows, files


# --- Judging -------------------------------------------------------------------------------

@dataclass(frozen=True)
class Play:
    """One played run as deliver's judge reads it: the play button, the trail, the burst
    and the label."""

    placement: str | None
    trail: TrailReading
    burst: FinishReading
    label: RunLabel


def play_of(course: Course, run: Path | None) -> Play | str:
    """The run's four readings, taken as `deliver.judge` takes them; or why there is none."""
    if run is None:
        return "no frames on disk"
    record = json.loads((run / "frames.json").read_text())
    frames = int(record.get("frames") or 0)
    if "error" in record or not frames:
        return str(record.get("error", "no frames after play"))
    before = (run / "before.png").read_bytes()
    shots = [(run / f"after_{i:02d}.png").read_bytes() for i in range(frames)]
    trail = read_run(before, shots, course)
    burst = judge_finish(before, shots)
    placement = placement_of(record)
    label = label_run(trail, burst, placement=placement, rules=check_course(course))
    return Play(placement, trail, burst, label)


def agreement(declared: TrackStatus, play: Play | None, unseen: str | None) -> tuple[str, str]:
    """Whether one play agrees with the rule's reading of its course, and why. The burst
    never decides. `unseen` is why no play of this course could show its ending."""
    if play is None:
        return CANNOT_TELL, "no run"
    refused = play.placement == PALE and not play.burst.started
    played = play.placement == ACTIVE and play.burst.started
    seen = {True: "finished", False: "missed", None: "ending not read"}[play.trail.finished]
    if declared is TrackStatus.INVALID:
        if refused:
            return AGREE, "refused: a pale play button and no play"
        if played:
            return DISAGREE, f"the app played it ({seen}): the open-side half is wrong here"
        return CANNOT_TELL, play.label.line()
    if refused:
        return DISAGREE, "refused, a pale play button: the closed-side half is wrong here"
    if unseen is not None:
        return CANNOT_TELL, f"{unseen}: no reading, it says nothing about the rule"
    if play.label.label is FinishLabel.VERIFIED:
        return AGREE, f"verified: {play.label.reason}"
    if played and play.burst.status is not FinishStatus.UNJUDGED and play.trail.finished is False:
        return DISAGREE, f"seen to miss ({play.trail.reason}): the closed-side half is wrong here"
    return CANNOT_TELL, play.label.line()


def judge(
    declared: TrackStatus, rows: Sequence[Mapping[str, Any]], *,
    out_dir: Path = OUT_DIR, frames_root: Path = FRAMES_ROOT,
) -> list[str]:
    """One line per course of the manifest the rule reads `declared`: its newest run, read
    as deliver's judge reads it, against the rule's reading; then the totals."""
    out = [f"declared for each: {DECLARED[declared]}"]
    totals: Counter = Counter()
    for row in rows:
        if row["declared"] != declared.value:
            continue
        head = f"{row['name']} {row['code']} ({row['group']})"
        data = (out_dir / str(row["file"])).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            totals[CANNOT_TELL] += 1
            out.append(f"{head}: the course file does not match the manifest's sha256 "
                       f"-> {CANNOT_TELL}")
            continue
        course = parse_course(data)
        run = newest_run(frames_root / str(row["code"])) if row["code"] else None
        try:
            got = play_of(course, run)
        except Exception as exc:  # one unreadable run must not cost the others their lines
            got = f"run not read: {type(exc).__name__}: {exc}"
        if isinstance(got, str):
            verdict, why, read = CANNOT_TELL, got, "no run"
        else:
            verdict, why = agreement(declared, got, unseen(course))
            read = (f"placement {got.placement}; trail {got.trail.reason}; burst "
                    f"{got.burst.status.value}, {got.burst.peak_sparkles} sparkles; label "
                    f"{got.label.label.value} [{run.name if run else '-'}]")
        totals[verdict] += 1
        out.append(f"{head}: {read} -> {verdict}: {why}")
    out.append(f"{declared.value}: {totals[AGREE]} agree, {totals[DISAGREE]} disagree, "
               f"{totals[CANNOT_TELL]} cannot tell, of {sum(totals.values())}")
    if totals[DISAGREE]:
        out.append("each disagreeing code and its shape go to Colby")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sample", type=Path, metavar="CHANGED.json",
                        help="walk the search once and save the courses the rule changed")
    parser.add_argument("--stride", type=int, default=STRIDE)
    parser.add_argument("--changed", type=Path, metavar="CHANGED.json",
                        help="a saved sample: print its groups and the picks")
    parser.add_argument("--upload", action="store_true",
                        help="with --changed: upload the picks and write the manifest")
    parser.add_argument("--judge", choices=[s.value for s in PICKS],
                        help="read each played pick the rule reads this way")
    args = parser.parse_args(argv)
    if args.judge:
        rows = json.loads(MANIFEST.read_text())["courses"]
        print("\n".join(judge(TrackStatus(args.judge), rows)))
        return 0
    if args.sample:
        old = checker_before_rule()
        if wrong := not_the_old_checker(old):
            print("\n".join(["the old checker is not the one before the rule:", *wrong]))
            return 2
        data = sample(search_routes(), args.stride, old,
                      progress=lambda line: print(line, flush=True))
        args.sample.write_text(json.dumps(data, indent=1))
        print(f"{len(data['changed'])} changed courses saved to {args.sample}")
        return 0
    if not args.changed:
        parser.error("one of --sample, --changed or --judge")
    data = json.loads(args.changed.read_text())
    rows = [row for row in map(describe, data["changed"]) if row is not None]
    picks = [pick for status, count in PICKS.items() for pick in choose(rows, status, count)]
    print("\n".join(report(data, rows, picks)))
    if args.upload:
        from traxgen.uploader import upload_course_with_retry

        summary = {**data, "changed": len(data["changed"])}

        def save(courses: list[dict[str, object]], files: dict[str, bytes]) -> None:
            OUT_DIR.mkdir(parents=True, exist_ok=True)
            for name, content in files.items():
                (OUT_DIR / name).write_bytes(content)
            whole = MANIFEST.with_suffix(".tmp")  # never a half-written manifest
            whole.write_text(json.dumps({"sample": summary, "courses": courses}, indent=1))
            whole.replace(MANIFEST)

        known = {}
        if MANIFEST.exists():
            known = {r["sha256"]: r["code"]
                     for r in json.loads(MANIFEST.read_text())["courses"] if r["code"]}
        courses, files = publish(
            picks, known=known, upload=lambda blob: upload_course_with_retry(blob)[0],
            save=save)
        save(courses, files)
        for row in courses:
            print(f"{row['name']}: {row['code']} sha256 {row['sha256']}")
        print(f"manifest: {MANIFEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
