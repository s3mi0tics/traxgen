"""How high each tile stands, in small stackers above the baseplate (s55-t4, s55-t12, s55-t56).

Path: traxgen/heights.py

A tile stands on its parent: its own `height_in_small_stacker` above the
parent's top, which is the parent's height, plus TOWER_SMALL for a stacker
tower (docs/refs/tree-node-height-semantics.md). A layer above the baseplates
adds its `layer_height` (5.04 = 14 small on a LARGE_LAYER), and a tile on one
stands LEVEL_RAISE more (s55-t39, t52, t61); baseplates count as 0 whether the
file says 0.0 (generated) or -0.2 (app-saved). STACKER and
STACKER_SMALL are never tree nodes: they are the height a tile stands on
(2 and 1 small stackers).

`node_heights` is the one home for this arithmetic. It keeps each tile's layer,
cell and tree node, which the validator needs to resolve a rail end by retainer;
`tile_heights` is its world-cell view.

`LengthRule` is what those heights decide for a STRAIGHT rail: whether the app
draws it, from the length between its two ports (s58-t21, s58-t47).
"""

from __future__ import annotations

import math
from collections.abc import Iterator
from dataclasses import dataclass

from traxgen.domain import (
    CellConstructionData,
    Course,
    LayerConstructionData,
    TileTowerTreeNodeData,
)
from traxgen.plates import BASEPLATE_LAYER_KINDS
from traxgen.types import TileKind

Cell = tuple[int, int]

# A stacker tower is 14 small stackers tall.
TOWER_SMALL = 14
TOWERS = frozenset({TileKind.STACKER_TOWER_CLOSED, TileKind.STACKER_TOWER_OPENED})
SMALL_HEIGHT = 0.36  # one small stacker, in the format's layer_height units
# A tile on a transparent level (LARGE_LAYER or SMALL_LAYER) stands one small
# stacker above the level's rounded `layer_height`. The corpus pins it from both
# sides (s55-t39: it clears six rails one past their limit onto a level, and 47
# rails falling from one sit exactly at it), and a rail of 6 by the old reading
# onto a level was drawn and carried live (s55-t52, 38OYU2XAEC).
LEVEL_RAISE = 1


@dataclass(frozen=True, slots=True)
class NodeHeight:
    """One tile tree node, where it sits, and its height in small stackers above the baseplate."""

    layer: LayerConstructionData
    cell: CellConstructionData
    node: TileTowerTreeNodeData
    height: int

    @property
    def kind(self) -> TileKind:
        """The tile's kind."""
        return self.node.construction_data.kind

    @property
    def world_cell(self) -> Cell:
        """The tile's world cell, as (y, x)."""
        world = self.layer.world_hex_position + self.cell.local_hex_position
        return (world.y, world.x)


def layer_base(layer: LayerConstructionData) -> int:
    """A layer's surface in small stackers: 0 for a baseplate, else its rounded `layer_height`.
    What a pillar spans to; a tile on the layer stands at `tile_base`."""
    if layer.layer_kind in BASEPLATE_LAYER_KINDS:
        return 0
    return round(layer.layer_height / SMALL_HEIGHT)


def tile_base(layer: LayerConstructionData) -> int:
    """Where a root tile on `layer` stands, in small stackers: the layer's surface, plus
    LEVEL_RAISE on a level. The one home for the raise."""
    if layer.layer_kind in BASEPLATE_LAYER_KINDS:
        return 0
    return layer_base(layer) + LEVEL_RAISE


def node_heights(course: Course) -> Iterator[NodeHeight]:
    """Every tile tree node with its layer, cell and height in small stackers."""
    for layer in course.layer_construction_data:
        base = tile_base(layer)
        for cell in layer.cell_construction_datas:
            stack = [(cell.tree_node_data, base)]
            while stack:
                node, below = stack.pop()
                data = node.construction_data
                height = below + data.height_in_small_stacker
                yield NodeHeight(layer, cell, node, height)
                top = height + (TOWER_SMALL if data.kind in TOWERS else 0)
                stack.extend((child, top) for child in node.children)


def tile_heights(course: Course) -> Iterator[tuple[TileKind, Cell, int]]:
    """Every tile's kind, world cell and height in small stackers above the baseplate."""
    for n in node_heights(course):
        yield n.kind, n.world_cell, n.height


# --- Which STRAIGHT rails the app draws (s58-t21, s58-t47) ---------------------------
#
# A STRAIGHT rail comes in three lengths: short, medium and long, one, two and three
# cells flat. The app draws one wherever the straight-line distance between its two
# ports fits one of them. Ports sit on facing cell edges, so a rail whose ends are
# `cells` apart spans `cells - 1` cells flat. A drop cap cannot fit what the app does:
# over 2 cells it draws drops 21, 22 and 35 and not 6 or 34, and over 3 cells 28 and
# not 8 or 27 (s58-t47). This rule fits all 39 rails seen live.
#
# The live rails allow RAIL_CELL from 12.075 to 12.647 (s58-t47). RAIL_CELL 12.1 with
# RAIL_STRETCH 1.08 is s58-t21's point with only the cell moved. The edge board
# `9JFXHJKODZ` decides it: if it draws (2, 36) and (3, 29), the cell is 12.5 with
# RAIL_STRETCH 1.01 and RAIL_COMPRESS 0.63 instead.
RAIL_CELL = 12.1  # a cell's width, in small stackers
RAIL_STRETCH = 1.08  # how much longer than its flat length a rail may reach
RAIL_COMPRESS = 0.0  # how much shorter
RAIL_SPANS = (1, 2, 3)  # short, medium, long: cells spanned flat, port to port
_EPS = 1e-6  # float noise: a vertical cannon's port puts a rail at 20.9999998


@dataclass(frozen=True, slots=True)
class LengthRule:
    """A STRAIGHT rail is drawn when its port-to-port length lies from `span * cell -
    compress` to `span * cell + stretch` for a span of 1, 2 or 3 (short, medium, long)."""

    cell: float
    stretch: float
    compress: float = 0.0

    def port_length(self, cells: int, drop: float) -> float:
        """Port to port, in small stackers, for ends `cells` apart and `drop` apart in height."""
        return math.hypot((cells - 1) * self.cell, drop)

    def nearest(self, cells: int, drop: float) -> tuple[int, float]:
        """The span (1, 2, 3) whose length is nearest the rail's, and the rail's length minus it."""
        length = self.port_length(cells, drop)
        span = min(RAIL_SPANS, key=lambda k: abs(length - k * self.cell))
        return span, length - span * self.cell

    def draws(self, cells: int, drop: float) -> bool:
        """True if the app draws a STRAIGHT rail with ends `cells` apart and `drop` apart."""
        _, off = self.nearest(cells, drop)
        return -self.compress - _EPS <= off <= self.stretch + _EPS


STRAIGHT_RAIL = LengthRule(cell=RAIL_CELL, stretch=RAIL_STRETCH, compress=RAIL_COMPRESS)
