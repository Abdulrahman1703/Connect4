# Play Connect 4 in the terminal: python Main.py
#
# Modes:
#   1. Human vs AI        - Random, Minimax, Alpha-Beta, Easy/Medium/Hard, or Adaptive
#   2. AI vs AI           - watch two AIs play each other
#   3. Adaptive demo      - the adaptive AI plays several games against a simulated
#                           player and you watch its difficulty level change
#
# In a game: type a column number, 'r' to resign (counts as a loss), 'q' to quit.
# The Adaptive AI gets harder when you win and easier when you lose (or resign).
# Optionally prints the heuristic score after every move (from X's point of view).
from Board import Board, COLS, P1, P2
from game import play_game
from Heuristic import evaluate
from Random_AI import RandomAI
from Minimax import MinimaxAI
from AlphaBeta import AlphaBetaAI
from Difficulty import LEVELS, make_ai
from AdaptiveAI import AdaptiveAI
from SimulatedPlayer import PRESETS, make_player

SYMBOL = {P1: "X", P2: "O"}
MAX_DEPTH = {"minimax": 6, "alphabeta": 8}      # deeper than this gets slow in Python

ADAPTIVE_START = "medium"    # level the adaptive AI starts at
ADAPTIVE_STREAK = 1          # results in a row needed before the level changes


class Resign(Exception):
    pass


class HumanPlayer:
    name = "Human"

    def choose_move(self, board):
        while True:
            text = input(f"Your move (0-{COLS - 1}, r = resign, q = quit): ").strip().lower()
            if text == "q":
                raise KeyboardInterrupt
            if text == "r":
                raise Resign
            try:
                col = int(text)
                if board.is_legal(col):
                    return col
            except ValueError:
                pass
            print("Invalid or full column, try again.")


# ---------- menus ----------
def ask_choice(prompt, options):
    # Keep asking until the answer is one of `options`.
    while True:
        answer = input(prompt).strip().lower()
        if answer in options:
            return answer
        print(f"Please enter one of: {', '.join(options)}")


def ask_int(prompt, low, high):
    return int(ask_choice(prompt, [str(n) for n in range(low, high + 1)]))


def ask_ai(label, allow_adaptive):
    # Ask which AI to use for `label` and build it.
    menu = [
        ("random", "Random"),
        ("minimax", "Minimax (choose depth)"),
        ("alphabeta", "Alpha-Beta (choose depth)"),
        ("easy", f"Easy (depth {LEVELS['easy']})"),
        ("medium", f"Medium (depth {LEVELS['medium']})"),
        ("hard", f"Hard (depth {LEVELS['hard']})"),
    ]
    if allow_adaptive:
        menu.append(("adaptive", f"Adaptive (starts {ADAPTIVE_START}; harder when you win, easier when you lose)"))

    print(f"\nChoose {label}:")
    for i, (_, text) in enumerate(menu, start=1):
        print(f"  {i}. {text}")
    kind = menu[ask_int("> ", 1, len(menu)) - 1][0]

    if kind == "random":
        return RandomAI()
    if kind in ("minimax", "alphabeta"):
        depth = ask_int(f"Search depth (1-{MAX_DEPTH[kind]}): ", 1, MAX_DEPTH[kind])
        return MinimaxAI(depth) if kind == "minimax" else AlphaBetaAI(depth)
    if kind == "adaptive":
        return AdaptiveAI(ADAPTIVE_START, streak_needed=ADAPTIVE_STREAK)
    return make_ai(kind)


# ---------- playing one game ----------
def play(players, show_eval):
    # players: {P1: player, P2: player}. Returns (winner, resigned).
    board = Board()
    print(f"\n{board}")
    while not board.is_over():
        mover = board.current
        player = players[mover]
        if not isinstance(player, HumanPlayer):
            print(f"\n{SYMBOL[mover]} ({player.name}) is thinking...")
        try:
            col = player.choose_move(board)
        except Resign:
            return (P2 if mover == P1 else P1), True
        board.drop(col)

        print(f"\n{SYMBOL[mover]} ({player.name}) plays column {col}")
        if hasattr(player, "nodes_explored"):
            print(f"  searched {player.nodes_explored:,} nodes in {player.last_move_time:.3f}s")
        print(f"\n{board}")
        if show_eval:
            print(f"  heuristic score (X's view): {evaluate(board, P1):+d}")
    return board.winner, False


