"""Zork as a Gymnasium environment.

gym.make("Zork-v0", game="external/zork1/COMPILED/zork1.z3")
or instantiate ZorkEnv directly.
"""

from __future__ import annotations

import gymnasium as gym

from .env import ZorkEnv

__all__ = ["ZorkEnv"]

gym.register(
    id="Zork-v0",
    entry_point="zork_gym.env:ZorkEnv",
)