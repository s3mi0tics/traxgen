"""Search results that several tests read, built once per test process (s57-t16).

A session-scoped fixture runs the first time a test asks for it and hands the same
result to every later test that asks. With pytest-xdist each worker is its own process,
so "once" means once per worker that needs it. Each result is a tuple of frozen
`Route`s, so a test cannot change what another test sees.

Path: traxgen/tests/conftest.py
"""

from __future__ import annotations

import pytest

from traxgen.inventory import PRO_VERTICAL_STARTER_SET
from traxgen.plates import STANDARD_SQUARE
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
