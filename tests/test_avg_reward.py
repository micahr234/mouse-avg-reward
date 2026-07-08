"""Tests for AvgRewardWrapper."""

from __future__ import annotations

from typing import Any

import gymnasium as gym
import pytest
from gymnasium.envs.registration import EnvSpec

from mouse_avg_reward import AvgRewardWrapper


class _FixedRewardEnv(gym.Env):
    """Deterministic env emitting a fixed reward sequence then terminating."""

    metadata = {"render_modes": []}

    def __init__(
        self,
        rewards: list[float],
        *,
        max_episode_steps: int | None = None,
    ):
        super().__init__()
        self.rewards = list(rewards)
        self._step = 0
        self.observation_space = gym.spaces.Discrete(1)
        self.action_space = gym.spaces.Discrete(1)
        if max_episode_steps is not None:
            self.spec = EnvSpec(
                id="FixedRewardEnv-v0",
                entry_point="tests.test_avg_reward:_FixedRewardEnv",
                max_episode_steps=max_episode_steps,
            )

    def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None):
        super().reset(seed=seed)
        self._step = 0
        return 0, {}

    def step(self, action):
        reward = float(self.rewards[self._step])
        self._step += 1
        terminated = self._step >= len(self.rewards)
        return 0, reward, terminated, False, {}


def _expected_avg(rewards: list[float], step_index: int, max_steps: int | None) -> float:
    """1-indexed step_index; rewards[0] is step 1."""
    cumsum = sum(rewards[:step_index])
    r = rewards[step_index - 1]
    numerator = cumsum + (step_index - 1) * r
    if max_steps is None:
        return numerator
    return numerator / max_steps


def test_reset_emits_zero() -> None:
    env = AvgRewardWrapper(_FixedRewardEnv([1.0, 2.0, 3.0]))
    try:
        _, info = env.reset()
        assert info["avg_reward"] == 0.0
    finally:
        env.close()


def test_formula_no_division() -> None:
    rewards = [1.0, 2.0, 3.0]
    env = AvgRewardWrapper(_FixedRewardEnv(rewards))
    try:
        env.reset()
        for i, expected_r in enumerate(rewards, start=1):
            _, reward, terminated, truncated, info = env.step(0)
            assert reward == expected_r
            assert info["avg_reward"] == pytest.approx(_expected_avg(rewards, i, None))
            if i < len(rewards):
                assert not terminated
            else:
                assert terminated
    finally:
        env.close()


def test_formula_with_division() -> None:
    rewards = [1.0, 2.0, 3.0]
    max_steps = 10
    env = AvgRewardWrapper(_FixedRewardEnv(rewards), max_steps=max_steps)
    try:
        env.reset()
        for i, expected_r in enumerate(rewards, start=1):
            _, reward, _, _, info = env.step(0)
            assert reward == expected_r
            assert info["avg_reward"] == pytest.approx(
                _expected_avg(rewards, i, max_steps)
            )
    finally:
        env.close()


def test_auto_spec_max_steps() -> None:
    rewards = [1.0, 2.0, 3.0]
    spec_max = 20
    env = AvgRewardWrapper(
        _FixedRewardEnv(rewards, max_episode_steps=spec_max),
    )
    try:
        env.reset()
        _, _, _, _, info = env.step(0)
        assert info["avg_reward"] == pytest.approx(_expected_avg(rewards, 1, spec_max))
    finally:
        env.close()


def test_kwarg_overrides_spec() -> None:
    rewards = [1.0, 2.0, 3.0]
    env = AvgRewardWrapper(
        _FixedRewardEnv(rewards, max_episode_steps=20),
        max_steps=10,
    )
    try:
        env.reset()
        _, _, _, _, info = env.step(0)
        assert info["avg_reward"] == pytest.approx(_expected_avg(rewards, 1, 10))
    finally:
        env.close()


def test_episode_boundary() -> None:
    rewards = [1.0, 2.0]
    env = AvgRewardWrapper(_FixedRewardEnv(rewards))
    try:
        env.reset()
        env.step(0)
        _, _, terminated, _, info = env.step(0)
        assert terminated
        assert info["avg_reward"] == pytest.approx(_expected_avg(rewards, 2, None))

        _, info = env.reset()
        assert info["avg_reward"] == 0.0
        _, _, _, _, info = env.step(0)
        assert info["avg_reward"] == pytest.approx(_expected_avg(rewards, 1, None))
    finally:
        env.close()


def test_max_steps_validation() -> None:
    with pytest.raises(ValueError, match="max_steps must be positive"):
        AvgRewardWrapper(_FixedRewardEnv([1.0]), max_steps=0)


def test_raw_reward_unchanged() -> None:
    rewards = [1.0, 2.0, 3.0]
    env = AvgRewardWrapper(_FixedRewardEnv(rewards))
    try:
        env.reset()
        for expected_r in rewards:
            _, reward, _, _, _ = env.step(0)
            assert reward == expected_r
    finally:
        env.close()


def test_cartpole_auto_max_steps() -> None:
    env = AvgRewardWrapper(gym.make("CartPole-v1"))
    try:
        assert env._max_steps == 500
        _, info = env.reset()
        assert info["avg_reward"] == 0.0
        _, _, _, _, info = env.step(env.action_space.sample())
        assert "avg_reward" in info
    finally:
        env.close()
