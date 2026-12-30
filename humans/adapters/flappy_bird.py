"""Flappy Bird adapter -- ``flappy-bird-go-gym``, the game of a MEG experiment program.

One button keeps a bird in the air and steers it through the gaps between pipes. The rules are
those of flappy-bird-go (https://github.com/chrplr/flappy-bird-go), a Go program for the MEG;
``flappy_bird_go_gym`` is the same game in Python, checked against games the program played.

The env, ``FlappyBirdGo-v0``, is ``Discrete(2)``: the state of the button, 0 up and 1 down. The
bird flaps when the button goes down, so one held for several steps is one flap. An episode is
one game: the bird hovers until the first flap, and the episode ends after the crash. The reward
is 1 for each pipe passed, so the cumulative reward is the score the game draws. The observation
is ten numbers (``flappy_bird_go_gym.OBS_FIELDS``), logged on every frame with the env's ``info``.

``env_kwargs`` takes the env's ``gap``, ``speed``, ``easy_start`` and ``seconds_after_crash``. Its
``fps`` is the phase's, so the game is at its real speed at any ``fps`` the screen can show.

Not supported: a savestate on every frame. The game is a pure function of its seed and actions, so
the state a block ends in is theirs, as in the default adapter.
"""

from __future__ import annotations

import gymnasium as gym

from ..outputs.sound import Sound
from .default import DefaultAdapter


class FlappyBirdAdapter(DefaultAdapter):
    name: str = "flappy_bird"

    def _make(self, spec: dict) -> gym.Env:
        import flappy_bird_go_gym  # noqa: F401  (registers FlappyBirdGo-v0)
        from replay_state_gym import ReplayState

        env_kwargs = spec.get("env_kwargs", {})
        if "fps" in env_kwargs:
            raise ValueError('flappy_bird takes its frame rate from the game phase\'s "fps": '
                             'remove "fps" from its "env_kwargs"')
        return ReplayState(gym.make(spec["game"], render_mode="rgb_array", fps=spec["fps"],
                                    **env_kwargs))

    def native_fps(self) -> float:
        return self.env.unwrapped.metadata["render_fps"]

    def sound(self) -> Sound | None:
        env = self.env.unwrapped
        pcm = env.sound()
        return None if pcm is None else Sound(pcm, env.sample_rate)

    def outcome(self, terminated: bool, truncated: bool) -> tuple[str, str]:
        # A game has no other end than the crash.
        if terminated:
            return "lost", "Game over"
        return super().outcome(terminated, truncated)
