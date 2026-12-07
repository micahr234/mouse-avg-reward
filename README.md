# Mouse Avg Reward

Gymnasium wrapper that injects an episodic average-reward signal into `info` on every step.

## Install

**Requirements:** Python 3.13+, Gymnasium ≥ 1.3.

```bash
pip install "mouse-avg-reward @ git+https://github.com/micahr234/mouse-avg-reward.git@v0.1.0"
```

For development:

```bash
git clone https://github.com/micahr234/mouse-avg-reward.git
cd mouse-avg-reward
source install.sh
```

## Usage

Wrap any Gymnasium environment. The wrapper adds `info["avg_reward"]` without changing the step `reward`.

```python
import gymnasium as gym
from mouse_avg_reward import AvgRewardWrapper

# CartPole-v1 has spec.max_episode_steps=500 → divides by 500 automatically
env = AvgRewardWrapper(gym.make("CartPole-v1"))

# Custom env with no spec → no division
env = AvgRewardWrapper(my_env)

# Explicit max-steps override
env = AvgRewardWrapper(gym.make("CartPole-v1"), max_steps=100)

obs, info = env.reset()
assert info["avg_reward"] == 0.0

obs, reward, terminated, truncated, info = env.step(env.action_space.sample())
print(info["avg_reward"])
```

## Formula

On each step within an episode, the wrapper computes:

```
numerator = episode_cum_reward + (episode_time - 1) * r
```

where `episode_cum_reward` is the running sum of raw rewards and `episode_time` is the 1-indexed step count.

- If a max episode length is available (explicit `max_steps` kwarg, else `env.spec.max_episode_steps`): `avg_reward = numerator / max_steps`
- Otherwise: `avg_reward = numerator`

On `reset()`, `info["avg_reward"]` is `0.0`.

## License

GNU General Public License v3.0 — see [LICENSE](LICENSE).
