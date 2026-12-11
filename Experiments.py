# ---------- Experiments: validation for the project ----------
# Usage:
#   python Experiments.py nodes                 Minimax vs Alpha-Beta: nodes and time by depth
#   python Experiments.py strength              AI-vs-AI matches between difficulty levels
#   python Experiments.py balance               adaptive vs fixed difficulty against simulated players
#   python Experiments.py all
# Options: --games N  --positions N  --players beginner average strong
# Every table is also saved as a CSV file in the results/ folder.
#
# What each experiment answers (see the project proposal):
#   nodes    - does Alpha-Beta choose the same moves as Minimax with fewer nodes?
#   strength - are the Easy/Medium/Hard depths clearly different in strength?
#   balance  - does adaptive difficulty give a more balanced game (AI score near
#              0.5) than a fixed level, for players of different skill?

import argparse
import csv
import os
import random

from Board import Board, P1, P2
from Random_AI import RandomAI
from Minimax import MinimaxAI
from AlphaBeta import AlphaBetaAI
from Difficulty import make_ai, depth_for
from AdaptiveAI import AdaptiveAI
from SimulatedPlayer import PRESETS, make_player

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


def play_with_stats(p1, p2):
    # Play one game. Returns the winner and, per side, moves / total time / total nodes.
    board = Board()
    players = {P1: p1, P2: p2}
    stats = {P1: [0, 0.0, 0], P2: [0, 0.0, 0]}
    while not board.is_over():
        side = board.current
        col = players[side].choose_move(board)
        stats[side][0] += 1
        stats[side][1] += getattr(players[side], "last_move_time", 0.0)
        stats[side][2] += getattr(players[side], "nodes_explored", 0)
        board.drop(col)
    return board.winner, stats


# ---------- experiment 1: nodes ----------
def random_position(rng, plies):
    while True:
        b = Board()
        for _ in range(plies):
            if b.is_over():
                break
            b.drop(rng.choice(b.legal_moves()))
        if not b.is_over():
            return b


def node_experiment(positions=20, plies=8, max_depth=6, max_minimax_depth=5, seed=0):
    rng = random.Random(seed)
    boards = [random_position(rng, plies) for _ in range(positions)]
    print(f"\nNodes explored per move, averaged over {positions} random positions ({plies} moves in)\n")
    header = ["depth", "Minimax nodes", "AlphaBeta nodes (no order)", "AlphaBeta nodes (centre-first)",
              "Minimax ms", "AlphaBeta ms (centre-first)", "same move as Minimax"]
    rows = []
    for depth in range(1, max_depth + 1):
        totals = {"mm": [0, 0.0], "ab": [0, 0.0], "abo": [0, 0.0]}
        same = checked = 0
        for b in boards:
            ab_o = AlphaBetaAI(depth, seed=1)
            ab_n = AlphaBetaAI(depth, seed=1, move_ordering=False)
            move_ab = ab_o.choose_move(b)
            ab_n.choose_move(b)
            totals["abo"][0] += ab_o.nodes_explored; totals["abo"][1] += ab_o.last_move_time
            totals["ab"][0] += ab_n.nodes_explored; totals["ab"][1] += ab_n.last_move_time
            if depth <= max_minimax_depth:
                mm = MinimaxAI(depth, seed=1)
                move_mm = mm.choose_move(b)
                totals["mm"][0] += mm.nodes_explored; totals["mm"][1] += mm.last_move_time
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


# ---------- experiment 2: strength of the levels ----------
def match(make_a, make_b, games):
    # make_a / make_b: seed -> player. Alternates who moves first. Returns stats for A.
    a_wins = b_wins = draws = 0
    a_moves = a_time = a_nodes = 0
    for g in range(games):
        a, b = make_a(g), make_b(10_000 + g)
        if g % 2 == 0:
            winner, stats = play_with_stats(a, b); a_side = P1
        else:
            winner, stats = play_with_stats(b, a); a_side = P2
        if winner is None:
            draws += 1
        elif winner == a_side:
            a_wins += 1
        else:
            b_wins += 1
        a_moves += stats[a_side][0]; a_time += stats[a_side][1]; a_nodes += stats[a_side][2]
    return a_wins, b_wins, draws, a_time / a_moves, a_nodes / a_moves


