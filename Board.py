# ---------- Board logic for Connect 4. -------------

# Board layout: grid[row][col], row 0 is the TOP, row 5 is the BOTTOM.
# Players are 1 and 2; 0 means empty.
# ---------------------------------------------------

ROWS, COLS, CONNECT = 6, 7, 4
EMPTY, P1, P2 = 0, 1, 2

class Board:
    def __init__(self):
        self.grid = [[EMPTY] * COLS for _ in range(ROWS)]
        self.heights = [0] * COLS        # pieces currently in each column
        self.current = P1                # player to move
        self.moves = []                  # move history (columns), enables undo
        self.winner = None               # P1, P2, or None
        self.last_move = None            # (row, col)


    def legal_moves(self):
        return [c for c in range(COLS) if self.heights[c] < ROWS]

    def is_legal(self, col):
        return 0 <= col < COLS and self.heights[col] < ROWS

    def drop(self, col):
       # Drop a piece in the given column. Returns the row where it landed.
        if not self.is_legal(col):
            raise ValueError(f"Illegal move: column {col}")
        row = ROWS - 1 - self.heights[col]
        self.grid[row][col] = self.current
        self.heights[col] += 1
        self.moves.append(col)
        self.last_move = (row, col)
        if self._wins_at(row, col):
            self.winner = self.current
        self.current = P2 if self.current == P1 else P1
        return row

    def undo(self):
        # Undo the last move (needed for Minimax in Week 2).
        col = self.moves.pop()
        row = ROWS - self.heights[col]
        self.grid[row][col] = EMPTY
        self.heights[col] -= 1
        self.current = P2 if self.current == P1 else P1
        self.winner = None
        self.last_move = None

    def _count(self, row, col, dr, dc, player):
        #Consecutive `player` pieces from (row, col) in one direction (excluding start).
        n, r, c = 0, row + dr, col + dc
        while 0 <= r < ROWS and 0 <= c < COLS and self.grid[r][c] == player:
            n += 1
            r += dr
            c += dc
        return n

    def _wins_at(self, row, col):
        # Did the piece just placed at (row, col) complete four in a row?
        player = self.grid[row][col]
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):  # horiz, vert, 2 diagonals
            total = (1 + self._count(row, col, dr, dc, player)
                       + self._count(row, col, -dr, -dc, player))
            if total >= CONNECT:
                return True
        return False

    def is_full(self):
        return len(self.moves) == ROWS * COLS

    def is_over(self):
        return self.winner is not None or self.is_full()

    def copy(self):
        b = Board()
        b.grid = [row[:] for row in self.grid]
        b.heights = self.heights[:]
        b.current, b.moves = self.current, self.moves[:]
        b.winner, b.last_move = self.winner, self.last_move
        return b

    # ---------- display ----------
    def __str__(self):
        sym = {EMPTY: ".", P1: "X", P2: "O"}
        lines = [" ".join(sym[v] for v in row) for row in self.grid]
        lines.append(" ".join(str(c) for c in range(COLS)))
        return "\n".join(lines)