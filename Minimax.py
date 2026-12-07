# ---------- Minimax AI for Connect 4 ----------
# Plain Minimax (no pruning). It looks `depth` moves ahead, assuming the
# opponent always plays the move that is worst for us, and picks the column
# with the best guaranteed score.
#
# Scoring:
#   - win/loss        -> +/-(WIN_SCORE + remaining depth), so the AI prefers
#                        winning sooner and losing later
#   - draw (full)     -> 0
#   - depth exhausted -> Heuristic.evaluate()
#
# Measurements for the Week 4 experiments (reset on every choose_move):
#   nodes_explored  - number of positions visited in the last search
#   last_move_time  - seconds the last search took

import random
import time

from Heuristic import evaluate, WIN_SCORE


class MinimaxAI:
    def __init__(self, depth=4, seed=None):
        if depth < 1:
            raise ValueError("depth must be at least 1")
        self.depth = depth
        self.rng = random.Random(seed)   # seed it for reproducible experiments
        self.name = f"Minimax(d={depth})"
        self.nodes_explored = 0
        self.last_move_time = 0.0

    def choose_move(self, board):
        start = time.perf_counter()
        self.nodes_explored = 0
        me = board.current

        best_score = None
        best_moves = []
        for col in board.legal_moves():
            board.drop(col)
            score = self._minimax(board, self.depth - 1, False, me)
            board.undo()

            if best_score is None or score > best_score:
                best_score, best_moves = score, [col]
            elif score == best_score:
                best_moves.append(col)

        self.last_move_time = time.perf_counter() - start
        # Break ties randomly so repeated games are not all identical.
        return self.rng.choice(best_moves)

    def _minimax(self, board, depth, maximizing, me):
        # Score the position for `me`. `depth` is how many more plies to search.
        self.nodes_explored += 1

        if board.winner is not None:
            # Whoever just moved won. Add `depth` so quicker wins score higher.
            if board.winner == me:
                return WIN_SCORE + depth
            return -(WIN_SCORE + depth)
        if board.is_full():
            return 0
        if depth == 0:
            return evaluate(board, me)

        if maximizing:
            best = -float("inf")
            for col in board.legal_moves():
                board.drop(col)
                best = max(best, self._minimax(board, depth - 1, False, me))
                board.undo()
            return best

        best = float("inf")
        for col in board.legal_moves():
            board.drop(col)
            best = min(best, self._minimax(board, depth - 1, True, me))
            board.undo()
        return best