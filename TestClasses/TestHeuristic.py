# Lets this test import the project modules (Board.py etc.) from the parent folder,
# so it runs from anywhere: python TestClasses/TestBoard.py
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import random
from Board import Board, P1, P2
from Heuristic import evaluate, WINDOWS, WIN_SCORE


def play(*cols):
    b = Board()
    for c in cols:
        b.drop(c)
    return b


def test_window_count():
    assert len(WINDOWS) == 69          # 24 horizontal + 21 vertical + 24 diagonal


def test_empty_board_is_zero():
    b = Board()
    assert evaluate(b, P1) == 0 and evaluate(b, P2) == 0


def test_centre_beats_edge():
    assert evaluate(play(3), P1) > evaluate(play(0), P1)


def test_three_in_a_row_beats_two():
    two = play(0, 6, 1)                 # P1: cols 0,1   P2: col 6
    three = play(0, 6, 1, 6, 2)         # P1: cols 0,1,2 P2: col 6 twice
    assert evaluate(three, P1) > evaluate(two, P1)


def test_opponent_threat_is_negative():
    b = play(6, 0, 6, 1, 5, 2)          # P2 has cols 0,1,2 on the bottom row
    assert evaluate(b, P1) < 0 < evaluate(b, P2)


def test_single_pieces_score_zero():
    # One piece each on the bottom row (cols 0 and 1): no window has 2+ pieces
    # of one colour, and windows holding both colours are dead, so score is 0.
    assert evaluate(play(0, 1), P1) == 0


def test_score_is_symmetric():
    rng = random.Random(0)
    for _ in range(100):
        b = Board()
        for _ in range(rng.randint(1, 20)):
            if b.is_over():
                break
            b.drop(rng.choice(b.legal_moves()))
        assert evaluate(b, P1) == -evaluate(b, P2)


def test_won_board_returns_win_score():
    b = play(0, 1, 0, 1, 0, 1, 0)       # P1 wins vertically
    assert evaluate(b, P1) == WIN_SCORE and evaluate(b, P2) == -WIN_SCORE


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    print(f"\nAll {len(tests)} tests passed.")
