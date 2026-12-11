# ---------- Experiment: Minimax vs Alpha-Beta ----------
# Usage:
#   python Experiments.py                   run with 20 random positions
#   python Experiments.py --positions 50    use more positions
#
# Question answered: does Alpha-Beta choose the same moves as Minimax while
# exploring fewer nodes, and how much does centre-first move ordering help?
#
# Each position is 8 random moves into a game. At every depth, each AI chooses a
# move and we record the average nodes explored and time per move. The table is
# printed and saved to results/nodes.csv.

import argparse
import csv
import os
import random

from Board import Board
from Minimax import MinimaxAI
from AlphaBeta import AlphaBetaAI

RESULTS_DIR = "results"


def save_csv(name, header, rows):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, name)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"(saved {path})")


def print_table(header, rows):
    widths = [max(len(str(x)) for x in col) for col in zip(header, *rows)]
    line = "  ".join(f"{h:<{w}}" for h, w in zip(header, widths))
    print(line)
    print("-" * len(line))
    for row in rows:
        print("  ".join(f"{str(x):<{w}}" for x, w in zip(row, widths)))


def random_position(rng, plies):
    # A random, unfinished position `plies` moves into a game.
    while True:
        b = Board()
        for _ in range(plies):
            if b.is_over():
                break
            b.drop(rng.choice(b.legal_moves()))
        if not b.is_over():
            return b


def node_experiment(positions=20, plies=8, max_depth=6, max_minimax_depth=6, seed=0):
    # Minimax is only run up to max_minimax_depth because its cost grows ~7x per level.
    rng = random.Random(seed)
    boards = [random_position(rng, plies) for _ in range(positions)]
    print(f"\nNodes explored per move, averaged over {positions} random positions ({plies} moves in)\n")

    header = ["depth", "Minimax nodes", "AlphaBeta nodes (no order)", "AlphaBeta nodes (centre-first)",
              "Minimax ms", "AlphaBeta ms (centre-first)", "same move as Minimax"]
    rows = []
    for depth in range(1, max_depth + 1):
        totals = {"mm": [0, 0.0], "ab": [0, 0.0], "abo": [0, 0.0]}   # [nodes, seconds]
        same = checked = 0
        for b in boards:
            ab_ordered = AlphaBetaAI(depth, seed=1)
            ab_plain = AlphaBetaAI(depth, seed=1, move_ordering=False)
            move_ab = ab_ordered.choose_move(b)
            ab_plain.choose_move(b)
            totals["abo"][0] += ab_ordered.nodes_explored
            totals["abo"][1] += ab_ordered.last_move_time
            totals["ab"][0] += ab_plain.nodes_explored
            totals["ab"][1] += ab_plain.last_move_time

            if depth <= max_minimax_depth:
                mm = MinimaxAI(depth, seed=1)
                move_mm = mm.choose_move(b)
                totals["mm"][0] += mm.nodes_explored
                totals["mm"][1] += mm.last_move_time
                checked += 1
                same += move_mm == move_ab

        n = len(boards)
        has_mm = depth <= max_minimax_depth
        rows.append([
            depth,
            f"{totals['mm'][0] / n:,.0f}" if has_mm else "-",
            f"{totals['ab'][0] / n:,.0f}",
            f"{totals['abo'][0] / n:,.0f}",
            f"{1000 * totals['mm'][1] / n:.1f}" if has_mm else "-",
            f"{1000 * totals['abo'][1] / n:.1f}",
            f"{same}/{checked}" if has_mm else "-",
        ])

    print_table(header, rows)
    save_csv("nodes.csv", header, rows)


def main():
    parser = argparse.ArgumentParser(description="Minimax vs Alpha-Beta node experiment")
    parser.add_argument("--positions", type=int, default=20, help="number of random positions")
    args = parser.parse_args()
    node_experiment(positions=args.positions)


if __name__ == "__main__":
    main()