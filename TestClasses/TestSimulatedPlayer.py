# Lets this test import the project modules (Board.py etc.) from the parent folder,
# so it runs from anywhere: python TestClasses/TestBoard.py
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from Board import Board
from SimulatedPlayer import SimulatedPlayer, make_player, PRESETS


def test_presets_build_and_return_legal_moves():
    b = Board()
    for kind in PRESETS:
        assert make_player(kind, seed=0).choose_move(b) in b.legal_moves()


def test_always_blundering_player_still_plays_legal_moves():
    b = Board()
    p = SimulatedPlayer(depth=2, blunder_rate=1.0, seed=3)
    for _ in range(20):
        move = p.choose_move(b)
        assert move in b.legal_moves()
        b.drop(move)
        if b.is_over():
            break


def test_non_blundering_player_blocks_an_immediate_win():
    b = Board()
    for c in (6, 0, 6, 1, 5, 2):        # O threatens the bottom row; X must play column 3
        b.drop(c)
    assert SimulatedPlayer(depth=3, blunder_rate=0.0, seed=0).choose_move(b) == 3


def test_invalid_arguments_rejected():
    for call in (lambda: SimulatedPlayer(2, blunder_rate=1.5), lambda: make_player("expert")):
        try:
            call()
            assert False, "should have raised ValueError"
        except ValueError:
            pass


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    print(f"\nAll {len(tests)} tests passed.")