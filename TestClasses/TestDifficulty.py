# Lets this test import the project modules (Board.py etc.) from the parent folder,
# so it runs from anywhere: python TestClasses/TestBoard.py
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from Board import P1, P2
from game import play_game
from AlphaBeta import AlphaBetaAI
from Difficulty import LEVELS, LEVEL_ORDER, depth_for, make_ai, harder, easier
from Random_AI import RandomAI


def test_levels_are_ordered_and_increasing():
    assert LEVEL_ORDER == ["easy", "medium", "hard"]
    depths = [LEVELS[name] for name in LEVEL_ORDER]
    assert depths == sorted(depths) and len(set(depths)) == len(depths)


def test_make_ai_uses_level_depth():
    for name in LEVEL_ORDER:
        ai = make_ai(name)
        assert isinstance(ai, AlphaBetaAI)
        assert ai.depth == depth_for(name) == LEVELS[name]
        assert name.capitalize() in ai.name


def test_level_names_are_case_insensitive():
    assert make_ai("HARD").depth == make_ai(" hard ").depth == LEVELS["hard"]


def test_unknown_level_rejected():
    for bad in ("impossible", "", None):
        try:
            make_ai(bad)
            assert False, f"should have rejected {bad!r}"
        except ValueError:
            pass


def test_seed_is_passed_through():
    from Board import Board
    b = Board()
    assert make_ai("easy", seed=5).choose_move(b) == make_ai("easy", seed=5).choose_move(b)


def test_harder_and_easier_move_one_step_and_clamp():
    assert harder("easy") == "medium" and harder("medium") == "hard"
    assert harder("hard") == "hard"                      # top stays at top
    assert easier("hard") == "medium" and easier("medium") == "easy"
    assert easier("easy") == "easy"                      # bottom stays at bottom


def wins_of(stronger, weaker, games=10):
    # How many of `games` the first player-factory wins, alternating who moves first.
    wins = 0
    for g in range(games):
        a, b = stronger(g), weaker(1000 + g)
        if g % 2 == 0:
            wins += play_game(a, b) == P1
        else:
            wins += play_game(b, a) == P2
    return wins


def test_each_level_beats_the_one_below():
    # The reason these depths were chosen: clear strength gaps between levels.
    assert wins_of(lambda s: make_ai("easy", s), lambda s: RandomAI(s)) >= 9
    assert wins_of(lambda s: make_ai("medium", s), lambda s: make_ai("easy", s)) >= 9
    assert wins_of(lambda s: make_ai("hard", s), lambda s: make_ai("medium", s)) >= 9


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    print(f"\nAll {len(tests)} tests passed.")
