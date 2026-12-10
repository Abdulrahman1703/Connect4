# ---------- Difficulty levels for the Alpha-Beta AI ----------
# Maps level names to search depths and builds the matching AI.

from AlphaBeta import AlphaBetaAI

# Ordered from easiest to hardest.
LEVELS = {
    "easy": 1,
    "medium": 3,
    "hard": 6,
}

LEVEL_ORDER = list(LEVELS)              # ["easy", "medium", "hard"]


def _normalize(level):
    # Accept "Hard", " hard " etc. and reject unknown names.
    name = str(level).strip().lower()
    if name not in LEVELS:
        raise ValueError(f"Unknown difficulty '{level}'. Choose from: {', '.join(LEVEL_ORDER)}")
    return name


def depth_for(level):
    return LEVELS[_normalize(level)]


def make_ai(level, seed=None):
    # Build an AlphaBeta for the given level name.
    name = _normalize(level)
    ai = AlphaBetaAI(depth=LEVELS[name], seed=seed)
    ai.name = f"{name.capitalize()} (depth {LEVELS[name]})"
    return ai


def harder(level):
    # Next level up, or the same level if already at the top.
    i = LEVEL_ORDER.index(_normalize(level))
    return LEVEL_ORDER[min(i + 1, len(LEVEL_ORDER) - 1)]


def easier(level):
    # Next level down, or the same level if already at the bottom.
    i = LEVEL_ORDER.index(_normalize(level))
    return LEVEL_ORDER[max(i - 1, 0)]