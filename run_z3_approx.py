import approx_q_agent
import argparse, time
import z3solver
from board import Board

def run(n, num_mines, num_trials, animate, train_episodes=300, reward_mode="cascade", show_weights=False):
    agent = approx_q_agent.train(n, num_mines, train_episodes, reward_mode, show_weights, use_z3=True)
    wins = 0
    total_moves = 0
    loss_revealed = []
    start_time = time.time()
    for i in range(num_trials):
        board = Board(n, num_mines, verbose=animate)
        won, moves = z3solver.solve(board, animate, fallback=agent.get_action)
        if won:
            wins += 1
        else:
            safe_revealed = sum(cell not in ('covered', 'flagged', 'lost') for row in board.grid for cell in row)
            loss_revealed.append(safe_revealed / (n * n - num_mines) * 100)
        total_moves += moves
        if not animate:
            print(f'\r{(i+1)*100//num_trials}% complete ({i+1}/{num_trials})', end='')

    if not animate:
        print("\r\033[K", end="")

    finish_time = time.time()
    elapsed_time = finish_time-start_time
    win_rate = (wins/num_trials)*100
    avg_moves = total_moves/num_trials

    print(f'Time taken: {elapsed_time:.2f}s')
    print(f'Win percentage: {win_rate:.2f}% ({wins}/{num_trials})')
    print(f"Avg moves: {avg_moves:.2f}")
    if loss_revealed:
        print(f"Avg % safe tiles revealed (losses): {sum(loss_revealed) / len(loss_revealed):.2f}%")
    else:
        print("Avg % safe tiles revealed (losses): N/A (0 losses)")

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('n', nargs='?', type=int, default=10)
    parser.add_argument('num_mines', nargs='?', type=int, default=10)
    parser.add_argument('num_trials', nargs='?', type=int, default=100000)
    parser.add_argument('-a', '--animate', action='store_true')
    parser.add_argument('train_episodes', nargs='?', type=int, default=300)
    parser.add_argument('-r', '--reward', choices=['cascade', 'survival', 'risk'], default='cascade')
    parser.add_argument('-w', '--weights', action='store_true')
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()
    run(args.n, args.num_mines, args.num_trials, args.animate, args.train_episodes, args.reward, args.weights)