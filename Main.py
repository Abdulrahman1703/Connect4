# Play Connect 4 in the terminal
from Board import COLS, P1, P2
from game import play_game
from Random_AI import RandomAI


class HumanPlayer:
    name = "Human"

    def choose_move(self, board):
        while True:
            try:
                col = int(input(f"Your move (0-{COLS - 1}): "))
                if board.is_legal(col):
                    return col
            except ValueError:
                pass
            print("Invalid or full column, try again.")


def main():
    print("Connect 4: you are X and move first.\n")
    winner = play_game(HumanPlayer(), RandomAI(), verbose=True)
    print({P1: "\nYou win!", P2: "\nThe AI wins.", None: "\nDraw."}[winner])


if __name__ == "__main__":
    main()
