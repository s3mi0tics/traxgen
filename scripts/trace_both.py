"""Trace oracle (v7) and fixture (v4) through metadata. Compare post-metadata bytes.

Path: traxgen/scripts/trace_both.py
"""
from enum import IntEnum
from pathlib import Path

from traxgen import types


class ExtendedCourseSaveDataVersion(IntEnum):
    INITIAL_LAUNCH = 100101
    RAIL_REWORK_2018 = 100201
    PERSISTENCE_REFACTOR_2019 = 1
    ZIPLINE_ADDED_2019 = 2
    PRO_2020 = 3
    POWER_2022 = 4
    LIGHT_STONES_2023 = 5
    UNKNOWN_6 = 6
    UNKNOWN_7 = 7

types.CourseSaveDataVersion = ExtendedCourseSaveDataVersion

# These imports must follow the patch above: reloading picks up the extended enum.
import importlib  # noqa: E402

import traxgen.domain  # noqa: E402
import traxgen.parser  # noqa: E402

importlib.reload(traxgen.domain)
importlib.reload(traxgen.parser)

from traxgen.parser import Reader  # noqa: E402  (after the reload, on purpose)


def trace(bytes_data, label):
    r = Reader(bytes_data)
    guid = r.read_u128()
    version = r.read_u32()
    _ts = r.read_u64()  # timestamp: read to advance, not printed
    title = r.read_string()
    order = r.read_s32()
    kind = r.read_u8()
    obj = r.read_u8()
    diff = r.read_u32()
    comp = r.read_u8()

    print(f"=== {label} ===")
    print(f"  guid={guid}")
    print(
        f"  version={version} title={title!r} order={order} kind={kind}"
        f" obj={obj} diff={diff} comp={comp}"
    )
    print(f"  metadata ends at pos=0x{r.pos:04x}")
    print("  next 40 bytes raw:")
    for i in range(min(40, len(bytes_data) - r.pos)):
        b = bytes_data[r.pos + i]
        print(f"    +{i:2d} (abs 0x{r.pos+i:04x}): 0x{b:02x} = {b:>3d}")
    print()


oracle = Path("tests/fixtures/oracle/4YCV8JHLX7.course").read_bytes()
fixture = Path("tests/fixtures/GDZJZA3J3T.course").read_bytes()

trace(oracle, "ORACLE (v7)")
trace(fixture, "FIXTURE (v4)")
