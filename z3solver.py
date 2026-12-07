import z3;
from z3 import Bool, And, Or, Not, Solver, sat, IntVector
from board import Board
import random, time

#may need to change with adding the q-learning!!
def solve(board, animate=False, fallback=None):
    """Play one full game. Returns True if the game was won."""
    moves_made = 0
    board.verbose = animate
    board.move((random.randrange(board.n), random.randrange(board.n)))  # first click
    moves_made += 1

    while not board.is_game_done():
        moves = [c for c in find_moves(board) if board.is_masked(*c)]
        if moves:
            for cell in moves:
                if board.is_game_done():
                    break
                if board.is_masked(*cell):   # a cascade may already have opened it
                    board.move(cell)
                    moves_made += 1
        else:
            guess = fallback(board) if fallback else None
            if guess is None:          # no fallback, or no legal cells left
                break
            board.move(guess)
            moves_made += 1
        if animate:
            time.sleep(0.3)

    return board.won, moves_made

def rand_choice_solve(board, animate=False):
    """Play one full game. Returns True if the game was won."""
    board.verbose = animate
    board.move((random.randrange(board.n), random.randrange(board.n)))  # first click

    while not board.is_game_done():
        moves = [c for c in find_moves(board) if board.is_masked(*c)]
        if not moves:                    # solver has nothing to offer
            covered_cells = [
                (r, c)
                for r in range(board.n)
                for c in range(board.n)
                if board.grid[r][c] == 'covered'
            ]
            if not covered_cells:
                break
            rand_move = random.choice(covered_cells)
            board.move(rand_move)
            
        else:
            for cell in moves:
                if board.is_game_done():
                    break
                if board.is_masked(*cell):   # a cascade may already have opened it
                    board.move(cell)
            if animate:
                time.sleep(0.3)

    return board.won

def find_moves(field, animate=False):
    all_neighbours = set()
    all_having_neighbours = []
    pos_to_neighbour = {}

    for x in range(field.n):
        for y in range(field.n):
            if field.is_masked(x, y):
                continue
            n = field.get_neighbours(x, y, True)
            
            if len(n) == 0:
                continue

            neighs = [tuple(p) for p in n]
            all_having_neighbours.append((x, y))
            all_neighbours.update(neighs)
            pos_to_neighbour[(x, y)] = neighs
    
    # convert to strongly ordered lists
    all_neighbours = list(all_neighbours)
    neighbour_to_index = {cell: i for i, cell in enumerate(all_neighbours)}
    
    s = Solver()
    # construct candidates from open neighbours
    num_candidates = len(all_neighbours)
    unmask_candidates = IntVector('v', num_candidates)
    for i in range(num_candidates): # constrain to boolean values
        s.add(Or(unmask_candidates[i] == 0, unmask_candidates[i] == 1))

    # iterate through all fields having neighbours 
    # and add their respective values as conditions to the solver
    for pos in all_having_neighbours:
        x, y = pos
        total = sum(unmask_candidates[neighbour_to_index[n]] for n in pos_to_neighbour[pos])
        # all neighbouring mines added up must equal the field's value
        s.add(total == field.get_value(x, y)) 

    assert s.check() == z3.sat # if its not sat our minesweeper field is broken

    # see if we can be sure of any pos to be free of a mine
    safe_fields = []
    for i in range(num_candidates):
        s.push()
        s.add(unmask_candidates[i] == 1) # can it be a mine?
        if s.check() == z3.unsat: # it can never be a mine!
            safe_fields.append(i)

        s.pop()
    safe_fields = [all_neighbours[i] for i in safe_fields]
    
    return safe_fields