import random, time
import z3solver
from board import Board

class MinesweeperFeatureExtractor:
    def get_legal_actions(self, board):
        actions = []
        for r in range(board.n):
            for c in range(board.n):
                if board.grid[r][c] == 'covered':
                    actions.append((r, c))
        return actions

    def get_features(self, board, action):
        r, c = action
        feats = {"bias": 1.0}

        adj_ratios = []
        revealed_nums = 0
        covered_neighbors = 0
        highest_adj = 0

        for nr, nc in board.getNeighbors(r, c):
            if not board.isValid(nr, nc):
                continue

            val = board.grid[nr][nc]
            if val == 'covered':
                covered_neighbors += 1
            elif isinstance(val, int):
                revealed_nums += 1

                clue_covered = 0
                clue_flagged = 0                                      
                for nnr, nnc in board.getNeighbors(nr, nc):
                    if board.isValid(nnr, nnc):                        
                        if board.grid[nnr][nnc] == 'covered':         
                            clue_covered += 1
                        elif board.grid[nnr][nnc] == 'flagged':        
                            clue_flagged += 1                         

                eff_val = max(0, val - clue_flagged)                   
                if eff_val > highest_adj:                              
                    highest_adj = eff_val                              

                if clue_covered > 0:
                    adj_ratios.append(eff_val / clue_covered)

        if len(adj_ratios) > 0:
            feats["max_adj_mine_ratio"] = max(adj_ratios)
            feats["min_adj_mine_ratio"] = min(adj_ratios)
            feats["avg_adj_mine_ratio"] = sum(adj_ratios) / len(adj_ratios)
        else:
            feats["max_adj_mine_ratio"] = 0.0
            feats["min_adj_mine_ratio"] = 0.0
            feats["avg_adj_mine_ratio"] = 0.0

        feats["highest_adj_num"] = highest_adj / 8
        feats["adj_revealed_nums"] = revealed_nums / 8
        feats["adj_covered_cells"] = covered_neighbors / 8

        if revealed_nums == 0:
            feats["is_unconstrained"] = 1.0
        else:
            feats["is_unconstrained"] = 0.0

        total_covered = 0
        total_flagged = 0
        for row in board.grid:
            total_covered += row.count('covered')
            total_flagged += row.count('flagged')

        remaining_mines = max(0, board.num_mines - total_flagged)
        if total_covered > 0:
            feats["global_mine_density"] = remaining_mines / total_covered
        else:
            feats["global_mine_density"] = 0.0

        return feats

class MinesweeperApproximateQAgent:
    def __init__(self, alpha=0.01, epsilon=0.3, gamma=0.9):
        self.alpha = alpha
        self.epsilon = epsilon
        self.discount = gamma
        self.extractor = MinesweeperFeatureExtractor()
        self.weights = {}

    def weighted_sum(self, features):
        total = 0.0
        for feat in features:
            if feat in self.weights:
                total += self.weights[feat] * features[feat]
        return total

    def get_q_value(self, board, action):
        features = self.extractor.get_features(board, action)
        return self.weighted_sum(features)

    def compute_value_from_q_values(self, board):
        if board.is_game_done():
            return 0.0

        legal_actions = self.extractor.get_legal_actions(board)
        if len(legal_actions) == 0:
            return 0.0

        best_val = None
        for action in legal_actions:
            q_val = self.get_q_value(board, action)
            if best_val is None or q_val > best_val:
                best_val = q_val
        return best_val

    def compute_action_from_q_values(self, board):
        legal_actions = self.extractor.get_legal_actions(board)
        if len(legal_actions) == 0:
            return None

        best_val = None
        best_actions = []
        for action in legal_actions:
            q_val = self.get_q_value(board, action)
            if best_val is None or q_val > best_val:
                best_val = q_val
                best_actions = [action]
            elif q_val == best_val:
                best_actions.append(action)
        return random.choice(best_actions)

    def get_action(self, board):
        legal_actions = self.extractor.get_legal_actions(board)
        if len(legal_actions) == 0:
            return None

        if random.random() < self.epsilon:
            return random.choice(legal_actions)
        return self.compute_action_from_q_values(board)

    def update(self, pre_features, reward, next_board):
        old_q = self.weighted_sum(pre_features)
        if next_board.is_game_done():
            next_val = 0.0
        else:
            next_val = self.compute_value_from_q_values(next_board)

        diff = (reward + self.discount * next_val) - old_q
        for feat in pre_features:
            if feat not in self.weights:
                self.weights[feat] = 0.0
            self.weights[feat] += self.alpha * diff * pre_features[feat]

def count_revealed_safe_tiles(board):
    count = 0
    for r in range(board.n):
        for c in range(board.n):
            val = board.grid[r][c]
            if val not in ('covered', 'flagged', 'lost'):
                count += 1
    return count

def play_safe_moves(board):
    moves = 0
    while not board.is_game_done():
        safe, mines = z3solver.find_moves(board)                       # <-- CHANGED (unpack tuple)
        for r, c in mines:                                             # <-- ADDED
            if board.grid[r][c] == 'covered':                          # <-- ADDED
                board.flag(r, c)

        moved = False
        for cell in safe:
            if board.is_game_done():
                break
            if board.grid[cell[0]][cell[1]] == 'covered':
                board.move(cell)
                moves += 1
                moved = True
        if not moved:
            break
    return moves

def solve(board, agent, training=False, reward_mode="cascade", animate=False, use_z3=False):
    """Plays one full game."""
    moves = 0
    board.move((board.n // 2, board.n // 2))
    moves += 1
    if use_z3:
        moves += play_safe_moves(board)
    if animate:
        time.sleep(0.5)

    while not board.is_game_done():
        action = agent.get_action(board)
        if action is None:
            break

        if training:
            pre_features = agent.extractor.get_features(board, action)
            if reward_mode == "cascade":
                pre_revealed = count_revealed_safe_tiles(board)

        board.move(action)
        moves += 1
        if use_z3 and not board.is_game_done():
            moves += play_safe_moves(board)
        if animate:
            time.sleep(0.5)

        if training:
            if board.lost:
                reward = -100
            elif reward_mode == "survival":
                reward = 1
            elif reward_mode == "risk":
                highest_adj = pre_features["highest_adj_num"] * 8
                reward = 10 - 5 * highest_adj
            else:
                new_revealed = count_revealed_safe_tiles(board) - pre_revealed
                reward = 10 + new_revealed
            agent.update(pre_features, reward, board)

    total_safe = (board.n * board.n) - board.num_mines
    pct_revealed = (count_revealed_safe_tiles(board) / total_safe) * 100
    return board.won, moves, pct_revealed

def train(n, num_mines, episodes=300, reward_mode="cascade", show_weights=False, use_z3=False):
    agent = MinesweeperApproximateQAgent(alpha=0.01, epsilon=0.4, gamma=0.9)
    start = time.time()

    for ep in range(episodes):
        agent.epsilon = 0.4 - 0.35 * (ep / episodes)
        board = Board(n, num_mines, verbose=False)
        solve(board, agent, training=True, reward_mode=reward_mode, use_z3=use_z3)

    print(f"Training time taken: {time.time() - start:.2f}s")
    if show_weights:
        print("Weights:")
        for feat in sorted(agent.weights):
            print(f"  {feat}: {round(agent.weights[feat], 4)}")

    # Turn off learning and random exploration before testing
    agent.alpha = 0.0
    agent.epsilon = 0.0
    return agent