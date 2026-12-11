# Lets this test import the project modules (Board.py etc.) from the parent folder,
# so it runs from anywhere: python TestClasses/TestBoard.py
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import random
from Board import Board, P1, P2
from game import play_game
from AlphaBeta import AlphaBetaAI, CENTER_FIRST
from Minimax import MinimaxAI
from Random_AI import RandomAI


def play(*cols):
    b = Board()
    for c in cols:
        b.drop(c)
    return b


def snapshot(b):
    return ([row[:] for row in b.grid], b.heights[:], b.moves[:], b.current, b.winner)


def random_position(rng, max_moves=16):
    b = Board()
    for _ in range(rng.randint(0, max_moves)):
        if b.is_over():
            break
        b.drop(rng.choice(b.legal_moves()))
    return b


def test_center_first_order():
    assert CENTER_FIRST == [3, 2, 4, 1, 5, 0, 6]


def test_takes_immediate_win():
    b = play(0, 6, 1, 6, 2, 5)           # P1 to move, column 3 wins
    for depth in (1, 2, 3, 4):
        assert AlphaBetaAI(depth, seed=0).choose_move(b) == 3


def test_blocks_opponent_win():
    b = play(6, 0, 6, 1, 5, 2)           # P1 must block column 3
    for depth in (2, 3, 4, 5):
        assert AlphaBetaAI(depth, seed=0).choose_move(b) == 3


def test_board_unchanged_after_search():
    b = play(3, 3, 2, 4)
    before = snapshot(b)
    AlphaBetaAI(4, seed=0).choose_move(b)
    assert snapshot(b) == before


def test_same_moves_as_minimax():
    # The key correctness test: pruning must never change the decision.
    rng = random.Random(42)
    checked = 0
    for _ in range(60):
        b = random_position(rng)
        if b.is_over():
            continue
        for depth in (1, 2, 3, 4):
            for ordering in (True, False):
                mm = MinimaxAI(depth, seed=7).choose_move(b)
                ab = AlphaBetaAI(depth, seed=7, move_ordering=ordering).choose_move(b)
                assert mm == ab, f"depth {depth}, ordering {ordering}: {mm} vs {ab}\n{b}"
                checked += 1
    assert checked > 200


def test_explores_fewer_nodes_than_minimax():
    b = Board()
    for depth in (3, 4, 5):
        mm, ab = MinimaxAI(depth, seed=0), AlphaBetaAI(depth, seed=0)
        mm.choose_move(b)
        ab.choose_move(b)
        assert ab.nodes_explored < mm.nodes_explored


def test_move_ordering_helps_on_average():
    # Ordering is a heuristic: on a single position it can occasionally explore
    # more nodes, so compare the total over many positions.
    rng = random.Random(1)
    total_on = total_off = 0
    for _ in range(25):
        b = random_position(rng, 14)
        if b.is_over():
            continue
        on = AlphaBetaAI(5, seed=0)
        off = AlphaBetaAI(5, seed=0, move_ordering=False)
        on.choose_move(b)
        off.choose_move(b)
        total_on += on.nodes_explored
        total_off += off.nodes_explored
    assert total_on < total_off


def test_records_time():
    ai = AlphaBetaAI(3, seed=0)
    ai.choose_move(Board())
    assert ai.last_move_time > 0


def test_invalid_depth_rejected():
    try:
        AlphaBetaAI(0)
        assert False, "should have raised ValueError"
    except ValueError:
        pass


def test_beats_random():
    wins, games = 0, 20
    for g in range(games):
        ab, rnd = AlphaBetaAI(3, seed=g), RandomAI(g)
        if g % 2 == 0:
            wins += play_game(ab, rnd) == P1
        else:
            wins += play_game(rnd, ab) == P2
    assert wins >= 19, f"AlphaBeta only won {wins}/{games}"


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    print(f"\nAll {len(tests)} tests passed.")
