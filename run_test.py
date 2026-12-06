from mineEnvironment import mineEnvironment
from qlearningAgents import QLearningAgent

def run_episode_qTab(env: mineEnvironment, agent: QLearningAgent):
    env.reset()
    agent.startEpisode()
    while not env.isTerminal():
        state = env.getCurrentState()
        action = agent.getAction(state)
        if action is None:
            break
        reward, next_state = env.doAction(action)
        agent.observeTransition(state, action, next_state, reward)

    agent.stopEpisode()
    return env.board.won, agent.episodeRewards

def run_test_qTab():
    env = mineEnvironment()
    agent = QLearningAgent(
        actionFn=env.getPossibleActions,
        numTraining=10000
    )

    # Run the training episodes first
    for _ in range(agent.numTraining):
        run_episode_qTab(env, agent)

    # Run a test episode (epsilon is now 0 after numTraining)
    won, reward = run_episode_qTab(env, agent)
    print(f"Test reward: {reward}")
    if won:
        print("AGENT WONNNN")
    else:
        print("poop. didn't win")

def main():
    run_test_qTab()

if __name__ == "__main__":
    main()
    