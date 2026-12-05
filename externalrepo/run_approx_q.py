import sys, time
from approx_q_agent import solve, train
from board import Board

def main():
    if len(sys.argv) < 4:
        print("Usage: python run_approx_q.py n num_mines num_trials [train_episodes]")
        sys.exit(1)

    n = int(sys.argv[1])
    num_mines = int(sys.argv[2])
    num_trials = int(sys.argv[3])
    train_episodes = 300
    if len(sys.argv) > 4:
        train_episodes = int(sys.argv[4])

    agent = train(n, num_mines, train_episodes)

    wins = 0
    total_moves = 0
    loss_revealed = []
    start = time.time()

    for i in range(num_trials):
        board = Board(n, num_mines, verbose=False)
        won, moves, pct_revealed = solve(board, agent, training=False)
        if won:
            wins += 1
        else:
            loss_revealed.append(pct_revealed)
        total_moves += moves

    elapsed = time.time() - start
    win_rate = (wins / num_trials) * 100
    avg_moves = total_moves / num_trials

    print(f"\nTime taken: {elapsed:.2f}s")
    print(f"Win rate: {win_rate:.2f}% ({wins}/{num_trials})")
    print(f"Avg moves: {avg_moves:.2f}")
    if len(loss_revealed) > 0:
        avg_loss_pct = sum(loss_revealed) / len(loss_revealed)
        print(f"Avg % safe tiles revealed (losses): {avg_loss_pct:.2f}%")

if __name__ == "__main__":
    main()