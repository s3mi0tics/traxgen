"""
Core schema enums for GraviTrax courses.

These mirror the binary format reverse-engineered by lfrancke/murmelbahn.
Integer values MUST match the Rust source exactly — generated courses won't
load in the real GraviTrax app if these drift.

Source of truth: https://github.com/lfrancke/murmelbahn/blob/main/lib/src/app/layer.rs
Schema reference (older, less complete): imhex-schema.txt in the same repo.

SkyTrax-era members (CourseSaveDataVersion 6-7, CourseElementGeneration 10-13,
TileKind 94-126, RailKind 17-22) are copied from murmelbahn main at
e5a3d692e132 (2026-12-06); they first appeared in 08699e6989a8 ("Tolerate
unknown enum values, add a corpus oracle, and parse SkyTrax"). Files:
lib/src/app/course.rs, layer.rs, rail.rs, skytrax.rs.

Variant names match murmelbahn's Rust CamelCase variants so serialization to
dump.txt round-trips cleanly via `str.title()` on SCREAMING_SNAKE_CASE names.

Path: traxgen/traxgen/types.py
"""

from enum import IntEnum


class CourseKind(IntEnum):
    """Top-level classification of a course (metadata only)."""
    NONE = 0
    CUSTOM = 1
    REGULAR_EDITORIAL = 2
    TUTORIAL = 4
    DOWNLOAD_USER = 5
    RECOVERY = 6
    DOWNLOAD_EDITORIAL = 7
    IN_APP_PURCHASE = 8
    PRO_EDITORIAL = 9
    POWER_EDITORIAL = 10


class ObjectiveKind(IntEnum):
    """Course objective. Only NONE is defined in the current schema."""
    NONE = 0