def announce(winner, resigned, players):
    if resigned:
        print(f"\nYou resigned. {SYMBOL[winner]} ({players[winner].name}) wins.")
    elif winner is None:
        print("\nDraw.")
    else:
        print(f"\n{SYMBOL[winner]} ({players[winner].name}) wins!")


# ---------- modes ----------
def human_or_ai_games(human_vs_ai):
    if human_vs_ai:
        ai = ask_ai("your opponent", allow_adaptive=True)
        first = ask_choice("\nDo you want to move first (X)? (y/n): ", ["y", "n"])
        human = HumanPlayer()
        players = {P1: human, P2: ai} if first == "y" else {P1: ai, P2: human}
        ai_side = P2 if first == "y" else P1
        print(f"\nYou are {SYMBOL[P1] if first == 'y' else SYMBOL[P2]}. Columns are numbered 0-{COLS - 1}.")
    else:
        players = {P1: ask_ai("player X (moves first)", False), P2: ask_ai("player O", False)}
        ai_side = None

    show_eval = ask_choice("\nShow heuristic score after each move? (y/n): ", ["y", "n"]) == "y"

    while True:
        winner, resigned = play(players, show_eval)
        announce(winner, resigned, players)

        adaptive = players[ai_side] if ai_side is not None else None
        if isinstance(adaptive, AdaptiveAI):
            adaptive.update_from_winner(winner, ai_side)
            result, before, after = adaptive.history[-1]
            outcome = {"win": "You won", "loss": "You lost", "draw": "Draw"}[result]
            if before == after:
                print(f"Adaptive AI: {outcome}, level stays {after} (depth {adaptive.depth}).")
            else:
                print(f"Adaptive AI: {outcome}, level {before} -> {after} (depth {adaptive.depth}).")

        if ask_choice("\nPlay again? (y/n): ", ["y", "n"]) == "n":
            break


def adaptive_demo():
    print("\nSimulated player to play against the adaptive AI:")
    kinds = list(PRESETS)
    for i, kind in enumerate(kinds, start=1):
        p = PRESETS[kind]
        print(f"  {i}. {kind.capitalize()} (depth {p['depth']}, blunders {p['blunder_rate']:.0%} of moves)")
    kind = kinds[ask_int("> ", 1, len(kinds)) - 1]
    games = ask_int("Number of games (1-20): ", 1, 20)

    ai = AdaptiveAI(ADAPTIVE_START, streak_needed=ADAPTIVE_STREAK, seed=0)
    ai_wins = draws = 0
    print(f"\nAdaptive AI starts at {ai.level}. A win for the player makes it harder, a loss easier.\n")
    print(f"{'Game':<5} {'AI level':<9} {'AI plays':<9} {'Result':<12} {'Next level'}")
    for g in range(games):
        player = make_player(kind, seed=g)
        ai_first = g % 2 == 0                         # alternate who moves first
        level = ai.level
        if ai_first:
            winner = play_game(ai, player)
            ai_side = P1
        else:
            winner = play_game(player, ai)
            ai_side = P2
        ai.update_from_winner(winner, ai_side)
        if winner is None:
            result, draws = "Draw", draws + 1
        elif winner == ai_side:
            result, ai_wins = "AI wins", ai_wins + 1
        else:
            result = "Player wins"
        print(f"{g + 1:<5} {level:<9} {SYMBOL[ai_side]:<9} {result:<12} {ai.level}")
    print(f"\nAI won {ai_wins}, drew {draws}, lost {games - ai_wins - draws} of {games} games.")


def main():
    print("=== Connect 4 ===\n")
    print("  1. Human vs AI")
    print("  2. AI vs AI")
    print("  3. Adaptive difficulty demo (AI vs simulated player)")
    mode = ask_choice("> ", ["1", "2", "3"])
    try:
        if mode == "3":
            adaptive_demo()
        else:
            human_or_ai_games(human_vs_ai=(mode == "1"))
    except (KeyboardInterrupt, EOFError):
        print("\nGame ended.")


if __name__ == "__main__":
    main()