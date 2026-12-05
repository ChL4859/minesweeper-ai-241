# environment.py
# --------------
# Licensing Information:  You are free to use or extend these projects for
# educational purposes provided that (1) you do not distribute or publish
# solutions, (2) you retain this notice, and (3) you provide clear
# attribution to UC Berkeley, including a link to http://ai.berkeley.edu.
# 
# Attribution Information: The Pacman AI projects were developed at UC Berkeley.
# The core projects and autograders were primarily created by John DeNero
# (denero@cs.berkeley.edu) and Dan Klein (klein@cs.berkeley.edu).
# Student side autograding was added by Brad Miller, Nick Hay, and
# Pieter Abbeel (pabbeel@cs.berkeley.edu).


#!/usr/bin/python

import util
from externalrepo.board import Board

class mineEnvironment:
    
    def __init__(self, n=6, num_mines=6):
        self.n = n
        self.num_mines = num_mines
        self.reset()

    #Break Down State 
    def getCurrentState(self):
        """
        Returns the current state of enviornment
        """
        grid = tuple(tuple(row) for row in self.board.grid)
        return (grid, self.board.is_game_done())

    def getPossibleActions(self, state):
        """
          Returns possible actions the agent
          can take in the given state. Can
          return the empty list if we are in
          a terminal state.
        """
        grid, done = state
        if done:
            return []
        else:
            return [
                (r, c)
                for r in range(self.n)
                for c in range(self.n)
                if grid[r][c] == 'covered'
            ]

    def doAction(self, action):
        """
          Performs the given action in the current
          environment state and updates the enviornment.

          Returns a (reward, nextState) pair
        """
        prev_grid, _ = self.getCurrentState()
        self.board.move(action)
        next_state = self.getCurrentState()
        next_grid, _ = next_state
        if self.board.won:
            reward = 10.0
        elif self.board.lost:
            reward = -10.0
        else:
            prev_covered = sum(cell == 'covered' for row in prev_grid for cell in row)
            next_covered = sum(cell == 'covered' for row in next_grid for cell in row)
            cells_uncovered = prev_covered - next_covered
            reward = cells_uncovered * (10 / (self.n * self.n))

        return (reward, next_state)

    def reset(self):
        """
          Resets the current state to the start state
        """
        self.board = Board(self.n, self.num_mines, verbose = False)

    def isTerminal(self):
        """
          Has the enviornment entered a terminal
          state? This means there are no successors
        """
        state = self.getCurrentState()
        actions = self.getPossibleActions(state)
        return len(actions) == 0

