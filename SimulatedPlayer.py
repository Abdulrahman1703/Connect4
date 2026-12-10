# ---------- Simulated human players ----------
# Stand-ins for a human of a given skill, used to demonstrate and evaluate the
# adaptive difficulty system without needing a person to play dozens of games.
#
# A simulated player searches with Alpha-Beta at a fixed depth, but on each move
# it "blunders" (plays a random legal move) with probability `blunder_rate`.
#   weak player   = shallow depth + many blunders
#   strong player = deep search + no blunders

import random

from AlphaBeta import AlphaBetaAI

PRESETS = {
    "beginner": {"depth": 1, "blunder_rate": 0.5},
    "average": {"depth": 3, "blunder_rate": 0.2},
    "strong": {"depth": 6, "blunder_rate": 0.0},
}


class SimulatedPlayer:
    def __init__(self, depth, blunder_rate=0.0, seed=None):
        if not 0.0 <= blunder_rate <= 1.0:
            raise ValueError("blunder_rate must be between 0 and 1")
        self.blunder_rate = blunder_rate
        self.searcher = AlphaBetaAI(depth, seed=seed)
        self.rng = random.Random(None if seed is None else seed + 7919)
        self.name = f"Simulated(depth {depth}, blunder {blunder_rate:.0%})"

    def choose_move(self, board):
        if self.rng.random() < self.blunder_rate:
            return self.rng.choice(board.legal_moves())
        return self.searcher.choose_move(board)


def make_player(kind, seed=None):
    # Build one of the PRESETS by name: "beginner", "average" or "strong".
    if kind not in PRESETS:
        raise ValueError(f"Unknown player '{kind}'. Choose from: {', '.join(PRESETS)}")
    return SimulatedPlayer(seed=seed, **PRESETS[kind])