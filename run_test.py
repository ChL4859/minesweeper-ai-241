from mineEnvironment import mineEnvironment
from qlearningAgents import QLearningAgent

def run_episode_qTab(env: mineEnvironment, agent: QLearningAgent):
    env.reset()
    agent.startEpisode()
    while not env.isTerminal():
        state = env.getCurrentState()
        action = agent.getAction()
        if action is None:
            break
        reward, next_state = agent.doAction(action)
        agent.observeTransition(state, action, next_state, reward)

    agent.stopEpisode()
    return env.board.won, agent.episodeRewards

def run_test_qTab():
    env = mineEnvironment()
    agent = QLearningAgent(
        actionFn=env.getPossibleActions,
        numTraining = 100
    )

    if run_episode_qTab(env, agent):
        print("AGENT WONNNN")
    else: 
        print("poop. didn't win")

