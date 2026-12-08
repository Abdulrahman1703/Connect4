# ---------- Minimax with Alpha-Beta Pruning for Connect 4 ----------
# Same search and scoring as Minimax_AI.MinimaxAI, but it skips branches that
# cannot change the final decision:
#   alpha = best score the maximizing side is already guaranteed
#   beta  = best score the minimizing side is already guaranteed
#   when alpha >= beta the remaining moves in that branch are cut off.
#
# At every depth it picks the same move as plain Minimax (same score ties,
# same random choice for the same seed) while exploring far fewer nodes.
#
# Move ordering: searching the centre columns first ([3, 2, 4, 1, 5, 0, 6])
# finds strong moves early, which causes many more cutoffs. It can be switched
# off (move_ordering=False) so the report can compare pruning with and without it.
#
# Measurements for the Week 4 experiments (reset on every choose_move):
#   nodes_explored  - number of positions visited in the last search
#   last_move_time  - seconds the last search took

import random
import time

from Board import COLS
from Heuristic import evaluate, WIN_SCORE

# [3, 2, 4, 1, 5, 0, 6]: columns sorted by distance from the centre.
CENTER_FIRST = sorted(range(COLS), key=lambda c: abs(c - COLS // 2))


class AlphaBetaAI:
    def __init__(self, depth=4, seed=None, move_ordering=True):
        if depth < 1:
            raise ValueError("depth must be at least 1")
        self.depth = depth
        self.move_ordering = move_ordering
        self.rng = random.Random(seed)   # seed it for reproducible experiments
        self.name = f"AlphaBeta(d={depth})" + ("" if move_ordering else "[no ordering]")
        self.nodes_explored = 0
        self.last_move_time = 0.0

    def _moves(self, board):
        if self.move_ordering:
            return [c for c in CENTER_FIRST if board.is_legal(c)]
        return board.legal_moves()

    def choose_move(self, board):
        start = time.perf_counter()
        self.nodes_explored = 0
        me = board.current

        best_score = None
        best_moves = []
        for col in self._moves(board):
            # Search with alpha = best_score - 1 so a move that TIES the best
            # still returns its exact score (scores are integers). That lets us
            # keep every tied move and break ties randomly, like plain Minimax.
            alpha = -float("inf") if best_score is None else best_score - 1
            board.drop(col)
            score = self._alphabeta(board, self.depth - 1, alpha, float("inf"), False, me)
            board.undo()

            if best_score is None or score > best_score:
                best_score, best_moves = score, [col]
            elif score == best_score:
                best_moves.append(col)

        self.last_move_time = time.perf_counter() - start
        # Sorted so the same seed gives the same pick as MinimaxAI.
        return self.rng.choice(sorted(best_moves))

    def _alphabeta(self, board, depth, alpha, beta, maximizing, me):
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
            value = -float("inf")
            for col in self._moves(board):
                board.drop(col)
                value = max(value, self._alphabeta(board, depth - 1, alpha, beta, False, me))
                board.undo()
                alpha = max(alpha, value)
                if alpha >= beta:
                    break                # beta cutoff: minimizer will avoid this branch
            return value

        value = float("inf")
        for col in self._moves(board):
            board.drop(col)
            value = min(value, self._alphabeta(board, depth - 1, alpha, beta, True, me))
            board.undo()
            beta = min(beta, value)
            if alpha >= beta:
                break                    # alpha cutoff: maximizer will avoid this branch
        return value