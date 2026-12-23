"""What every test shares: search results built once per test process (s57-t16), and a
check that no test leaves the trail reader changed (s59-t80).

A session-scoped fixture runs the first time a test asks for it and hands the same
result to every later test that asks. With pytest-xdist each worker is its own process,
so "once" means once per worker that needs it. Each result is a tuple of frozen
`Route`s, so a test cannot change what another test sees.

An autouse fixture runs around every test without being asked for: the part before its
`yield` runs before the test, the part after it once the test and its other fixtures are
done. `reader_left_as_found` is one.

Path: traxgen/tests/conftest.py
"""

from __future__ import annotations

import sys
from collections.abc import Iterator
from typing import Any, NamedTuple

import pytest

import traxgen
import traxgen.trail as trail
from traxgen import ring_board
from traxgen.boards import STANDARD_SQUARE
from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.route_search import Route, search


@pytest.fixture(scope="session")
def depth_2_routes() -> tuple[Route, ...]:
    """Every VALID route on Colby's set with up to two middle pieces, in walk order."""
    return tuple(search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=2))


@pytest.fixture(scope="session")
def depth_1_routes() -> tuple[Route, ...]:
    """Every VALID flat route with up to one middle piece, in walk order."""
    return tuple(search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1))


@pytest.fixture(scope="session")
def depth_1_rail_routes() -> tuple[Route, ...]:
    """Every VALID route with up to one middle piece when rails are allowed, in walk order:
    flat ones, rails down and the cannon's climb."""
    return tuple(
        search(PRO_VERTICAL_STARTER_SET, plate_offsets=STANDARD_SQUARE, max_middle=1, rails=True)
    )


# --- The trail reader is the grader: no test may leave it changed (s59-t80) -----------
#
# `traxgen.trail` takes its map and its cuts from module-level values. A test, or a script
# a test calls, that sets one or reloads the module changes the grader for every test
# after it in the same process, and which tests those are depends on the order the files
# ran in.


class _Reader(NamedTuple):
    """What the trail reader is at one moment."""

    names: dict[str, object]  # each module-level name of traxgen.trail and what it holds
    dicts: dict[str, dict[Any, Any]]  # a copy of each of those that is a dict
    loaded: Any  # the module Python has loaded as traxgen.trail
    screen: Any  # ring_board's cell-to-screen map, which the reader places cells by


def _reader() -> _Reader:
    """The reader as it is now. Names Python keeps for itself are left out: `__spec__`
    and the like, and `__warningregistry__`, which appears the first time the module warns."""
    names = {n: v for n, v in vars(trail).items() if not n.startswith("__")}
    return _Reader(
        names,
        {n: dict(v) for n, v in names.items() if isinstance(v, dict)},
        sys.modules.get("traxgen.trail"),
        ring_board.STANDARD_SQUARE_SCREEN,
    )


def _changes(was: _Reader, now: _Reader) -> list[str]:
    """What differs between two readings, in words for the failure message.

    A name must hold the very same object, not an equal one: after a reload the reader's
    classes and enum members are look-alikes that code holding the old ones no longer
    matches. A value that changed is shown; look-alikes are counted and named. A dict is
    also compared with its copy, since it can be edited where it is."""
    gone = object()
    out, replaced = [], []
    for n in sorted(was.names.keys() | now.names.keys()):
        a, b = was.names.get(n, gone), now.names.get(n, gone)
        if a is b:
            continue
        if a is gone or b is gone:
            out.append(f"trail.{n} was {'added' if a is gone else 'removed'}")
        elif callable(a) or callable(b) or a == b:
            replaced.append(n)
        else:
            out.append(f"trail.{n}: {a!r} -> {b!r}")
    out += [
        f"trail.{n} edited in place: {kept!r} -> {was.names[n]!r}"
        for n, kept in was.dicts.items()
        if was.names[n] != kept
    ]
    if now.loaded is not was.loaded:
        out.append("Python has another module loaded as traxgen.trail")
    if now.screen is not was.screen:
        same = now.screen == was.screen
        how = "an equal copy, as after a reload" if same else f"{was.screen!r} -> {now.screen!r}"
        out.append(f"ring_board.STANDARD_SQUARE_SCREEN: {how}")
    if replaced:
        some = ", ".join(replaced[:8]) + (", ..." if replaced[8:] else "")
        out.append(f"{len(replaced)} names of trail hold new objects, as after a reload: {some}")
    return out


def _put_back(was: _Reader) -> None:
    """Make the reader what `was` recorded."""
    names = vars(trail)
    for n in [n for n in names if not n.startswith("__") and n not in was.names]:
        del names[n]
    names.update(was.names)
    for n, kept in was.dicts.items():
        live: Any = was.names[n]
        live.clear()
        live.update(kept)
    sys.modules["traxgen.trail"] = traxgen.trail = was.loaded
    ring_board.STANDARD_SQUARE_SCREEN = was.screen


@pytest.fixture(autouse=True)
def reader_left_as_found(request: pytest.FixtureRequest) -> Iterator[None]:
    """Fail the test, by name, if the trail reader is not what it was before the test.

    pytest shows it as an ERROR at the test's teardown, because the test's own body has
    already passed or failed by then. A `monkeypatch` of the reader is fine: pytest undoes
    it before this looks. After a leak the reader is put back, so the leaking test fails
    alone and the tests after it are still graded by the reader the run started with."""
    was = _reader()
    yield
    changes = _changes(was, _reader())
    if changes:
        _put_back(was)
        pytest.fail(
            f"{request.node.nodeid} left the trail reader changed: " + "; ".join(changes),
            pytrace=False,
        )
