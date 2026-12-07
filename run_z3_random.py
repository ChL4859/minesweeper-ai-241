import sys, time
import argparse, time
import z3solver
from board import Board
import random


def random_fallback(board):
    covered = [(r, c) for r in range(board.n) for c in range(board.n)
               if board.is_masked(r, c)]
    return random.choice(covered) if covered else None

def run(n, num_mines, num_trials, animate, train_episodes=300):
    wins = 0
    total_moves = 0
    loss_revealed = []
    start_time = time.time()
    for i in range(num_trials):
        board = Board(n, num_mines, verbose=animate)
        won, moves = z3solver.solve(board, num_mines, animate, fallback=random_fallback)
        if won:
            wins += 1
        total_moves += moves
        if not animate:
            print(f'\r{(i+1)*100//num_trials}% complete ({i+1}/{num_trials})', end='')
            
        finish_time = time.time()
        elapsed_time = finish_time-start_time
        win_rate = (wins/num_trials)*100
        avg_moves = total_moves/num_trials
        
    print(f'Time taken: {elapsed_time:.2f}s')
    print(f'Win percentage: {win_rate:.2f}% ({wins}/{num_trials})')
    print(f"Avg moves: {avg_moves:.2f}")
    if len(loss_revealed) > 0:
        avg_loss_pct = sum(loss_revealed) / len(loss_revealed)
        print(f"Avg % safe tiles revealed (losses): {avg_loss_pct:.2f}%")



def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('n', nargs='?', type=int, default=10)
    parser.add_argument('num_mines', nargs='?', type=int, default=10)
    parser.add_argument('num_trials', nargs='?', type=int, default=100000)
    parser.add_argument('-a', '--animate', action='store_true')
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()
    run(args.n, args.num_mines, args.num_trials, args.animate, args.train_episodes)