"""Zork via zork-gym and dfrotz; use the registered game id ``Zork-v0``.

Constructor settings (story path ``game``, executable, font and dimensions) go
in ``env_kwargs``. Actions: 0=no-op, 1=submit, 2=backspace, 3=clear, then
``4 + CHARACTERS.index(character)`` from zork_gym.env inserts that character.
Use turn-based play so a key press edits once instead of once per frame.
Commands, responses, transcript, input buffer, score and moves come from info.
Savestates are ZorkEnv's checked seed-and-command replay, including the buffer;
restoring takes time proportional to the submitted command history.
"""

from __future__ import annotations

from typing import Any

import gymnasium as gym

from .base import EnvAdapter, FrameState


class ZorkAdapter(EnvAdapter):
    name: str = "zork"

    def _make(self, spec: dict) -> gym.Env:
        import zork_gym  # noqa: F401 (registers Zork-v0)

        return gym.make(spec["game"], render_mode="rgb_array", **spec.get("env_kwargs", {}))

    def capture(self, obs: Any, info: dict, want_blob: bool = True) -> FrameState:
        # The pixel observation is displayed/recorded by the core, not duplicated here.
        blob = self.env.unwrapped.get_state() if want_blob else None
        return FrameState(blob=blob, variables=dict(info))

    def restore(self, blob: bytes) -> None:
        _, self.last_info = self.env.unwrapped.set_state(blob)
        self.last_reward = 0.0

    def block_extra(self) -> dict:
        return {"state": self.env.unwrapped.get_state()}

    def hud(self, score: float, time_remaining: float) -> list[str] | None:
        # Rewards are zero; show the game's parsed score instead of cumulative reward.
        game_score = self.last_info.get("score")
        lines = super().hud(game_score if game_score is not None else 0.0, time_remaining)
        if lines is not None and game_score is None:
            lines[1] = ""
        return lines if lines is not None and any(lines) else None
