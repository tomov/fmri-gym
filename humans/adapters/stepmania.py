"""StepMania adapter (``stepmania``) -- ITGmania, the real game, in lock step.

The backend is ``stepmania``; the env is ``itgmania_gym.ItgEnv``, from the
``itgmania-gym`` package that ships with a fork of ITGmania (StepMania 5's
maintained descendant) with a gym mode built in. The game itself judges every
step, scores, fails and draws the screen with its Simply Love theme; the env
only drives it. It was chosen over a Python rhythm game so that the
participant and a model play the game people know, not a lookalike.

Why this shape: every ``step`` advances the game by exactly ``1/fps`` seconds
of the song, whatever ``fps`` is, so the phase's ``fps`` is how often the rig
redraws and the song always plays at its own speed. The action is the four
dance buttons held, ``MultiBinary(4)`` in dance-single's column order -- 0
left, 1 down, 2 up, 3 right -- the indices a phase's ``controls`` name; a change
reaches the game in the middle of the step, so a press is judged to within
half a frame. ``sound()`` is the step's audio, exactly what sounds while its
frame is on screen.

Sync: the game judges a press against its music, so what the participant sees
and hears has to reach them together, and on time. The run tells the block
when this rig shows and sounds a frame (``self.latency``: the flip-to-light and
sound-card-to-ear delays its last rig measurement filed, and the flip-to-sound-card
delay the run's audio output chose); with A the flip-to-ear delay of the sound and V
the flip-to-light delay of the screen, the game reads beats at music time plus
``GlobalOffsetSeconds`` and draws arrows at music time minus
``VisualDelaySeconds``, so ``GlobalOffsetSeconds = -A`` and
``VisualDelaySeconds = -V`` make the beat heard, the arrow seen and a press
judged on time fall together. What the rig measurement did not measure counts as
0, said on the console; the button's own delay is taken as 0, since nothing
measures it. An agent's block (no rig) is not corrected.

Replay: every ``reset`` launches a fresh game process (about half a second),
so an episode is exact from its seed and its actions, and the savestate is
``replay_state_gym.ReplayState``'s. The block's log keeps the latency, so a
replay corrects the same way; a block resumed on a rig measured anew since
replays its episode under the new measurements.

Not supported: charts other than dance-single, two players, courses. Setup and
songs are in ``configs/curricula/stepmania/common/README.md``.
"""

from __future__ import annotations

import sys
from typing import Any

import gymnasium as gym

from ..outputs.sound import Sound
from .base import EnvAdapter, FrameState, Latency

#: The game's preferences the rig's latencies set (see the module docstring).
SYNC_PREFS = ("GlobalOffsetSeconds", "VisualDelaySeconds")


def sync_prefs(latency: Latency | None) -> tuple[dict[str, float], list[str]]:
    """The game's offsets for a rig's latencies, and what of them was not measured.

    :param latency: the block's, or ``None`` for a block no rig plays (no offsets).
    :return: ``(prefs, unmeasured)``: :data:`SYNC_PREFS` with their values, and the
        latencies counted as 0 because the rig measurement did not measure them.
    """
    if latency is None:
        return {}, []
    unmeasured = [] if latency.photon is not None else ["flip to light (photodiode)"]
    sound = 0.0
    if latency.dac is not None:      # a block that plays sound
        sound = latency.dac + (latency.acoustic or 0.0)
        if latency.acoustic is None:
            unmeasured.append("sound card to ear (microphone)")
    photon = latency.photon or 0.0
    return {"GlobalOffsetSeconds": -sound if sound else 0.0,
            "VisualDelaySeconds": -photon if photon else 0.0}, unmeasured


class StepManiaAdapter(EnvAdapter):
    name: str = "stepmania"

    def _make(self, spec: dict) -> gym.Env:
        import itgmania_gym
        from replay_state_gym import ReplayState

        kwargs = dict(spec["env_kwargs"])
        prefs = dict(kwargs.pop("prefs", {}))
        if set(prefs) & set(SYNC_PREFS):
            raise ValueError(f"stepmania: env_kwargs.prefs sets {sorted(set(prefs) & set(SYNC_PREFS))}"
                             ", which the rig's measured latencies set; leave it out")
        self._sync, unmeasured = sync_prefs(self.latency)
        if unmeasured:
            print(f"stepmania: not measured on this rig, so not corrected for: "
                  f"{', '.join(unmeasured)}. A rig measurement (neuroimagym rig --measure) "
                  "with a photodiode on the screen and a microphone at the ear measures them.",
                  file=sys.stderr)
        return ReplayState(itgmania_gym.ItgEnv(fps=spec["fps"], prefs={**prefs, **self._sync},
                                               **kwargs))

    def native_fps(self) -> float:
        # Each step is 1/fps of the song, so the game always plays at its speed.
        return self.env.unwrapped.metadata["render_fps"]

    def hud(self, score: float, time_remaining: float) -> list[str] | None:
        # The theme draws the score, the life bar and the song's time itself.
        return None

    def sound(self) -> Sound | None:
        env = self.env.unwrapped
        return Sound(env.audio(), env.audio_rate)

    def outcome(self, terminated: bool, truncated: bool) -> tuple[str, str]:
        # The game ends the episode when the stage ends: cleared, or failed.
        if terminated and self.last_info.get("failed"):
            return "lost", "Failed"
        if terminated:
            return "won", "Cleared"
        return super().outcome(terminated, truncated)

    def capture(self, obs: Any, info: dict, want_blob: bool = True) -> FrameState:
        # The game's state after the step: this step's judgments and presses,
        # scores, combo, life and the song position. The audio is not logged
        # per frame: audio.h5 keeps what was played, and a replay regenerates it.
        return FrameState(variables=self.env.unwrapped.sample())

    def restore(self, blob: bytes) -> None:
        self.env.set_state(blob)

    def block_extra(self) -> dict:
        # With the offsets the game was given, so the log says what was corrected.
        return {"state": self.env.get_state(), **self._sync}
