# Lets this test import the project modules (Board.py etc.) from the parent folder,
# so it runs from anywhere: python TestClasses/TestBoard.py
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from Board import Board, ROWS, P1, P2, EMPTY
from game import play_game
from Random_AI import RandomAI


def play(*cols):
    b = Board()
    for c in cols:
        b.drop(c)
    return b


def test_vertical_win():
    assert play(0, 1, 0, 1, 0, 1, 0).winner == P1


def test_horizontal_win():
    assert play(0, 0, 1, 1, 2, 2, 3).winner == P1


def test_diagonal_up_right_win():
    assert play(0, 1, 1, 2, 2, 3, 2, 3, 3, 6, 3).winner == P1


def test_diagonal_up_left_win():
    assert play(3, 2, 2, 1, 1, 0, 1, 0, 0, 6, 0).winner == P1


def test_no_win_yet():
    assert play(0, 1, 0, 1).winner is None


def test_full_column_is_illegal():
    b = play(0, 0, 0, 0, 0, 0)          # alternating players, no vertical win
    assert b.winner is None
    assert not b.is_legal(0) and 0 not in b.legal_moves()
    try:
        b.drop(0)
        assert False, "should have raised ValueError"
    except ValueError:
        pass


def test_out_of_range_is_illegal():
    b = Board()
    assert not b.is_legal(-1) and not b.is_legal(7)


def test_undo_restores_state():
    b = play(3, 3)
    b.undo()
    assert b.heights[3] == 1 and b.current == P2 and b.grid[ROWS - 2][3] == EMPTY
    b.undo()
    assert b.heights[3] == 0 and b.current == P1 and b.grid[ROWS - 1][3] == EMPTY


def test_undo_clears_winner():
    b = play(0, 1, 0, 1, 0, 1, 0)
    assert b.winner == P1
    b.undo()
    assert b.winner is None and not b.is_over()


def test_copy_is_independent():
    b = play(3)
    c = b.copy()
    c.drop(3)
    assert b.heights[3] == 1 and c.heights[3] == 2


def test_random_games_terminate():
    r1, r2 = RandomAI(1), RandomAI(2)
    results = [play_game(r1, r2) for _ in range(200)]
    assert all(r in (P1, P2, None) for r in results)


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    print(f"\nAll {len(tests)} tests passed.")
