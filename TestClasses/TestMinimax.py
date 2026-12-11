# Lets this test import the project modules (Board.py etc.) from the parent folder,
# so it runs from anywhere: python TestClasses/TestBoard.py
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from Board import Board, P1, P2
from game import play_game
from Minimax import MinimaxAI
from Random_AI import RandomAI


def play(*cols):
    b = Board()
    for c in cols:
        b.drop(c)
    return b


def snapshot(b):
    return ([row[:] for row in b.grid], b.heights[:], b.moves[:], b.current, b.winner)


def test_takes_immediate_win():
    # P1 has the bottom row at cols 0,1,2 and is to move: column 3 wins.
    b = play(0, 6, 1, 6, 2, 5)
    assert b.current == P1
    for depth in (1, 2, 3):
        assert MinimaxAI(depth, seed=0).choose_move(b) == 3


def test_blocks_opponent_win():
    # P2 has the bottom row at cols 0,1,2 and P1 is to move: P1 must block col 3.
    b = play(6, 0, 6, 1, 5, 2)
    assert b.current == P1
    for depth in (2, 3, 4):
        assert MinimaxAI(depth, seed=0).choose_move(b) == 3


def test_board_unchanged_after_search():
    b = play(3, 3, 2, 4)
    before = snapshot(b)
    MinimaxAI(3, seed=0).choose_move(b)
    assert snapshot(b) == before


def test_never_picks_a_full_column():
    b = Board()
    # Fill columns 0 and 1 without anyone winning.
    pattern = [0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0]          # cols 0 and 1 full
    for c in pattern:
        b.drop(c)
    assert b.winner is None
    move = MinimaxAI(2, seed=0).choose_move(b)
    assert move in b.legal_moves()


def test_nodes_grow_with_depth():
    b = Board()
    counts = []
    for depth in (1, 2, 3, 4):
        ai = MinimaxAI(depth, seed=0)
        ai.choose_move(b)
        counts.append(ai.nodes_explored)
    assert counts == sorted(counts) and counts[0] == 7 and counts[-1] > counts[0]


def test_records_time():
    ai = MinimaxAI(3, seed=0)
    ai.choose_move(Board())
    assert ai.last_move_time > 0


def test_invalid_depth_rejected():
    try:
        MinimaxAI(0)
        assert False, "should have raised ValueError"
    except ValueError:
        pass


def test_beats_random():
    wins = 0
    games = 20
    for g in range(games):
        mm, rnd = MinimaxAI(3, seed=g), RandomAI(g)
        if g % 2 == 0:                       # alternate who moves first
            wins += play_game(mm, rnd) == P1
        else:
            wins += play_game(rnd, mm) == P2
    assert wins >= 19, f"Minimax only won {wins}/{games}"


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    print(f"\nAll {len(tests)} tests passed.")
