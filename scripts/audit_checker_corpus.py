# Path: traxgen/scripts/audit_checker_corpus.py
"""Do the track rules call courses people saved in the app INVALID? (#102, s58-t10)

    uv run python -m scripts.audit_checker_corpus               # totals, ladder, INVALIDs
    uv run python -m scripts.audit_checker_corpus --root DIR    # another corpus folder
    uv run python -m scripts.audit_checker_corpus --generated   # deliver's courses, rungs 1-2
                                                                # and s59-t38, about 23 min

People save courses that work, so a course the rules call INVALID is a place a rule
may be wrong, or a saved course that does not finish. Zero renders.

`track_graph.check_course` runs on every v3-v5 corpus course, on a ladder of
readings, each rung after ``as is`` adding one change to the one before:

1. ``before s58-t16``: the checker as it was before s58-t16 (an app-saved baseplate
   at layer_height -0.2 refused, any tile on a pillar's top cell refused), which
   s58-t10 found shut the checker out of every app-saved course. The two refusals
   are made first, then `check_course` runs; that gives the old verdict exactly.
2. ``as is``: the checker unchanged.
3. ``unruled pieces stop``: a piece with no rule catches the marble wherever it
   enters, so a route ends there. What is left are dead ends among measured pieces.
4. ``small levels``: a SMALL_LAYER read as a LARGE_LAYER (#46; D131 assumes it).

Rungs 3 and 4 are what-ifs for reading more of the corpus, never claims about it.
A duplicate is a file whose GUID an earlier file carries (GUID 0 is no GUID and
never a duplicate); the totals count each course once. SkyTrax (v7) files parse to
another type that the checker does not read; v2 files are refused by the parser.
A course with a baseplate at layer_height 0.0 was written by traxgen, not the app.

s59-t38's rule (a launch pad above the piece beside its port) is not a rung: the
checker with it lifted is `before_s59_t38`, and both reports name every course it
changes (`--generated` counts the search's).

Prints the file totals, a table of verdicts per rung, the first reasons the last
rung still refuses courses for, every INVALID at any rung with the pieces around
its dead end, the courses no refusal stops with the pieces they hold that have no
rule, and two tests that reach past the refusals:

- rail ends: every rail end at a ruled piece's ground port, and whether the rule
  opens that side. A builder joins a rail on purpose, so an end on a closed side
  is a rule and a saved course disagreeing.
- pillar tops: per kind, level tiles and how many stand on a pillar's top cell.
"""

from __future__ import annotations

import argparse
import dataclasses
import re
import struct
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from unittest.mock import patch

from scripts.probe_corpus_rails import CORPUS, load_corpus
from traxgen.domain import Course
from traxgen.graph import PlacedTile, course_plate_positions, placed_tiles
from traxgen.parser import parse_course
from traxgen.plates import BASEPLATE_LAYER_KINDS
from traxgen.track_graph import (
    DROP_ENTRANCES,
    PIECE_RULES,
    RAIL_PORT_Y,
    Board,
    PieceRule,
    Through,
    TrackStatus,
    TrackVerdict,
    _Walk,
    check_course,
)
from traxgen.types import LayerKind, TileKind

SKYTRAX_VERSION = 7
GOALS = frozenset({TileKind.GOAL_RAIL, TileKind.GOAL_BASIN, TileKind.FINISH_TRIGGER,
                   TileKind.FINISH_ARENA, TileKind.KST_FINISH})
LEVELS = frozenset({LayerKind.LARGE_LAYER, LayerKind.SMALL_LAYER})


def stop_rule(tile: PlacedTile, entered: int | None, board: Board) -> Through:
    """A piece with no rule: entered by any side, the route ends there."""
    return Through(caught=entered is not None, accepts=entered is not None)


# Every kind without a measured rule stops the marble; measured kinds keep their rule.
STOP_RULES: Mapping[TileKind, PieceRule] = {
    **{kind: stop_rule for kind in TileKind if kind not in PIECE_RULES},
    **PIECE_RULES,
}


# --- readings of a course: each rung of the ladder -----------------------------------

