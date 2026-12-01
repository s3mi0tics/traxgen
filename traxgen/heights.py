"""How high each tile stands, in small stackers above the baseplate (s55-t4, s55-t12).

Path: traxgen/heights.py

A tile stands on its parent: its own `height_in_small_stacker` above the
parent's top, which is the parent's height, plus TOWER_SMALL for a stacker
tower (docs/refs/tree-node-height-semantics.md). A layer above the baseplates
adds its `layer_height` (5.04 = 14 small on a LARGE_LAYER); baseplates count as
0 whether the file says 0.0 (generated) or -0.2 (app-saved). STACKER and
STACKER_SMALL are never tree nodes: they are the height a tile stands on
(2 and 1 small stackers).
"""

from __future__ import annotations

from collections.abc import Iterator

from traxgen.domain import Course
from traxgen.types import TileKind

Cell = tuple[int, int]

# A stacker tower is 14 small stackers tall.
TOWER_SMALL = 14
TOWERS = frozenset({TileKind.STACKER_TOWER_CLOSED, TileKind.STACKER_TOWER_OPENED})
SMALL_HEIGHT = 0.36  # one small stacker, in the format's layer_height units


def tile_heights(course: Course) -> Iterator[tuple[TileKind, Cell, int]]:
    """Every tile's kind, world cell and height in small stackers above the baseplate."""
    for layer in course.layer_construction_data:
        base = (
            0 if layer.layer_kind.name.startswith("BASE")
            else round(layer.layer_height / SMALL_HEIGHT)
        )
        for cell in layer.cell_construction_datas:
            world = layer.world_hex_position + cell.local_hex_position
            stack = [(cell.tree_node_data, base)]
            while stack:
                node, below = stack.pop()
                data = node.construction_data
                height = below + data.height_in_small_stacker
                yield data.kind, (world.y, world.x), height
                top = height + (TOWER_SMALL if data.kind in TOWERS else 0)
                stack.extend((child, top) for child in node.children)
