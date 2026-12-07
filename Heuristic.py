# ---------- Heuristic evaluation for Connect 4 ----------
# evaluate(board, player) scores a position from `player`'s point of view:
#   positive = good for `player`, negative = good for the opponent.
#
# Three factors (from the project proposal):
#   1. Centre-column control  - pieces in the middle column take part in more
#                               possible fours, so they get a bonus.
#   2. Connected pieces       - every window of 4 cells is scored by how many
#                               pieces each side has in it (windows containing
#                               both colours are dead and score 0).
#   3. Potential winning moves - a window with 3 pieces + 1 empty is one move
#                               from winning, so it is weighted most heavily.
#
# The score is symmetric: evaluate(b, P1) == -evaluate(b, P2).
# All weights are constants so they are easy to tune in experiments.

from Board import ROWS, COLS, CONNECT, EMPTY, P1, P2

# ---------- weights (tune these) ----------
WIN_SCORE = 1_000_000   # returned for a won/lost board; Minimax can reuse it
CENTER_WEIGHT = 3       # per piece in the centre column
TWO_WEIGHT = 2          # window: 2 pieces + 2 empty
THREE_WEIGHT = 10       # window: 3 pieces + 1 empty (one move from winning)

CENTER_COL = COLS // 2


def _build_windows():
    # Every group of CONNECT cells in a line, as lists of (row, col).
    # On a 6x7 board there are 24 horizontal + 21 vertical + 24 diagonal = 69.
    windows = []
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                end_r = r + dr * (CONNECT - 1)
                end_c = c + dc * (CONNECT - 1)
                if 0 <= end_r < ROWS and 0 <= end_c < COLS:
                    windows.append([(r + dr * i, c + dc * i) for i in range(CONNECT)])
    return windows


WINDOWS = _build_windows()   # built once at import, reused on every call


def _score_window(mine, theirs, empty):
    # Score one window from the viewpoint of "mine".
    if mine > 0 and theirs > 0:
        return 0                      # both colours present: nobody can win here
    if mine == 3 and empty == 1:
        return THREE_WEIGHT
    if mine == 2 and empty == 2:
        return TWO_WEIGHT
    if theirs == 3 and empty == 1:
        return -THREE_WEIGHT
    if theirs == 2 and empty == 2:
        return -TWO_WEIGHT
    return 0


def evaluate(board, player):
    # Score `board` from `player`'s point of view.
    opponent = P2 if player == P1 else P1

    # Finished games: the search normally handles these, but stay safe.
    if board.winner == player:
        return WIN_SCORE
    if board.winner == opponent:
        return -WIN_SCORE

    grid = board.grid
    score = 0

    # 1. Centre column: my pieces help me, their pieces help them.
    for r in range(ROWS):
        if grid[r][CENTER_COL] == player:
            score += CENTER_WEIGHT
        elif grid[r][CENTER_COL] == opponent:
            score -= CENTER_WEIGHT

    # 2 + 3. Windows of four.
    for window in WINDOWS:
        mine = theirs = 0
        for r, c in window:
            cell = grid[r][c]
            if cell == player:
                mine += 1
            elif cell == opponent:
                theirs += 1
        score += _score_window(mine, theirs, CONNECT - mine - theirs)

    return score