def before_fixes(course: Course) -> str | None:
    """The refusal the checker made before s58-t16, or None.

    Before s58-t16 the checker refused any baseplate whose layer_height is not 0.0
    (the app saves -0.2) and any tile on a pillar's top cell (now only drop pieces).
    Made ahead of `check_course`, these give its old verdict: where neither fires, the
    old and new checker walk the same course the same way."""
    for layer in course.layer_construction_data:
        if layer.layer_kind in BASEPLATE_LAYER_KINDS and layer.layer_height != 0.0:
            return f"layer {layer.layer_id} is raised and not a level"
    tops = {(p.upper_layer_id, p.upper_cell_local_position)
            for p in course.pillar_construction_data}
    on_top = [t for t in placed_tiles(course) if (t.layer_id, t.local_pos) in tops]
    if on_top:
        return (f"a {on_top[0].kind.name} on the level cell above a pillar: the app drew such "
                "a board empty (s55-t37)")
    return None


def grounded(course: Course) -> Course:
    """Baseplates at layer_height 0, as `heights.layer_base` reads them. The checker reads
    -0.2 as the ground since s58-t16; `tower_census` still reads courses through this."""
    layers = tuple(dataclasses.replace(layer, layer_height=0.0)
                   if layer.layer_kind in BASEPLATE_LAYER_KINDS else layer
                   for layer in course.layer_construction_data)
    return dataclasses.replace(course, layer_construction_data=layers)


def small_as_large(course: Course) -> Course:
    """Every SMALL_LAYER read as a LARGE_LAYER (#46)."""
    large = LayerKind.LARGE_LAYER
    layers = tuple(dataclasses.replace(layer, layer_kind=large)
                   if layer.layer_kind is LayerKind.SMALL_LAYER else layer
                   for layer in course.layer_construction_data)
    return dataclasses.replace(course, layer_construction_data=layers)


def pillar_tops_allowed(course: Course) -> Course:
    """Pillars under a tile that is not a drop piece removed. The checker reads pillars only
    to refuse courses, so this lifts the pillar-top refusal for those tiles and nothing else.
    The checker lifts it itself since s59-t4-pillar; `tower_census` still reads courses
    through this."""
    tops = {(t.layer_id, t.local_pos) for t in placed_tiles(course) if t.kind not in DROP_ENTRANCES}
    pillars = tuple(p for p in course.pillar_construction_data
                    if (p.upper_layer_id, p.upper_cell_local_position) not in tops)
    return dataclasses.replace(course, pillar_construction_data=pillars)


def _as_is(course: Course) -> Course:
    return course


@dataclass(frozen=True)
class Rung:
    """One reading: a change to the course, the rules to check it with, and a refusal
    made before the check, if any."""

    name: str
    read: Callable[[Course], Course]
    rules: Mapping[TileKind, PieceRule]
    refuse: Callable[[Course], str | None] | None = None

    def check(self, course: Course) -> TrackVerdict:
        reason = self.refuse(course) if self.refuse is not None else None
        if reason is not None:
            return TrackVerdict(TrackStatus.UNMEASURED, reason)
        return check_course(self.read(course), self.rules)


LADDER: tuple[Rung, ...] = (
    Rung("before s58-t16", _as_is, PIECE_RULES, before_fixes),
    Rung("as is", _as_is, PIECE_RULES),
    Rung("unruled pieces stop", _as_is, STOP_RULES),
    Rung("small levels", small_as_large, STOP_RULES),
)


# --- the corpus ------------------------------------------------------------------------

@dataclass(frozen=True)
class Audited:
    """One course and its verdict on each rung of LADDER."""

    code: str
    course: Course
    verdicts: tuple[TrackVerdict, ...]


@dataclass(frozen=True)
class Corpus:
    """Every file in the corpus, sorted into what the checker can read and what it cannot."""

    files: int
    courses: tuple[Audited, ...]  # each course once
    duplicates: tuple[tuple[str, str], ...]  # (file, the earlier file with its GUID)
    skytrax: tuple[str, ...]
    refused: tuple[tuple[str, int], ...]  # (file, save version)
    generated: tuple[str, ...]  # traxgen's own uploads: a baseplate at 0.0
    disagreeing: tuple[str, ...]  # duplicates whose verdicts differ from their twin's


def audit(course: Course, ladder: Sequence[Rung] = LADDER) -> tuple[TrackVerdict, ...]:
    """The course's verdict on each rung."""
    return tuple(rung.check(course) for rung in ladder)


def is_generated(course: Course) -> bool:
    """traxgen writes baseplates at layer_height 0.0; the app at -0.2."""
    return any(la.layer_kind in BASEPLATE_LAYER_KINDS and la.layer_height == 0.0
               for la in course.layer_construction_data)


