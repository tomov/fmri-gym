"""Board games adapter (``boardgames``) -- chess, against bots or as problems.

The games are ``boardgames_gym`` (github.com/hyruuk/boardgames-gym, pinned in pyproject.toml):
a whole game against a bot, game after game against a bot that adapts, or attempts at the
problems of a pack, one an episode. The rules, the cursor, the pictures, the bots and an
attempt's course (fixation, time limit, feedback) all live in the package; this adapter is
the fields to log.

``game`` is one of the package's env ids (``Chess-v0``). The action is
``MultiBinary(12)``, and a phase's ``controls`` index its buttons: 0 up, 1 down, 2 left,
3 right (the cursor), 4 select, 5 back, 6 previous, 7 next (through what can be picked now),
8..11 options 1 to 4 (a candidate move, yes or no, the piece a pawn becomes).

The env counts its fixation, its time limit and its replies in ticks, so it ticks at the
phase's ``fps``, which this adapter hands it: ``fps`` is not a key of ``env_kwargs``, and the
phase is a real-time one. Every key of ``env_kwargs`` goes to the env: ``opponent`` and
``side`` for a game; ``games`` for an episode of several; ``problems`` (a pack of the
game's by name, a pack file, or the problems themselves), ``order``, ``fixation_seconds``, ``preview_seconds``, ``response_seconds``,
``feedback_seconds``, ``attempt_seconds``, ``feedback``, ``on_wrong``, ``yes_option`` for
attempts; ``reply_seconds``, ``option_labels``, ``show_targets``, ``show_last_move``; and the
game's own rules.

The savestate is the env's own, and the block's ``extra`` holds its provenance (the game and
its rules, every length in ticks, the pack and its hash, the bot) and the games that are
over of an episode of several.
"""

from __future__ import annotations

from typing import Any

import gymnasium as gym

from .base import EnvAdapter, FrameState

#: The env's word for how an episode ended, as the outcome logged for it.
_OUTCOMES = {"won": "won", "passed": "won", "lost": "lost", "failed": "lost",
             "draw": "terminated"}


class BoardGamesAdapter(EnvAdapter):
    name: str = "boardgames"

    def _make(self, spec: dict) -> gym.Env:
        """:raises ValueError: ``env_kwargs`` gives the env a tick rate of its own."""
        import boardgames_gym  # noqa: F401  (registers the env ids)
        env_kwargs = spec.get("env_kwargs", {})
        if "fps" in env_kwargs:
            raise ValueError("boardgames: env_kwargs has fps; the env ticks at the phase's fps")
        return gym.make(spec["game"], render_mode="rgb_array", fps=spec["fps"], **env_kwargs)

    def native_fps(self) -> float:
        return self.env.unwrapped.metadata["render_fps"]

    def outcome(self, terminated: bool, truncated: bool) -> tuple[str, str]:
        if not terminated:
            return super().outcome(terminated, truncated)
        ended_as, reason = self.last_info["outcome"], self.last_info["reason"]
        return _OUTCOMES[ended_as], f"{ended_as}: {reason}"

    def capture(self, observation: Any, info: dict, want_blob: bool = True) -> FrameState:
        blob = self.env.unwrapped.get_state() if want_blob else None
        return FrameState(blob=blob, variables=self.env.unwrapped.sample())

    def restore(self, blob: bytes) -> None:
        self.env.unwrapped.set_state(blob)

    def block_extra(self) -> dict:
        env = self.env.unwrapped
        return {"state": env.get_state(), "provenance": env.provenance(),
                "games": env.results()}
