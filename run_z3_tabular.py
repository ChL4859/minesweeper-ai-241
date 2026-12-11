import random
import argparse, time
import z3solver
from mineEnvironment import mineEnvironment
from qlearningAgents import QLearningAgent
from board import Board

def run(n, num_mines, num_trials, animate, train_episodes=300):
    train_start = time.time()
    agent = train_tabular_agent(n, num_mines, train_episodes)
    print(f"Training time taken: {time.time() - train_start:.2f}s")
    fallback = make_tabular_fallback(agent)
    wins = 0
    total_moves = 0
    loss_revealed = []
    start_time = time.time()
    for i in range(num_trials):
        board = Board(n, num_mines, verbose=animate)
        won, moves = z3solver.solve(board, animate, fallback=fallback)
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
    print(f'Avg moves: {avg_moves:.2f}')
    if loss_revealed:
        print(f"Avg % safe tiles revealed (losses): {sum(loss_revealed) / len(loss_revealed):.2f}%")
    else:
        print("Avg % safe tiles revealed (losses): N/A (0 losses)")

def play_safe_moves(env):
    """z3 plays every provably safe move until stuck or game over."""
    board, count = env.board, 0
    while not board.is_game_done():
        safe_moves, mine_moves = z3solver.find_moves(board)            
        for r, c in mine_moves:                                       
            if board.grid[r][c] == 'covered':                         
                board.flag(r, c)                                       

        safe = [c for c in safe_moves if board.grid[c[0]][c[1]] == 'covered']  
        if not safe:
            break
        for cell in safe:
            if board.is_game_done():
                break
            if board.grid[cell[0]][cell[1]] == 'covered':
                board.move(cell)
                count += 1
    return count

def covered_count(state):
    grid, _ = state
    return sum(cell == 'covered' for row in grid for cell in row)

def play_episode(env, agent, training):
    env.reset()
    board = env.board
    board.move((random.randrange(env.n), random.randrange(env.n)))
    moves = 1 + play_safe_moves(env)

    if training:
        agent.startEpisode()

    while not board.is_game_done():
        state = env.getCurrentState()
        action = agent.getAction(state)
        if action is None:
            break

        env.doAction(action)
        moves += 1

        if not board.is_game_done():
            moves += play_safe_moves(env)      # z3 continues on the same board
            
        if board.won:
            reward = 10.0
        elif board.lost:
            reward = -10.0
        else:
            reward = 0.0

        next_state = env.getCurrentState()

        if training:
            agent.observeTransition(state, action, next_state, reward)

    if training:
        agent.stopEpisode()
    return board.won, moves

def train_tabular_agent(n, num_mines, episodes):
    env = mineEnvironment(n, num_mines)
    agent = QLearningAgent(actionFn=env.getPossibleActions,
                           numTraining=episodes,
                           epsilon=1.0, alpha=0.2, gamma=0.9)
    for ep in range(episodes):
        agent.epsilon = max(0.05, 1.0 - 0.95 * (ep / episodes))
        play_episode(env, agent, training=True)
    agent.epsilon = 0.0
    agent.alpha = 0.0
    return agent

def make_tabular_fallback(agent):
    """Wrap the agent so z3solver.solve can call it with a board."""
    def fallback(board):
        state = (tuple(tuple(row) for row in board.grid), board.is_game_done())
        return agent.getAction(state)
    return fallback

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