def read_corpus(root: Path = CORPUS, ladder: Sequence[Rung] = LADDER) -> Corpus:
    """Audit every course under `root`, each GUID once."""
    paths = sorted(root.glob("*.course"))
    parsed = dict(load_corpus(root))
    skytrax, refused = [], []
    for path in paths:
        if path.stem not in parsed:
            version = struct.unpack_from("<I", path.read_bytes(), 16)[0]
            (skytrax.append(path.stem) if version == SKYTRAX_VERSION
             else refused.append((path.stem, version)))
    first: dict[int, Audited] = {}
    courses: list[Audited] = []
    duplicates, disagreeing, generated = [], [], []
    for code, course in parsed.items():
        entry = Audited(code, course, audit(course, ladder))
        guid = course.header.guid
        if guid and guid in first:
            twin = first[guid]
            duplicates.append((code, twin.code))
            if [v.status for v in entry.verdicts] != [v.status for v in twin.verdicts]:
                disagreeing.append(code)
            continue
        if guid:
            first[guid] = entry
        if is_generated(course):
            generated.append(code)
        courses.append(entry)
    return Corpus(len(paths), tuple(courses), tuple(duplicates), tuple(skytrax),
                  tuple(refused), tuple(generated), tuple(disagreeing))


# --- reading the verdicts --------------------------------------------------------------

def category(reason: str) -> str:
    """A reason with its numbers and piece names blanked, so reasons group."""
    reason = re.sub(r"\(-?\d+, -?\d+\)", "(y, x)", reason)
    reason = re.sub(r"-?\d+(\.\d+)?", "N", reason)
    return re.sub(r"\b[A-Z][A-Z0-9_]{2,}\b", "KIND", reason)


def refused_before_walk(verdict: TrackVerdict) -> bool:
    """UNMEASURED for a whole-course reason, decided before any route is walked."""
    return verdict.status is TrackStatus.UNMEASURED and verdict.at is None


def detail(reason: str) -> str:
    """A reason with cells and layer ids blanked, piece names and heights kept."""
    reason = re.sub(r"\(-?\d+, -?\d+\)", "(y, x)", reason)
    return re.sub(r"layer \d+", "layer N", reason)


def unruled(course: Course) -> frozenset[TileKind]:
    return frozenset(t.kind for t in placed_tiles(course)) - PIECE_RULES.keys()


def through_gates(
    courses: Iterable[Audited], rung: int = -1
) -> list[tuple[Audited, frozenset[TileKind]]]:
    """Courses no whole-course refusal stops on `rung`, with the pieces they hold that have
    no rule. With STOP_RULES these are the only courses a new piece rule could make checkable."""
    return [(a, unruled(a.course)) for a in courses if not refused_before_walk(a.verdicts[rung])]


@dataclass(frozen=True)
class RailEnd:
    """A rail end at a ground port of a piece with a rule, and whether the rule opens that side."""

    code: str
    kind: TileKind
    piece_side: int  # in the piece's own frame
    open: bool


def open_sides(tile: PlacedTile, board: Board) -> frozenset[int]:
    """World sides the piece's rule lets a marble in or out by."""
    rule = PIECE_RULES[tile.kind]
    sides = set(rule(tile, None, board).exits)
    for side in range(6):
        through = rule(tile, side, board)
        if through.accepts:
            sides.add(side)
            sides |= through.exits
    return frozenset(s for s in sides if 0 <= s < 6)


def rail_ends(code: str, course: Course) -> list[RailEnd]:
    """Every rail end, of any rail kind, at a ground port of a lone tile with a rule.

    A rail end names its layer and cell (s55-t38); a cell whose tile stands on others,
    or an end on a tower, is skipped. Rails are joins a builder made on purpose, so an
    end on a side the rule calls closed is a place the rule and a saved course disagree."""
    board = Board(frozenset(course_plate_positions(course)))
    lone = {}
    for layer in course.layer_construction_data:
        for cell in layer.cell_construction_datas:
            if not cell.tree_node_data.children:
                lone[(layer.layer_id, cell.local_hex_position)] = cell.tree_node_data
    tiles = {(t.layer_id, t.local_pos): t for t in placed_tiles(course)
             if (t.layer_id, t.local_pos) in lone}
    out = []
    for rail in course.rail_construction_data:
        for end in (rail.exit_1_identifier, rail.exit_2_identifier):
            tile = tiles.get((end.retainer_id, end.cell_local_hex_pos))
            if tile is None or tile.kind not in PIECE_RULES:
                continue
            if abs(end.exit_local_pos_y - RAIL_PORT_Y) > 0.01:
                continue
            world = (2 - end.side_hex_rot) % 6  # the format's edge s faces (2 - s) % 6 (s52-t9)
            out.append(RailEnd(code, tile.kind, (world - tile.hex_rotation) % 6,
                               world in open_sides(tile, board)))
    return out


