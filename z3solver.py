import z3;
from z3 import Bool, And, Or, Not, Solver, sat, IntVector
from board import Board
import random, time

#may need to change with adding the q-learning!!
def solve(board, animate=False):
    """Play one full game. Returns True if the game was won."""
    board.verbose = animate
    board.move((random.randrange(board.n), random.randrange(board.n)))  # first click

    while not board.is_game_done():
        moves = [c for c in find_moves(board) if board.is_masked(*c)]
        if not moves:                    # solver has nothing to offer
            break
        for cell in moves:
            if board.is_game_done():
                break
            if board.is_masked(*cell):   # a cascade may already have opened it
                board.move(cell)
        if animate:
            time.sleep(0.3)

    return board.won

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
    
    if safe_fields:
        return safe_fields
    if field.is_game_done():
        return [] # all done!
    # no logically 'safe' fields! 
    # we're stuck! lets sample a lot of possible game states 
    # and figure out a spot where theres least likely to be a mine!
    num_samples = 0
    all_vals = []
    while len(all_vals) < 1000 and s.check() == z3.sat:
        num_samples += 1
        m = s.model()
        nope = []
        results = []
        # Add condition that the input variables need to differ from the current ones
        for i in range(num_candidates):
            nope.append(m[unmask_candidates[i]] != unmask_candidates[i])
            results.append(m[unmask_candidates[i]].as_long())
        all_vals.append(results)

        s.add(Or(nope))
    if num_samples == 0:
        return [] # no possible moves to be made
    
    mine_counts = [sum(row[col] for row in all_vals)
                   for col in range(num_candidates)]
    best = min(range(num_candidates), key=lambda c: mine_counts[c])
    return [all_neighbours[best]]