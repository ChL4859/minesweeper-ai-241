import argparse, time
from approx_q_agent import solve, train
from board import Board

def run(n, num_mines, num_trials, animate, train_episodes=300):
    agent = train(n, num_mines, train_episodes)

    wins = 0
    total_moves = 0
    loss_revealed = []
    start = time.time()

    for i in range(num_trials):
        board = Board(n, num_mines, verbose=animate)
        won, moves, pct_revealed = solve(board, agent, training=False, animate=animate)
        if won:
            wins += 1
        else:
            loss_revealed.append(pct_revealed)
        total_moves += moves
        if not animate:
            print(f'\r{(i+1)*100//num_trials}% complete ({i+1}/{num_trials})', end='')

    if not animate:
        print("\r\033[K", end="")

    elapsed = time.time() - start
    win_rate = (wins / num_trials) * 100
    avg_moves = total_moves / num_trials

    print(f"Time taken: {elapsed:.2f}s")
    print(f"Win percentage: {win_rate:.2f}% ({wins}/{num_trials})")
    print(f"Avg moves: {avg_moves:.2f}")
    if len(loss_revealed) > 0:
        avg_loss_pct = sum(loss_revealed) / len(loss_revealed)
        print(f"Avg % safe tiles revealed (losses): {avg_loss_pct:.2f}%")
    else:
        print("Avg % safe tiles revealed (losses): N/A (0 losses)")

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('n', nargs='?', type=int, default=10)
    parser.add_argument('num_mines', nargs='?', type=int, default=10)
    parser.add_argument('num_trials', nargs='?', type=int, default=100000)
    parser.add_argument('-a', '--animate', action='store_true')
    parser.add_argument('train_episodes', nargs='?', type=int, default=300)
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()
    run(args.n, args.num_mines, args.num_trials, args.animate, args.train_episodes)