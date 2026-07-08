"""Gymnasium wrapper that injects episodic average reward into ``info``."""

from __future__ import annotations

from typing import Any

import gymnasium as gym


def _resolve_max_steps(env: gym.Env, max_steps: int | None) -> int | None:
    if max_steps is not None:
        return max_steps
    spec = getattr(env, "spec", None)
    if spec is None:
        return None
    return spec.max_episode_steps


class AvgRewardWrapper(gym.Wrapper):
    """Inject ``info["avg_reward"]`` using the episodic-to-continuing transform.

    On each step, compute::

        numerator = episode_cum_reward + (episode_time - 1) * r

    where ``episode_cum_reward`` is the running sum of raw rewards in the
    current episode and ``episode_time`` is the 1-indexed step count.

    If a max episode length is available (explicit ``max_steps`` kwarg, else
    ``env.spec.max_episode_steps``), divide by that value. Otherwise return the
    numerator unchanged.
    """

    def __init__(self, env: gym.Env, *, max_steps: int | None = None):
        super().__init__(env)
        resolved = _resolve_max_steps(env, max_steps)
        if resolved is not None and resolved <= 0:
            raise ValueError(f"max_steps must be positive, got {resolved}")
        self._max_steps: int | None = resolved
        self._episode_cum_reward = 0.0
        self._episode_time = 0

    def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None):
        self._episode_cum_reward = 0.0
        self._episode_time = 0
        obs, info = self.env.reset(seed=seed, options=options)
        info = dict(info)
        info["avg_reward"] = 0.0
        return obs, info

    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        r = float(reward)
        self._episode_time += 1
        self._episode_cum_reward += r
        numerator = self._episode_cum_reward + (self._episode_time - 1) * r
        if self._max_steps is not None:
            avg_reward = numerator / self._max_steps
        else:
            avg_reward = numerator
        info = dict(info)
        info["avg_reward"] = avg_reward
        return obs, reward, terminated, truncated, info
