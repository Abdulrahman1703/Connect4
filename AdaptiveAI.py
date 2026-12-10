# ---------- Adaptive-difficulty AI (results-based policy) ----------
# Wraps an AlphaBetaAI and changes its search depth between games based on how
# the human player has been doing:
#
#   player wins  -> the AI gets harder  (one level up)
#   player loses -> the AI gets easier  (one level down)
#   draw         -> level stays the same
#
# NOTE: update() takes the result from the PLAYER's point of view, because the
# goal is to match the AI to the player. update_from_winner() converts a board
# winner into that for you.
#
# streak_needed: how many results in a row (all wins, or all losses) are needed
# before the level changes. 1 = change after every decisive game; 2 = a win must
# be followed by another win. A draw or the opposite result resets the streak.
#
# It has the same interface as the other AIs (choose_move, nodes_explored,
# last_move_time), so play_game and the experiment code work unchanged.

from Difficulty import LEVEL_ORDER, depth_for, make_ai, harder, easier

WIN, LOSS, DRAW = "win", "loss", "draw"      # results from the PLAYER's point of view


class AdaptiveAI:
    def __init__(self, start_level="medium", streak_needed=1, seed=None):
        level = str(start_level).strip().lower()
        depth_for(level)                      # raises ValueError for an unknown level
        if streak_needed < 1:
            raise ValueError("streak_needed must be at least 1")

        self.level = level
        self.streak_needed = streak_needed
        self.ai = make_ai(level, seed=seed)   # the wrapped AlphaBetaAI
        self.streak = 0                       # +n = n player wins in a row, -n = n losses
        self.history = []                     # (result, level_before, level_after) per game

    @property
    def name(self):
        return f"Adaptive [{self.level}]"

    # ---------- playing ----------
    def choose_move(self, board):
        self.ai.depth = depth_for(self.level)     # use the current level's depth
        return self.ai.choose_move(board)

    # pass-through so experiment code can read search statistics
    @property
    def nodes_explored(self):
        return self.ai.nodes_explored

    @property
    def last_move_time(self):
        return self.ai.last_move_time

    @property
    def depth(self):
        return depth_for(self.level)

    # ---------- adapting ----------
    def update(self, result):
        # Call once per finished game. `result` is WIN, LOSS or DRAW for the PLAYER.
        if result not in (WIN, LOSS, DRAW):
            raise ValueError(f"result must be '{WIN}', '{LOSS}' or '{DRAW}', got {result!r}")

        old = self.level
        if result == DRAW:
            self.streak = 0
        elif result == WIN:
            self.streak = self.streak + 1 if self.streak > 0 else 1
        else:
            self.streak = self.streak - 1 if self.streak < 0 else -1

        if self.streak >= self.streak_needed:
            self.level = harder(self.level)
            self.streak = 0
        elif self.streak <= -self.streak_needed:
            self.level = easier(self.level)
            self.streak = 0

        self.history.append((result, old, self.level))
        return self.level

    def update_from_winner(self, winner, ai_player):
        # Convenience: winner is P1, P2 or None; ai_player is the side this AI played.
        if winner is None:
            return self.update(DRAW)
        return self.update(LOSS if winner == ai_player else WIN)