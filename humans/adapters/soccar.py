"""Soccar adapter (``soccar``) -- Rocket League's game mode, 1v1, 2v2 or 3v3 against bots.

The game is ``soccar_gym`` (github.com/hyruuk/soccar-gym, pinned in pyproject.toml):
RocketSim's physics of Rocket League, a match's rules (kickoff countdown, clock, goals,
overtime, demolitions), bots, and frames drawn offscreen with OpenGL from Rocket League's car
cam and ball cam, its scoreboard, clock and boost meter included. The subject drives blue's
first car, ``blue1``; bots drive the others. With ``env_kwargs.scenario`` an episode is one
attempt at a scenario of a pack, a lesson or a drill, in place of a match.

Actions: the env's digital input (its default ``input_mode``) is a MultiBinary(12) of a
controller's buttons, so a phase's ``controls`` are button indices and held controls combine:
0 throttle, 1 reverse, 2 stick left, 3 stick right (steer on the ground, yaw in the air),
4 stick up (nose down), 5 stick down (nose up), 6 jump, 7 boost, 8 powerslide (in the air,
the stick left / right rolls), 9 ball cam (a press switches the camera), 10 air roll left,
11 air roll right.

``env_kwargs`` go to the env: ``match_seconds``, ``team_size`` (cars a team: 1, 2 or 3),
``ticks_per_step``, ``render_width``, ``render_height``, ``camera`` (Rocket League's camera
settings by name), ``controller`` (dead zone and sensitivities), ``bots`` (each car's bot),
``car_bodies`` (each car's body), ``show_outcome``, ``staircase`` (the bots' skill follows the
score), and for scenarios ``scenario``, ``scenario_order``, ``attempt_start``,
``attempt_countdown`` and ``examples``. The phase's own ``input_names`` (what holds each input,
for the env's text) goes to the env with them: it differs with the device, the game does not.

Savestate: RocketSim's own state set drops Bullet's contact caches, so a restored arena drifts
at its next contact. The env is deterministic from ``reset(seed=)`` and the actions, so the
savestate is ``replay_state_gym.ReplayState``'s: the seed and the actions since. A staircase's
level is the env's own from one match to the next, so the savestate holds the level its match
began at. The console is told the level at a match's start and at each change.
"""

from __future__ import annotations

import pickle
import sys
from typing import Any

import gymnasium as gym

from .base import EnvAdapter, FrameState


class SoccarAdapter(EnvAdapter):
    name: str = "soccar"
    #: the staircase's level the console was last told
    _staircase_level_on_console: int | None = None

    def _make(self, spec: dict) -> gym.Env:
        """A soccar match whose frames are drawn, behind a savestate by replay.

        :raises RuntimeError: no OpenGL 3.3 context opens to draw the frames.
        """
        import soccar_gym  # noqa: F401  (registers Soccar-v0)
        from replay_state_gym import ReplayState
        env_kwargs = dict(spec.get("env_kwargs", {}))
        if "input_names" in spec:
            env_kwargs["input_names"] = spec["input_names"]
        return ReplayState(gym.make(spec["game"], render_mode="rgb_array", **env_kwargs))

    def native_fps(self) -> float:
        """Physics ticks per second over the ticks a step advances."""
        return self.env.unwrapped.metadata["render_fps"]

    def outcome(self, terminated: bool, truncated: bool) -> tuple[str, str]:
        if not terminated:
            return super().outcome(terminated, truncated)
        if "scenario_outcome" in self.last_info:
            return self._attempt_outcome()
        # A match ends only with a winner: a tie at 0:00 goes to overtime.
        blue, orange = self.last_info["blue_score"], self.last_info["orange_score"]
        result = "won" if blue > orange else "lost"
        return result, f"You {result} {blue} - {orange}"

    def _attempt_outcome(self) -> tuple[str, str]:
        """An attempt at a scenario: passed is won, failed is lost. An example is neither."""
        if self.last_info["scenario_example"]:
            return "terminated", ""
        passed = self.last_info["scenario_outcome"] == "passed"
        return ("won", "Passed") if passed else ("lost", "Failed")

    def capture(self, obs: Any, info: dict, want_blob: bool = True) -> FrameState:
        # Every SAMPLE_FIELDS column every frame: the match, the ball, both cars, what happened
        # during the step and the controls each car obeyed.
        variables = self.env.unwrapped.sample()
        level = variables.get("staircase_level")
        if level != self._staircase_level_on_console:
            # Once a match and at each change, not every frame: the experimenter reads it.
            print(f">>> soccar staircase: Kilobyte at skill {level} "
                  f"({variables['blue_score']} - {variables['orange_score']})", file=sys.stderr)
            self._staircase_level_on_console = level
        return FrameState(variables=variables)

    def restore(self, blob: bytes) -> None:
        staircase_level, episode = pickle.loads(blob)
        if staircase_level is not None:
            self.env.unwrapped.staircase_level = staircase_level
        # A state for the next episode holds no episode: the match the reset started is
        # started again, now at the staircase's level.
        self.env.set_state(self.env.get_state() if episode is None else episode)

    def state_for_next_episode(self) -> bytes | None:
        """A staircase's level, which the env keeps from one match to the next."""
        level = self.env.unwrapped.staircase_level
        return None if level is None else pickle.dumps((level, None))

    def block_extra(self) -> dict:
        """The block's end state, and what its frames depend on besides seeds and actions.

        :return: ``{"state": ..., "provenance": ...}``: the versions, the collision meshes'
            SHA-256s, the tick rates, the OpenGL renderer and the camera and controller
            settings; a block replays bit for bit only where they are the same. A staircase
            adds ``"state_for_next_episode"``.
        """
        env = self.env.unwrapped
        extra = {"state": pickle.dumps((env.staircase_start_level, self.env.get_state())),
                 "provenance": env.provenance()}
        if env.staircase_level is not None:
            extra["state_for_next_episode"] = self.state_for_next_episode()
        return extra
