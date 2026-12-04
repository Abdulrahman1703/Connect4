# Game loop.
from Board import Board, P1, P2

def play_game(p1, p2, verbose=False):
    # Play one game. p1 moves first. Returns P1, P2, or None for a draw.
    # Any object with a choose_move(board) method can be a player.
    
    board = Board()
    players = {P1: p1, P2: p2}
    while not board.is_over():
        col = players[board.current].choose_move(board)
        board.drop(col)
        if verbose:
            print(f"\n{board}")
    return board.winner