def rail_end_table(ends: Iterable[RailEnd]) -> dict[TileKind, tuple[Counter, Counter]]:
    """Per kind: rail ends by piece side on open sides, and on closed ones."""
    table: dict[TileKind, tuple[Counter, Counter]] = {}
    for e in ends:
        opened, closed = table.setdefault(e.kind, (Counter(), Counter()))
        (opened if e.open else closed)[e.piece_side] += 1
    return table


def pillar_tops(courses: Iterable[Audited]) -> dict[TileKind, tuple[int, int]]:
    """Per kind, tiles on level cells and how many of them stand on a pillar's top cell."""
    on_level: Counter = Counter()
    on_top: Counter = Counter()
    for a in courses:
        tops = {(p.upper_layer_id, p.upper_cell_local_position)
                for p in a.course.pillar_construction_data}
        for t in placed_tiles(a.course):
            if t.layer_kind in LEVELS:
                on_level[t.kind] += 1
                on_top[t.kind] += (t.layer_id, t.local_pos) in tops
    return {k: (on_level[k], on_top[k]) for k in on_level}


def describe(a: Audited, rung: int) -> str:
    """An INVALID course: what it holds, and what stands around its dead end."""
    course, verdict = a.course, a.verdicts[rung]
    tiles = list(placed_tiles(course))
    kinds = Counter(t.kind.name for t in tiles)
    goals = sum(n for k, n in kinds.items() if TileKind[k] in GOALS)
    lines = [
        f"{a.code} '{course.meta_data.title}' v{int(course.header.version)}: {verdict.reason}",
        f"  {len(tiles)} tiles, {goals} goal(s), {kinds.get('STARTER', 0)} STARTER, "
        f"{len(course.rail_construction_data)} rails, "
        f"{len(course.pillar_construction_data)} pillars; "
        f"{', '.join(f'{k} {n}' for k, n in kinds.most_common())}",
    ]
    if verdict.at is not None:
        at = verdict.at.cell
        lines.append(f"  at cell ({at.y}, {at.x}) entering by side {verdict.at.side}, "
                     f"height {verdict.at.height}")
        for t in tiles:
            if t.world_pos.distance_to(at) <= 1:
                where = "here" if t.world_pos == at else f"d{_direction(at, t.world_pos)}"
                lines.append(f"    {where}: {t.kind.name} r{t.hex_rotation} on {t.layer_kind.name}"
                             f" layer {t.layer_id}")
    return "\n".join(lines)


def _direction(origin, other) -> int:
    for side in range(6):
        if origin.neighbor(side) == other:
            return side
    return -1


# --- output ----------------------------------------------------------------------------

