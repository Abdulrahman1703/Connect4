# Baseline AI: picks uniformly from the legal columns.
import random


class RandomAI:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)   # seed it for reproducible experiments
        self.name = "Random"

    def choose_move(self, board):
        return self.rng.choice(board.legal_moves())
