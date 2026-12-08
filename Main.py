# Play Connect 4 in the terminal: python Main.py
#
# Modes:
#   1. Human vs AI   - choose Random, Minimax or Alpha-Beta, its depth, and who moves first
#   2. AI vs AI      - watch two AIs play each other
#
# Optionally prints the heuristic score after every move (from X's point of view)
# so you can check that Heuristic.evaluate() agrees with what you see on the board.
from Board import Board, COLS, P1, P2
from Heuristic import evaluate
from Random_AI import RandomAI
from Minimax import MinimaxAI
from AlphaBeta import AlphaBetaAI

SYMBOL = {P1: "X", P2: "O"}
MAX_DEPTH = {"minimax": 6, "alphabeta": 8}      # deeper than this gets slow in Python


class HumanPlayer:
    name = "Human"

    def choose_move(self, board):
        while True:
            text = input(f"Your move (0-{COLS - 1}, q to quit): ").strip().lower()
            if text == "q":
                raise KeyboardInterrupt
            try:
                col = int(text)
                if board.is_legal(col):
                    return col
            except ValueError:
                pass
            print("Invalid or full column, try again.")


def ask_choice(prompt, options):
    # Keep asking until the answer is one of `options`.
    while True:
        answer = input(prompt).strip().lower()
        if answer in options:
            return answer
        print(f"Please enter one of: {', '.join(options)}")


def ask_ai(label):
    # Ask which AI to use for `label` (e.g. "the AI" or "X"), and build it.
    print(f"\nChoose {label}:")
    print("  1. Random")
    print("  2. Minimax")
    print("  3. Alpha-Beta")
    kind = {"1": "random", "2": "minimax", "3": "alphabeta"}[ask_choice("> ", ["1", "2", "3"])]
    if kind == "random":
        return RandomAI()
    top = MAX_DEPTH[kind]
    depth = int(ask_choice(f"Search depth (1-{top}): ", [str(d) for d in range(1, top + 1)]))
    return MinimaxAI(depth) if kind == "minimax" else AlphaBetaAI(depth)


def play(players, show_eval):
    # players: {P1: player, P2: player}. Returns the winner (P1, P2 or None).
    board = Board()
    print(f"\n{board}")
    while not board.is_over():
        mover = board.current
        player = players[mover]
        if not isinstance(player, HumanPlayer):
            print(f"\n{SYMBOL[mover]} ({player.name}) is thinking...")
        col = player.choose_move(board)
        board.drop(col)

        print(f"\n{SYMBOL[mover]} ({player.name}) plays column {col}")
        if hasattr(player, "nodes_explored"):
            print(f"  searched {player.nodes_explored:,} nodes in {player.last_move_time:.3f}s")
        print(f"\n{board}")
        if show_eval:
            print(f"  heuristic score (X's view): {evaluate(board, P1):+d}")
    return board.winner


def main():
    print("=== Connect 4 ===\n")
    print("  1. Human vs AI")
    print("  2. AI vs AI")
    mode = ask_choice("> ", ["1", "2"])

    if mode == "1":
        ai = ask_ai("your opponent")
        first = ask_choice("\nDo you want to move first (X)? (y/n): ", ["y", "n"])
        human = HumanPlayer()
        players = {P1: human, P2: ai} if first == "y" else {P1: ai, P2: human}
        you = SYMBOL[P1] if first == "y" else SYMBOL[P2]
        print(f"\nYou are {you}. Columns are numbered 0-{COLS - 1}.")
    else:
        players = {P1: ask_ai("player X (moves first)"), P2: ask_ai("player O")}

    show_eval = ask_choice("\nShow heuristic score after each move? (y/n): ", ["y", "n"]) == "y"

    try:
        winner = play(players, show_eval)
    except (KeyboardInterrupt, EOFError):
        print("\nGame ended.")
        return

    if winner is None:
        print("\nDraw.")
    else:
        print(f"\n{SYMBOL[winner]} ({players[winner].name}) wins!")


if __name__ == "__main__":
    main()