def report(corpus: Corpus, ladder: Sequence[Rung] = LADDER) -> str:
    courses = corpus.courses
    app = [a for a in courses if a.code not in corpus.generated]
    lines = [
        f"{corpus.files} files: {len(courses) + len(corpus.duplicates)} parsed, "
        f"{len(corpus.duplicates)} of them duplicates of "
        f"{len({twin for _, twin in corpus.duplicates})} courses by GUID "
        f"({len(corpus.disagreeing)} with verdicts unlike their twin's); "
        f"{len(corpus.skytrax)} SkyTrax (v7), which the checker does not read; "
        f"{len(corpus.refused)} refused by the parser "
        f"(versions {dict(Counter(v for _, v in corpus.refused))})",
        f"{len(courses)} courses checked: {len(app)} saved by the app, "
        f"{len(corpus.generated)} made by traxgen ({', '.join(corpus.generated)})",
        "",
        f"{'rung':22} {'VALID':>6} {'INVALID':>8} {'UNMEASURED':>11}   (app-saved courses)",
    ]
    for i, rung in enumerate(ladder):
        c = Counter(a.verdicts[i].status for a in app)
        lines.append(f"{rung.name:22} {c[TrackStatus.VALID]:6} {c[TrackStatus.INVALID]:8} "
                     f"{c[TrackStatus.UNMEASURED]:11}")
    if len(ladder) > 1:
        moved = [a for a in app if a.verdicts[0].status is not a.verdicts[1].status]
        lines.append(f"'{ladder[0].name}' to '{ladder[1].name}', {len(moved)} changed: " + (
            ", ".join(f"{a.code} {a.verdicts[0].status.name} -> {a.verdicts[1].status.name}"
                      for a in moved) or "none"))
    steps = PadSteps()
    for a in app:
        steps.add("app-saved", a.code, a.course)
    lines += steps.lines() or ["app-saved: s59-t38's rule fires on none"]
    last = len(ladder) - 1
    lines += ["", f"first whole-course refusals on '{ladder[last].name}', most common forms:"]
    refused = [a.verdicts[last].reason for a in app if refused_before_walk(a.verdicts[last])]
    for cat, n in Counter(category(r) for r in refused).most_common(15):
        forms = Counter(detail(r) for r in refused if category(r) == cat).most_common(4)
        lines.append(f"  {n:4}  {cat}")
        if len(forms) > 1 or forms[0][0] != cat:
            lines.append("        " + "; ".join(f"{f} {k}" for f, k in forms))
    walk = Counter(detail(a.verdicts[last].reason) for a in app
                   if a.verdicts[last].status is TrackStatus.UNMEASURED and a.verdicts[last].at)
    lines += [f"  {n:4}  {r} (in the walk)" for r, n in walk.most_common()]
    for i, rung in enumerate(ladder):
        invalid = [a for a in app if a.verdicts[i].status is TrackStatus.INVALID]
        new = [a for a in invalid if i == 0 or a.verdicts[i - 1].status is not TrackStatus.INVALID]
        if new:
            lines += ["", f"INVALID from '{rung.name}' on ({len(new)}):"]
            lines += [describe(a, i) for a in new]
    lines += ["", f"VALID on '{ladder[last].name}': "
              f"{', '.join(a.code for a in app if a.verdicts[last].status is TrackStatus.VALID)}"]
    passing = through_gates(app, last)
    lines += ["", f"courses no whole-course refusal stops on '{ladder[last].name}' "
              f"({len(passing)}), with the pieces they hold that have no rule:"]
    lines += [f"  {a.code} {a.verdicts[last].status.name}: "
              f"{', '.join(sorted(k.name for k in kinds)) or 'none'}" for a, kinds in passing]
    held = Counter(k for a in app for k in unruled(a.course))
    lines += ["", "pieces without a rule, by app-saved courses holding them: "
              + ", ".join(f"{k.name} {n}" for k, n in held.most_common(12))]
    ends = [e for a in app for e in rail_ends(a.code, a.course)]
    lines += ["", f"rail ends at a ruled piece's ground port, {len(ends)} in "
              f"{len({e.code for e in ends})} app-saved courses: open / closed by the rule, "
              "closed ones by piece side"]
    for kind, (opened, closed) in sorted(rail_end_table(ends).items(), key=lambda kv: kv[0].name):
        lines.append(f"  {kind.name:24} {sum(opened.values()):6} {sum(closed.values()):6}  "
                     f"{dict(sorted(closed.items()))}")
    lines += ["", "tiles on level cells, and on a pillar's top cell (app-saved):"]
    table = pillar_tops(app)
    for kind, (total, top) in sorted(table.items(), key=lambda kv: -kv[1][0])[:12]:
        lines.append(f"  {kind.name:24} {total:6} {top:6}  {top / total:.2f}")
    for kind in DROP_ENTRANCES:
        total, top = table.get(kind, (0, 0))
        lines.append(f"  {kind.name:24} {total:6} {top:6}  {top / total if total else 0:.2f}"
                     "  (drop piece)")
    return "\n".join(lines)


# --- what deliver's verdicts rest on ---------------------------------------------------

