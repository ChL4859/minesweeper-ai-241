# learningAgents.py
# -----------------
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

import random,util,time

class ReinforcementAgent():
    """
      Abstract Reinforcemnt Agent: A ValueEstimationAgent
            which estimates Q-Values (as well as policies) from experience
            rather than a model

        What you need to know:
                    - The environment will call
                      observeTransition(state,action,nextState,deltaReward),
                      which will call update(state, action, nextState, deltaReward)
                      which you should override.
        - Use self.getLegalActions(state) to know which actions
                      are available in a state
    """

    def __init__(self, actionFn = None, numTraining=100, epsilon=0.5, alpha=0.5, gamma=1):
            """
            actionFn: Function which takes a state and returns the list of legal actions
    
            alpha    - learning rate
            epsilon  - exploration rate
            gamma    - discount factor
            numTraining - number of training episodes, i.e. no learning after these many episodes
            """
            if actionFn == None:
                actionFn = lambda state: state.getLegalActions()

            #Action Function: Returns Legal Actions of a State
            self.actionFn = actionFn

            #Training Episode Counter
            self.episodesSoFar = 0

            #Total Rewards Tracker for Training
            self.accumTrainRewards = 0.0

            #Total Rewards Tracker for Testing
            self.accumTestRewards = 0.0

            #Number of Training Episodes before Agent switch from Train to Eval
            self.numTraining = int(numTraining)

            #Standard Q-Learn Parameters
            #Epsilon = Explore Rate
            #Alpha = Learning Rate
            #Gamma = Discount Factor
            self.epsilon = float(epsilon)
            self.alpha = float(alpha)
            self.discount = float(gamma)

    #Overriden by SubClasses Q-Value / Policy Update / Bellman Update / Etc.
    def update(self, state, action, nextState, reward):
        """
                This class will call this function, which you write, after
                observing a transition and reward
        """
        util.raiseNotDefined()

    #Calls Action Function Passed in Initialization Parameters
    def getLegalActions(self,state):
        """
          Get the actions available for a given
          state. This is what you should use to
          obtain legal actions for a state
        """
        return self.actionFn(state)

    #Called By Environment... 

    #NEED TO LOOK AT THIS LATER
    #NEED TO LOOK AT THIS LATER
    #NEED TO LOOK AT THIS LATER
    #NEED TO LOOK AT THIS LATER
    def observeTransition(self, state,action,nextState,deltaReward):
        """
            Called by environment to inform agent that a transition has
            been observed. This will result in a call to self.update
            on the same arguments

            NOTE: Do *not* override or call this function
        """
        self.episodeRewards += deltaReward
        self.update(state,action,nextState,deltaReward)
    #NEED TO LOOK AT THIS LATER
    #NEED TO LOOK AT THIS LATER
    #NEED TO LOOK AT THIS LATER
    #NEED TO LOOK AT THIS LATER

    #Start a training cycle for the Agent
    def startEpisode(self):
        """
          Called by environment when new episode is starting
        """
        '''
        NEED TO WRITE THIS FUNCTION
        '''
        self.episodeRewards = 0.0

    #Ends Training Cycle for the Agent
    #Transitions Agent into Testing Mode Once Sufficient Training Cycles Have Occurred
    def stopEpisode(self):
        """
          Called by environment when episode is done
        """
        if self.episodesSoFar < self.numTraining:
            self.accumTrainRewards += self.episodeRewards
        else:
            self.accumTestRewards += self.episodeRewards
        self.episodesSoFar += 1
        if self.episodesSoFar >= self.numTraining:
            # Take off the training wheels
            self.epsilon = 0.0    # no exploration
            self.alpha = 0.0      # no learning

    def isInTraining(self):
        return self.episodesSoFar < self.numTraining

    def isInTesting(self):
        return not self.isInTraining()


    ################################
    # Controls needed for Crawler  #
    ################################
    def setEpsilon(self, epsilon):
        self.epsilon = epsilon

    def setLearningRate(self, alpha):
        self.alpha = alpha

    def setDiscount(self, discount):
        self.discount = discount