def strength_experiment(games=100):
    print(f"\nStrength of each level: {games} games per pairing, alternating who moves first\n")
    pairs = [
        ("Easy", lambda s: make_ai("easy", s), "Random", lambda s: RandomAI(s)),
        ("Medium", lambda s: make_ai("medium", s), "Easy", lambda s: make_ai("easy", s)),
        ("Hard", lambda s: make_ai("hard", s), "Medium", lambda s: make_ai("medium", s)),
        ("Hard", lambda s: make_ai("hard", s), "Easy", lambda s: make_ai("easy", s)),
    ]
    header = ["player A", "player B", "A wins", "B wins", "draws", "A ms/move", "A nodes/move"]
    rows = []
    for name_a, make_a, name_b, make_b in pairs:
        aw, bw, dr, t, nodes = match(make_a, make_b, games)
        rows.append([name_a, name_b, aw, bw, dr, f"{1000 * t:.1f}", f"{nodes:,.0f}"])
    print_table(header, rows)
    save_csv("strength.csv", header, rows)


# ---------- experiment 3: balance of adaptive vs fixed ----------
def session(make_ai_for_game, adaptive, kind, games):
    # Play `games` games against a simulated player. Returns (ai wins, draws, losses, mean depth).
    wins = draws = losses = 0
    depths = []
    for g in range(games):
        ai = adaptive if adaptive is not None else make_ai_for_game(g)
        player = make_player(kind, seed=g)
        depths.append(ai.depth)
        if g % 2 == 0:
            winner, _ = play_with_stats(ai, player); ai_side = P1
        else:
            winner, _ = play_with_stats(player, ai); ai_side = P2
        if winner is None:
            draws += 1
        elif winner == ai_side:
            wins += 1
        else:
            losses += 1
        if adaptive is not None:
            adaptive.update_from_winner(winner, ai_side)
    return wins, draws, losses, sum(depths) / len(depths)


def balance_experiment(games=30, kinds=None):
    kinds = kinds or list(PRESETS)
    print(f"\nBalance: AI score against simulated players ({games} games each, win = 1, draw = 0.5).")
    print("A perfectly balanced game has an AI score of 0.50; 'gap' is the distance from that.\n")
    configs = [
        ("Fixed Easy", lambda g: make_ai("easy", g), None),
        ("Fixed Medium", lambda g: make_ai("medium", g), None),
        ("Fixed Hard", lambda g: make_ai("hard", g), None),
        ("Adaptive (streak 1)", None, 1),
        ("Adaptive (streak 2)", None, 2),
    ]
    header = ["player", "AI", "AI wins", "draws", "AI losses", "AI score", "gap from 0.50", "mean AI depth"]
    rows = []
    for kind in kinds:
        for label, factory, streak in configs:
            adaptive = AdaptiveAI("medium", streak_needed=streak, seed=0) if streak else None
            w, d, l, depth = session(factory, adaptive, kind, games)
            score = (w + 0.5 * d) / games
            rows.append([kind, label, w, d, l, f"{score:.2f}", f"{abs(score - 0.5):.2f}", f"{depth:.1f}"])
    print_table(header, rows)
    # one file per run; a subset of players gets its own file so runs don't overwrite each other
    suffix = "" if set(kinds) == set(PRESETS) else "_" + "_".join(kinds)
    save_csv(f"balance{suffix}.csv", header, rows)


def main():
    parser = argparse.ArgumentParser(description="Connect 4 AI experiments")
    parser.add_argument("experiment", choices=["nodes", "strength", "balance", "all"])
    parser.add_argument("--games", type=int, default=None, help="games per pairing / session")
    parser.add_argument("--positions", type=int, default=20, help="positions for the nodes experiment")
    parser.add_argument("--players", nargs="+", choices=list(PRESETS), default=None)
    args = parser.parse_args()

    if args.experiment in ("nodes", "all"):
        node_experiment(positions=args.positions)
    if args.experiment in ("strength", "all"):
        strength_experiment(games=args.games or 100)
    if args.experiment in ("balance", "all"):
        balance_experiment(games=args.games or 30, kinds=args.players)


if __name__ == "__main__":
    main()