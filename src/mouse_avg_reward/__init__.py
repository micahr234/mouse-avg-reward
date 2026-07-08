"""Mouse Avg Reward — Gymnasium wrapper for episodic average reward in ``info``."""

from importlib.metadata import version

from mouse_avg_reward.wrapper import AvgRewardWrapper

__version__ = version("mouse-avg-reward")

__all__ = [
    "__version__",
    "AvgRewardWrapper",
]
