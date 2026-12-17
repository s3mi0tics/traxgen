# Path: scripts/switch_guard_census.py
"""Deliver's candidates that D104's old guard refused, and what the checker says of them now.

Until s59-t5 the checker refused every course with a switch whose launch pad
releases more than one marble. Now it refuses only where a second marble
reaches a switch (`track_graph.SECOND_MARBLE`), and checks the rest, which
carry the *switch, one marble* mark. So the old guard's courses are the ones
refused that way plus the marked ones.

    uv run python -m scripts.switch_guard_census [--max-pieces 3]

re-runs the route search's candidates at deliver's defaults (vertical starter
set, standard square, up to 3 middle pieces, no rails, no levels) and prints
the counts beside s58-t48's, taken before the change, at that depth.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field

from traxgen.boards import STANDARD_SQUARE
from traxgen.domain import Course
from traxgen.inventory import PRO_VERTICAL_STARTER_SET, Inventory
from traxgen.route_search import _candidates, _plates, course_of
from traxgen.track_graph import SECOND_MARBLE, SWITCH_KINDS, TrackStatus, check_course
from traxgen.validator import Severity, validate

DELIVER_MAX_PIECES = 3

# s58-t48's census at deliver's depth, before the change: `check_course`'s
# answers, and its state search's on the 2,584 the guard refused (its report).
S58_T48 = {
    "switch": 212_776,
    "unmarked VALID": 210_192,
    "old guard": 2_584,
    "VALID": 1_346,
    "validate": 1_345,
    "INVALID": 1_238,
}


@dataclass
class Census:
    """What the checker says of courses holding a switch, split by D104's old guard."""

    switch_courses: int = 0
    unmarked: Counter[TrackStatus] = field(default_factory=Counter)
    refused: int = 0
    marked: Counter[TrackStatus] = field(default_factory=Counter)
    marked_valid_passing_validate: int = 0

    @property
    def old_guard(self) -> int:
        """The courses the old guard refused: refused now, or marked."""
        return self.refused + sum(self.marked.values())


def switch_courses(max_pieces: int = DELIVER_MAX_PIECES) -> Iterator[Course]:
    """The route search's candidates holding a switch, at deliver's defaults otherwise."""
    for route in _candidates(PRO_VERTICAL_STARTER_SET, _plates(STANDARD_SQUARE), max_pieces):
        if any(kind in SWITCH_KINDS for kind, _, _ in route.tiles):
            yield course_of(route, plate_offsets=STANDARD_SQUARE)


def count(courses: Iterable[Course], inventory: Inventory = PRO_VERTICAL_STARTER_SET) -> Census:
    """Check each course and count it; a marked VALID one is also held to `inventory`."""
    census = Census()
    for course in courses:
        census.switch_courses += 1
        verdict = check_course(course)
        if verdict.status is TrackStatus.UNMEASURED and verdict.reason.startswith(SECOND_MARBLE):
            census.refused += 1
        elif verdict.switch_one_marble:
            census.marked[verdict.status] += 1
            if verdict.status is TrackStatus.VALID and not any(
                v.severity is Severity.ERROR for v in validate(course, inventory)
            ):
                census.marked_valid_passing_validate += 1
        else:
            census.unmarked[verdict.status] += 1
    return census


def report(census: Census, with_s58: bool) -> list[str]:
    """The census as lines, each with s58-t48's figure where it has one."""

    def line(n: int, label: str, key: str | None = None) -> str:
        then = f"  (s58-t48: {S58_T48[key]:,})" if with_s58 and key else ""
        return f"{n:9,}  {label}{then}"

    lines = [line(census.switch_courses, "candidates holding a switch", "switch")]
    for status in TrackStatus:
        key = "unmarked VALID" if status is TrackStatus.VALID else None
        lines.append(line(census.unmarked[status], f"  unmarked, {status.name}", key))
    lines += [
        line(census.old_guard, "  refused by D104's old guard", "old guard"),
        line(census.refused, "    refused now: a second marble reaches a switch"),
        line(sum(census.marked.values()), "    marked switch, one marble"),
    ]
    for status in TrackStatus:
        key = status.name if status is not TrackStatus.UNMEASURED else None
        lines.append(line(census.marked[status], f"      {status.name}", key))
    lines.append(line(
        census.marked_valid_passing_validate, "        of the VALID, validate passes too",
        "validate",
    ))
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--max-pieces", type=int, default=DELIVER_MAX_PIECES)
    args = parser.parse_args(argv)
    census = count(switch_courses(args.max_pieces))
    print("\n".join(report(census, with_s58=args.max_pieces == DELIVER_MAX_PIECES)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
