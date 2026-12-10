# Final Project
*Chloe Lee, Michael Li, Jeremy You*

## 1. Setup & Installation

### Step 1: Download the Repository

Clone the repository via Git (or download and extract the ZIP archive from GitHub):

```bash
git clone https://github.com/ChL4859/minesweeper-ai-241.git
cd minesweeper-ai-241
```

### Step 2: Install Dependencies

* **Python:** Python 3.8+
* **External Library:** `z3-solver` 

```bash
pip install z3-solver
```

*(Note: Depending on your system configuration, use `python` or `python3` to invoke Python 3.)*

## 2. How to Run All Experiments

To reproduce the complete 100-trial benchmark across all three difficulty levels (Easy: 9x9 10 mines; Medium: 16x16, 40 mines; Hard: 22x22, 99 mines) and all agent configurations (Approx Q, Z3 + Random, Z3 + Tabular Q, and Z3 + Approx Q across cascade, survival, and risk reward strategies):

```bash
python3 run_all.py
```

* **Output:** Training times, converged 9-feature linear weights for each Z3 + Approx Q reward strategies, evaluation runtime, win percentage, average moves per game, and average percentage of safe tiles revealed on lost games.
* **Expected runtime:** ~20–25 minutes.

## 3. Running Individual Tests

### A. Z3 SAT Solver + Approximate Q-Learning (`run_z3_approx.py`)

```bash
python3 run_z3_approx.py <board_size> <num_mines> <num_trials> <train_episodes> -r <reward_mode> [-w] [-a]
```

* `<reward_mode>`: `cascade`, `survival`, or `risk`.
* `-w` / `--weights`: Print converged feature weights after training.
* `-a` / `--animate`: Render step-by-step board states in the terminal during evaluation (recommended with `num_trials = 1`).

**Examples:**

```bash
# Hard board (22x22, 99 mines)
python3 run_z3_approx.py 22 99 100 300 -r risk -w

# A single animated game on Easy (9x9, 10 mines)
python3 run_z3_approx.py 9 10 1 300 -r survival -a
```

### B. Baseline Runners

```bash
# Approximate Q-Learning
python3 run_approx_q.py <board_size> <num_mines> <num_trials> <train_episodes> [-a]

# Z3 SAT Solver + Uniform Random Guessing
python3 run_z3_random.py <board_size> <num_mines> <num_trials> [-a]

# Z3 SAT Solver + Tabular Q-Learning
python3 run_z3_tabular.py <board_size> <num_mines> <num_trials> <train_episodes> [-a]
```

### C. Interactive Manual Play (`play.py`)

```bash
python3 play.py 9 10
```

* Enter `r c` to reveal a cell or `flag r c` to place/remove a flag (`q` to quit).