class TileKind(IntEnum):
    """
    Every tile type that can sit on the hex grid.

    Integer values have a gap at 76 — intentional, matches the binary format.
    Do not renumber.

    Starter-Set (22410) uses a small subset: STARTER, CURVE, CATCH, GOAL_BASIN,
    DROP, CROSS, THREEWAY, TWO_WAY, SPLASH, CANNON, STACKER, STACKER_SMALL,
    SWITCH_LEFT, SWITCH_RIGHT.

    Values 86-93 are post-schema additions observed in murmelbahn's Rust source;
    they won't appear in POWER_2022 (v4) binaries but are included for
    forward-compat with newer save versions.
    """
    NONE = 0
    STARTER = 1
    CURVE = 2
    CATCH = 3
    GOAL_BASIN = 4
    DROP = 5
    HAMMER = 6
    CATAPULT = 7
    CROSS = 8
    THREEWAY = 9
    TWO_WAY = 10
    SPIRAL = 11
    SPLASH = 12
    LOOP = 13
    CANNON = 14
    STACKER = 15
    STACKER_SMALL = 16
    SWITCH_LEFT = 17
    SWITCH_RIGHT = 18
    GOAL_RAIL = 19
    STACKER_BATCH = 20
    CASCADE = 21
    STRAIGHT_TUNNEL = 22
    CURVE_TUNNEL = 23
    SWITCH_TUNNEL = 24
    TRAMPOLIN_0 = 25
    TRAMPOLIN_1 = 26
    TRAMPOLIN_2 = 27
    LIFT_SMALL = 28
    LIFT_LARGE = 29
    FLIP = 30
    TIP_TUBE = 31
    VOLCANO = 32
    JUMPER = 33
    TRANSFER = 34
    ZIPLINE_START = 35
    ZIPLINE_END = 36
    BRIDGE = 37
    SCREW_SMALL = 38
    SCREW_MEDIUM = 39
    SCREW_LARGE = 40
    MIXER_OFFSET_EXITS = 41
    SPLITTER = 42
    STACKER_TOWER_CLOSED = 43
    STACKER_TOWER_OPENED = 44
    DOUBLE_BALCONY = 45
    MIXER_SAME_EXITS = 46
    DIPPER_LEFT = 47
    DIPPER_RIGHT = 48
    HELIX = 49
    TURNTABLE = 50
    SPINNER = 51
    TWO_IN_ONE_SMALL_CURVE_A = 52
    TWO_IN_ONE_SMALL_CURVE_B = 53
    FLEXIBLE_TWO_IN_ONE_B = 54
    RIBBON_CURVE = 55
    THREE_ENTRANCE_FUNNEL = 56
    CURVE_CROSSING = 57
    DOUBLE_BIG_CURVE = 58
    DOUBLE_SMALL_CURVE = 59
    MULTI_JUNCTION = 60
    STRAIGHT_CURVE_CROSSING = 61
    TRIPLE_SMALL_CURVE = 62
    FLEXIBLE_TWO_IN_ONE_A = 63
    COLOR_SWAP_EMPTY = 64
    COLOR_SWAP_PRELOADED = 65
    CAROUSEL_SAME_EXITS = 66
    CAROUSEL_OFFSET_EXITS = 67
    DOME_STARTER = 68
    FINISH_TRIGGER = 69
    FINISH_ARENA = 70
    TRIGGER = 71
    DROPDOWN_SWITCH_LEFT = 72
    DROPDOWN_SWITCH_RIGHT = 73
    QUEUE = 74
    LEVER = 75
    ELEVATOR = 77  # Value 76 is absent from the enum
    LIGHT_BASE = 78
    LIGHT_STACKER = 79
    LIGHT_STACKER_SMALL = 80
    LIGHT_STACKER_BATCH = 81
    RELEASER_1 = 82
    RELEASER_2 = 83
    RELEASER_3 = 84
    RELEASER_4 = 85
    # Post-schema additions (not in imhex-schema.txt; present in murmelbahn Rust)
    VERTICAL_CANNON_0 = 86
    VERTICAL_CANNON_60 = 87
    VERTICAL_CANNON_120 = 88
    VERTICAL_CANNON_180 = 89
    VERTICAL_CANNON_240 = 90
    VERTICAL_CANNON_300 = 91
    SPACE_TUBE_ALIGNED = 92
    SPACE_TUBE_UNALIGNED = 93
    # SkyTrax-era additions (murmelbahn e5a3d692e132, layer.rs). Names are
    # upstream's CamelCase split at case and digit boundaries, so the dump's
    # CamelCase round-trips: K_2_IN_1_SLOPE -> "K2In1Slope".
    ELECTRIC_CANNON = 94
    K_2_IN_1_SLOPE = 95
    K_3_IN_1_SLOPE = 96
    K_120_DOUBLE_CURVE_SLOPE = 97
    K_BOOMERANG_SLOPE = 98
    K_CROSSING_SLOPE = 99
    K_CURVE_SLOPE_1 = 100
    K_CURVE_SLOPE_2 = 101
    K_JUMP_CROSSING_SLOPE = 102
    KST_2_IN_1_L = 103
    KST_2_IN_1_R = 104
    KST_120_CATCH_DROP_60_L = 105
    KST_120_CATCH_DROP_60_R = 106
    KST_180_CATCH_6060 = 107
    KST_CROSSING_CATCH_DROP = 108
    KST_CURVE_CATCH = 109
    KST_CURVE_DROP = 110
    KST_FINISH = 111
    KST_GT_DROP = 112
    KST_HS_5 = 113
    KST_HS_20 = 114
    KST_MULTI_CATCH_DROP = 115
    KST_MULTI_CATCHER = 116
    KST_SPIRAL_120_CATCH_DROP_CATCH_L = 117
    KST_SPIRAL_120_CATCH_DROP_CATCH_R = 118
    KST_SPIRAL_180_CATCH_DROP_L = 119
    KST_SPIRAL_180_CATCH_DROP_R = 120
    KST_SPIRAL_240_CATCH_L = 121
    KST_SPIRAL_240_CATCH_R = 122
    KST_SPIRAL_300_L = 123
    KST_SPIRAL_300_R = 124
    KST_STARTER = 125
    KST_3_IN_1 = 126


class LayerKind(IntEnum):
    """
    Layers are horizontal planes on which cells are placed.

    BASE_LAYER = the cardboard baseplate.
    LARGE_LAYER / SMALL_LAYER = transparent level plates stacked above.
    LARGE_GHOST_LAYER = visual-only/intermediate layer used internally.
    """
    BASE_LAYER_PIECE = 0
    BASE_LAYER = 1
    LARGE_LAYER = 2
    LARGE_GHOST_LAYER = 3
    SMALL_LAYER = 4