def generated_courses(max_middle: int = 3) -> Iterator[tuple[str, str, Course]]:
    """(source, name, course): every search candidate at deliver's default depth (rails,
    one rail, levels, the standard square), then every labelled run on disk."""
    from scripts.score_trail_maps import labelled_runs
    from traxgen.boards import STANDARD_SQUARE
    from traxgen.inventory import PRO_VERTICAL_STARTER_SET
    from traxgen.route_search import _candidates, _plates, course_of

    plates = _plates(STANDARD_SQUARE)
    for route in _candidates(PRO_VERTICAL_STARTER_SET, plates, max_middle, True, 1, 0, True):
        yield "search", repr(route.tiles), course_of(route, plate_offsets=STANDARD_SQUARE)
    for run in labelled_runs():
        yield "labelled", f"{run.source}/{run.name}", parse_course(run.course.read_bytes())


def before_s59_t38(course: Course) -> TrackVerdict:
    """The checker before s59-t38: a launch pad above the piece beside its port read
    UNMEASURED wherever a route crossed there, whatever that piece's side."""
    with patch.object(_Walk, "_pad_step", lambda *_: None):
        return check_course(course)


def pad_step_verdicts(course: Course) -> tuple[TrackVerdict, TrackVerdict] | None:
    """The verdict before s59-t38 and since, or None where its rule never fired: a walk in
    which `_pad_step` answers None everywhere is the old walk, step for step."""
    fired = False
    pad_step = _Walk._pad_step

    def watched(walk: _Walk, *args: object) -> bool | None:
        nonlocal fired
        answer = pad_step(walk, *args)
        fired = fired or answer is not None
        return answer

    with patch.object(_Walk, "_pad_step", watched):
        since = check_course(course)
    return (before_s59_t38(course), since) if fired else None


@dataclass
class PadSteps:
    """What s59-t38's rule changes, course by course: per source, its courses the rule fires
    on, by their status before and since; and the changed courses listed."""

    moved: dict[str, Counter] = field(default_factory=dict)
    listed: list[str] = field(default_factory=list)

    def add(self, source: str, name: str, course: Course, listed: bool = True) -> None:
        pair = pad_step_verdicts(course)
        if pair is None:
            return
        old, new = (v.status.name for v in pair)
        self.moved.setdefault(source, Counter())[(old, new)] += 1
        if old != new and listed:
            self.listed.append(f"  {source} {name}: {old} -> {new} ({pair[1].reason})")

    def lines(self) -> list[str]:
        out = []
        for source, tally in self.moved.items():
            moves = {k: n for k, n in sorted(tally.items()) if k[0] != k[1]}
            text = "; ".join(f"{old} -> {new} {n}" for (old, new), n in moves.items())
            out.append(f"{source}: s59-t38's rule fires on {tally.total()}, changes "
                       f"{sum(moves.values())}{': ' + text if text else ''}")
        return [*out, *self.listed]


def generated_report(
    courses: Iterable[tuple[str, str, Course]], before: Rung = LADDER[0], after: Rung = LADDER[1]
) -> str:
    """Per source, how many courses, how many `before`'s refusal fires on, and every course
    whose verdict differs between the two rungs; then what s59-t38's rule changes.

    The rungs read and rule alike and only `before` refuses, so a course it does not refuse
    gets one verdict from both, and is not checked: there are millions of search candidates.
    s59-t38's rule is watched on every course (`pad_step_verdicts`); a search course it
    changes is counted, any other is listed."""
    assert before.read is after.read and before.rules is after.rules and after.refuse is None
    assert before.refuse is not None
    counts: dict[str, Counter] = {}
    changed = []
    steps = PadSteps()
    for source, name, course in courses:
        tally = counts.setdefault(source, Counter())
        tally["courses"] += 1
        steps.add(source, name, course, listed=source != "search")
        if before.refuse(course) is None:
            continue
        tally["refused"] += 1
        new = after.check(course).status
        if new is not TrackStatus.UNMEASURED:
            changed.append(f"  {source} {name}: UNMEASURED -> {new.name}")
    lines = [f"{source}: {t['courses']} courses, '{before.name}' refuses {t['refused']}"
             for source, t in counts.items()]
    return "\n".join([*lines, f"{len(changed)} changed from '{before.name}' to '{after.name}'",
                      *changed, *steps.lines()])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=CORPUS)
    parser.add_argument("--generated", action="store_true",
                        help="search candidates and labelled runs, first two rungs (minutes)")
    args = parser.parse_args(argv)
    if args.generated:
        print(generated_report(generated_courses()))
        return 0
    print(report(read_corpus(args.root)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
