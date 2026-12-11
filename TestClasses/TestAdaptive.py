# Lets this test import the project modules (Board.py etc.) from the parent folder,
# so it runs from anywhere: python TestClasses/TestBoard.py
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from Board import Board, P1, P2
from game import play_game
from AdaptiveAI import AdaptiveAI, WIN, LOSS, DRAW
from Difficulty import LEVELS, LEVEL_ORDER
from Random_AI import RandomAI


def test_default_level_is_medium():
    ai = AdaptiveAI()
    assert ai.level == "medium" and ai.depth == LEVELS["medium"]


def test_start_level_is_respected_and_validated():
    assert AdaptiveAI("HARD").level == "hard"
    for bad in ("impossible", "", None):
        try:
            AdaptiveAI(bad)
            assert False, f"should have rejected {bad!r}"
        except ValueError:
            pass


def test_invalid_streak_needed_rejected():
    try:
        AdaptiveAI(streak_needed=0)
        assert False, "should have raised ValueError"
    except ValueError:
        pass


def test_player_win_raises_level_and_loss_lowers_it():
    ai = AdaptiveAI("medium")
    assert ai.update(WIN) == "hard"
    assert ai.update(LOSS) == "medium"
    assert ai.update(LOSS) == "easy"


def test_draw_leaves_level_alone():
    ai = AdaptiveAI("medium")
    assert ai.update(DRAW) == "medium"


def test_level_is_clamped():
    top = AdaptiveAI("hard")
    for _ in range(5):
        top.update(WIN)
    assert top.level == "hard"
    bottom = AdaptiveAI("easy")
    for _ in range(5):
        bottom.update(LOSS)
    assert bottom.level == "easy"


def test_streak_of_two_needed():
    ai = AdaptiveAI("medium", streak_needed=2)
    assert ai.update(WIN) == "medium"        # one win is not enough
    assert ai.update(WIN) == "hard"          # two in a row changes the level
    assert ai.update(WIN) == "hard"          # streak restarted (and already at the top)


def test_streak_is_broken_by_opposite_result_or_draw():
    ai = AdaptiveAI("medium", streak_needed=2)
    ai.update(WIN)
    ai.update(LOSS)                          # breaks the win streak
    assert ai.update(WIN) == "medium"        # only 1 win in a row again
    ai.update(DRAW)                          # a draw also resets the streak
    assert ai.update(WIN) == "medium"
    assert ai.update(WIN) == "hard"


def test_invalid_result_rejected():
    ai = AdaptiveAI()
    for bad in ("won", "", None, 1):
        try:
            ai.update(bad)
            assert False, f"should have rejected {bad!r}"
        except ValueError:
            pass


def test_update_from_winner_converts_correctly():
    ai = AdaptiveAI("medium")
    ai.update_from_winner(P1, ai_player=P1)          # AI won -> player lost -> easier
    assert ai.level == "easy"
    ai.update_from_winner(P1, ai_player=P2)          # player won -> harder
    assert ai.level == "medium"
    ai.update_from_winner(None, ai_player=P1)        # draw -> unchanged
    assert ai.level == "medium"


def test_choose_move_uses_current_level_depth():
    b = Board()
    ai = AdaptiveAI("easy")
    ai.choose_move(b)
    assert ai.ai.depth == LEVELS["easy"]
    ai.update(WIN)
    ai.update(WIN)                                   # easy -> medium -> hard
    ai.choose_move(b)
    assert ai.ai.depth == LEVELS["hard"]


def test_search_stats_are_passed_through():
    ai = AdaptiveAI("medium")
    ai.choose_move(Board())
    assert ai.nodes_explored == ai.ai.nodes_explored > 0
    assert ai.last_move_time == ai.ai.last_move_time > 0


def test_choose_move_is_legal_and_board_unchanged():
    b = Board()
    for c in (3, 3, 2, 4):
        b.drop(c)
    before = ([r[:] for r in b.grid], b.moves[:], b.current)
    move = AdaptiveAI("medium", seed=0).choose_move(b)
    assert move in b.legal_moves()
    assert ([r[:] for r in b.grid], b.moves[:], b.current) == before


def test_history_records_each_game():
    ai = AdaptiveAI("medium")
    ai.update(WIN)
    ai.update(DRAW)
    assert ai.history == [(WIN, "medium", "hard"), (DRAW, "hard", "hard")]


def test_works_with_play_game_and_adapts_over_games():
    # A random "player" always loses, so the AI should settle at the easiest level.
    ai = AdaptiveAI("hard", seed=0)
    for g in range(8):
        player = RandomAI(g)
        if g % 2 == 0:
            winner = play_game(ai, player); ai_side = P1
        else:
            winner = play_game(player, ai); ai_side = P2
        ai.update_from_winner(winner, ai_side)
    assert ai.level == "easy"


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    print(f"\nAll {len(tests)} tests passed.")