class PowerSignalMode(IntEnum):
    """
    POWER line signal color. Only relevant for POWER_2022+ save versions.

    The binary format uses 0x80000000 (read as u32) as an 'unset' sentinel.
    That sentinel is NOT a variant of this enum — the parser/serializer handle
    it as `None` on the Python side of the enum boundary. See
    `_POWER_SIGNAL_NONE_SENTINEL` in parser.py / serializer.py.
    """
    OFF = 0
    RED = 1
    GREEN = 2
    BLUE = 3
    AUTOMATIC = 4


class LightStoneColorMode(IntEnum):
    """
    Light stone color mode. Only relevant for LIGHT_STONES_2023 save version.

    Like PowerSignalMode, the binary uses 0x80000000 as the 'unset' sentinel;
    that sentinel is NOT a variant here. See `_LIGHT_STONE_COLOR_NONE_SENTINEL`
    in parser.py / serializer.py.
    """
    OFF = 0
    ALTERNATING = 1
    RED = 2
    GREEN = 3
    BLUE = 4
    WHITE = 5


class CourseElementGeneration(IntEnum):
    """Release wave a course belongs to. Stored in the course footer."""
    INITIAL_LAUNCH = 0
    CHRISTMAS_2018 = 1
    EASTER_2019 = 2
    AUTUMN_2019 = 3
    EASTER_2020 = 4
    PRO = 5
    FALL_2021 = 6
    SPRING_2022 = 7
    POWER = 8
    AUTUMN_2023 = 9
    # SkyTrax era (murmelbahn e5a3d692e132, course.rs).
    AUTUMN_2024 = 10
    SPRING_2025 = 11
    ADVENT_2025 = 12
    SKY_TRAX = 13


class CourseSaveDataVersion(IntEnum):
    """
    Binary format version. The parser branches on this value.

    We target POWER_2022 (v4) as our write version — stable, widely supported.
    LIGHT_STONES_2023 adds light-stone fields we don't need for starter-set
    generation.

    SKY_TRAX (v7) has its own body layout (see parser.parse_skytrax_course).
    PRE_SKY_TRAX_DURING_DEVELOPMENT (v6) is recognised but has no body parser,
    upstream or here.
    """
    INITIAL_LAUNCH = 100101
    RAIL_REWORK_2018 = 100201
    PERSISTENCE_REFACTOR_2019 = 1
    ZIPLINE_ADDED_2019 = 2
    PRO_2020 = 3
    POWER_2022 = 4
    LIGHT_STONES_2023 = 5
    PRE_SKY_TRAX_DURING_DEVELOPMENT = 6
    SKY_TRAX = 7


class RailKind(IntEnum):
    """
    Rails connect two tile exits. Value 2 is absent (intentional gap).
    Starter-Set ships with STRAIGHT rails only (3 lengths, encoded as quantity).
    """
    STRAIGHT = 0
    BERNOULLI = 1
    DROP_HILL = 3
    DROP_VALLEY = 4
    U_TURN = 5
    NARROW = 6
    SLOW = 7
    BERNOULLI_SMALL_STRAIGHT = 8
    BERNOULLI_SMALL_LEFT = 9
    BERNOULLI_SMALL_RIGHT = 10
    FLEX_TUBE_0 = 11
    FLEX_TUBE_60 = 12
    FLEX_TUBE_120 = 13
    FLEX_TUBE_180 = 14
    FLEX_TUBE_240 = 15
    FLEX_TUBE_300 = 16
    # SkyTrax-era rails (murmelbahn e5a3d692e132, rail.rs).
    KST_BERNOULLI_L = 17
    KST_BERNOULLI_R = 18
    KST_SLIDE_60_L = 19
    KST_SLIDE_60_R = 20
    KST_SLIDE_120_L = 21
    KST_SLIDE_120_R = 22


class RopeKind(IntEnum):
    """Zipline rope kind. Only used in ZIPLINE_ADDED_2019 save version."""
    NONE = 0
    STRAIGHT = 1


class WallSide(IntEnum):
    """Which side of a PRO wall a balcony is mounted to."""
    WEST = 0
    EAST = 1
