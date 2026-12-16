"""Zork through dfrotz, with numeric editing actions and RGB observations.

Requires gymnasium, numpy, pygame and a dfrotz executable (Linux/macOS).
Install as gym/zork/zork_gym/env.py. No scanner or logging imports belong here:
info exposes submitted commands, responses and parsed status for the adapter.

Actions: 0=no-op, 1=submit, 2=backspace, 3=clear; 4 onward insert CHARACTERS.
HISTORY_PREVIOUS and HISTORY_NEXT follow the character actions (Up/Down).
The game advances only on submit. command(text) also submits a complete line.
Reward is always zero: score is reported separately, not inferred as RL reward.
Termination means interpreter EOF, not a guessed win/loss from English prose.

get_state/set_state store seed + commands and replay in a fresh process, checking
response hashes. These are replay saves, not native VM snapshots; restoration
cost grows with play history. No files, interpreter paths or code are unpickled.
Only standard English Zork line prompts and yes/no questions are supported.
File commands are refused; use get_state/set_state for persistence. Games with
other prompt conventions, timed input, graphics or sound need another wrapper.
"""

from __future__ import annotations

import codecs
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import select
import shutil
import subprocess
import tempfile
import textwrap
import time
from typing import Any, ClassVar

import gymnasium as gym
from gymnasium import spaces
import numpy as np

CHARACTERS = "abcdefghijklmnopqrstuvwxyz0123456789 .,!?'-\"():;/"
HISTORY_PREVIOUS = 4 + len(CHARACTERS)
HISTORY_NEXT = HISTORY_PREVIOUS + 1
_PROMPT = re.compile(r"(?:^|\n)>[ \t]*\Z|(?:\(y/n\)|\(yes/no\)|\[y/n\])[?: \t]*\Z", re.I)
_STATUS = re.compile(r"Score:\s*(-?\d+)\s+Moves:\s*(\d+)", re.I)
_FILE_COMMAND = re.compile(r"\b(?:save|restore|script|unscript|record|recording|replay)\b", re.I)


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class ZorkEnv(gym.Env):
    """A text-only Zork story played in an offscreen terminal.

    game is a compiled story path; defaults to external/zork1/COMPILED/zork1.z3
    relative to the fmri-gym checkout. executable may be a full dfrotz path.
    font_path can pin a font across machines for reproducible RGB replay.
    reset(seed=...) fixes dfrotz's RNG; restore raises if responses diverge.
    """

    metadata: ClassVar[dict[str, Any]] = {"render_modes": ["rgb_array"], "render_fps": 20}

    def __init__(self, game: str | None = None, *, executable: str = "dfrotz",
                 render_mode: str = "rgb_array", width: int = 1024, height: int = 768,
                 font_size: int = 24, font_path: str | None = None,
                 timeout: float = 10.0, max_command_length: int = 120) -> None:
        if os.name != "posix":
            raise RuntimeError("ZorkEnv requires POSIX pseudo-terminals; use Linux or macOS")
        if render_mode != "rgb_array":
            raise ValueError("render_mode must be 'rgb_array'")
        if width < 320 or height < 200 or font_size < 8 or timeout <= 0:
            raise ValueError("use width>=320, height>=200, font_size>=8 and timeout>0")
        if not 1 <= max_command_length <= 240:
            raise ValueError("max_command_length must be between 1 and 240")
        default = Path(__file__).resolve().parents[3] / "external/zork1/COMPILED/zork1.z3"
        self.game_path = Path(game).expanduser().resolve() if game else default
        if not self.game_path.is_file():
            raise FileNotFoundError(f"No story at {self.game_path}; pass game=compiled_story_path")
        self.executable = shutil.which(executable)
        if self.executable is None:
            raise FileNotFoundError("dfrotz was not found; install Frotz or pass executable=full_path")
        import pygame

        pygame.font.init()
        self._font = pygame.font.Font(font_path, font_size)
        self.width, self.height = width, height
        self._columns = max(1, (width - 32) // max(self._font.size(c)[0] for c in CHARACTERS))
        self._line_height = self._font.get_linesize()
        self.render_mode = render_mode
        self.timeout = timeout
        self.max_command_length = max_command_length
        self.action_space = spaces.Discrete(HISTORY_NEXT + 1)
        self.observation_space = spaces.Box(0, 255, (height, width, 3), np.uint8)
        self._story_hash = hashlib.sha256(self.game_path.read_bytes()).hexdigest()
        self._executable_hash = hashlib.sha256(Path(self.executable).read_bytes()).hexdigest()
        self._process: subprocess.Popen | None = None
        self._controller_fd: int | None = None
        self._directory: tempfile.TemporaryDirectory | None = None
        self._seed: int | None = None
        self._commands: list[dict[str, str]] = []
        self._transcript = ""
        self._buffer = ""
        self._history_index: int | None = None
        self._history_draft = ""
        self._response = ""
        self._terminated = False
        self._broken = False
        self._score: int | None = None
        self._moves: int | None = None

    def reset(self, *, seed: int | None = None,
              options: dict[str, Any] | None = None) -> tuple[np.ndarray, dict]:
        """Launch a fresh interpreter, recording the actual positive 31-bit seed."""
        if options:
            raise ValueError("ZorkEnv has no reset options")
        super().reset(seed=seed)
        self.close()
        self._seed = int(self.np_random.integers(1, 2**31))
        self._commands = []
        self._buffer = ""
        self._history_index = None
        self._history_draft = ""
        self._score = self._moves = None
        self._terminated = self._broken = False
        self._start()
        try:
            self._response, self._terminated = self._read_response()
            if self._terminated:
                raise RuntimeError(f"dfrotz exited at startup: {self._response}")
            self._transcript = self._response
            self._update_status()
            return self.render(), {**self._info(), "response_text": self._response}
        except Exception:
            self.close()
            raise

    def _start(self) -> None:
        import pty
        import termios

        self._directory = tempfile.TemporaryDirectory(prefix="zork-env-")
        controller_fd, terminal_fd = pty.openpty()
        attrs = termios.tcgetattr(terminal_fd)
        attrs[3] &= ~(termios.ECHO | termios.ECHONL)
        termios.tcsetattr(terminal_fd, termios.TCSANOW, attrs)
        self._controller_fd = controller_fd
        try:
            self._process = subprocess.Popen(
                [self.executable, "-m", "-p", "-q", "-w", str(self._columns),
                 "-s", str(self._seed), str(self.game_path)],
                stdin=terminal_fd, stdout=terminal_fd, stderr=terminal_fd, cwd=self._directory.name,
                env={**os.environ, "LC_ALL": "C", "TERM": "dumb"}, close_fds=True)
        except Exception:
            self.close()
            raise
        finally:
            os.close(terminal_fd)

    def _read_response(self) -> tuple[str, bool]:
        """Wait for a recognized input prompt; never treat silence as success."""
        decoder = codecs.getincrementaldecoder("utf-8")("replace")
        output = ""
        deadline = time.monotonic() + self.timeout
        while time.monotonic() < deadline:
            ready, _, _ = select.select([self._controller_fd], [], [], 0.05)
            if not ready:
                continue
            try:
                chunk = os.read(self._controller_fd, 65536)
            except OSError as exc:
                if exc.errno != errno.EIO:
                    raise
                chunk = b""
            if not chunk:
                output += decoder.decode(b"", final=True)
                return output.replace("\r", ""), True
            output += decoder.decode(chunk)
            text = output.replace("\r", "")
            if _PROMPT.search(text):
                # Drain a split prompt before returning so it cannot leak into the next turn.
                if not select.select([self._controller_fd], [], [], 0.02)[0]:
                    return text, False
        self._broken = True
        raise TimeoutError(f"No recognized Zork prompt within {self.timeout}s. "
                           f"Reset the environment. Last output: {output[-500:]!r}")

    def step(self, action: int) -> tuple[np.ndarray, float, bool, bool, dict]:
        """Edit the command buffer, or submit it; editing consumes no game turn."""
        self._require_ready()
        if not self.action_space.contains(action):
            raise ValueError(f"action must be in {self.action_space}")
        action = int(action)
        if action == 1 and self._buffer.strip():
            return self.command(self._buffer.strip())
        if action == HISTORY_PREVIOUS:
            self._recall(-1)
        elif action == HISTORY_NEXT:
            self._recall(1)
        elif action == 2:
            self._buffer = self._buffer[:-1]
        elif action == 3:
            self._buffer = ""
        elif 4 <= action < HISTORY_PREVIOUS and len(self._buffer) < self.max_command_length:
            self._buffer += CHARACTERS[action - 4]
        return self.render(), 0.0, False, False, self._info()

    def _recall(self, direction: int) -> None:
        """Browse submitted lines, restoring the draft when moving past the newest."""
        if not self._commands:
            return
        if self._history_index is None:
            if direction > 0:
                return
            self._history_draft = self._buffer
            self._history_index = len(self._commands)
        index = max(0, self._history_index + direction)
        if index >= len(self._commands):
            self._buffer = self._history_draft
            self._history_index = None
            self._history_draft = ""
            return
        self._history_index = index
        self._buffer = self._commands[index]["text"]

    def command(self, text: str) -> tuple[np.ndarray, float, bool, bool, dict]:
        """Submit one ASCII input line directly, useful for agents and smoke checks."""
        self._require_ready()
        if not isinstance(text, str) or not text.strip() or len(text) > self.max_command_length:
            raise ValueError("command must be a nonempty string within max_command_length")
        if any(ord(c) < 32 or ord(c) > 126 for c in text):
            raise ValueError("command must be a single printable ASCII line")
        if _FILE_COMMAND.search(text):
            raise ValueError("File commands are disabled; use get_state()/set_state()")
        try:
            data = (text + "\n").encode("ascii")
            while data:
                data = data[os.write(self._controller_fd, data):]
            self._response, self._terminated = self._read_response()
        except Exception:
            self._broken = True
            raise
        self._commands.append({"text": text, "response_sha256": _digest(self._response),
                               "terminated": str(self._terminated)})
        self._transcript += "\n" + text + "\n" + self._response
        self._buffer = ""
        self._history_index = None
        self._history_draft = ""
        previous_score = self._score
        self._update_status()

        reward = (
            float(self._score - previous_score)
            if self._score is not None and previous_score is not None
            else 0.0
        )
        return self.render(), reward, self._terminated, False, self._info(text)

    def _require_ready(self) -> None:
        if self._process is None or self._broken or self._terminated:
            raise RuntimeError("Call reset() before playing or after interpreter failure/EOF")

    def _update_status(self) -> None:
        matches = list(_STATUS.finditer(self._response))
        if matches:
            self._score, self._moves = map(int, matches[-1].groups())

    def _info(self, command: str | None = None) -> dict:
        return {"command": command, "response_text": self._response if command else "",
                "text": self._transcript, "input_buffer": self._buffer,
                "score": self._score, "moves": self._moves,
                "command_count": len(self._commands), "seed": self._seed,
                "interpreter_exited": self._terminated}

    def render(self) -> np.ndarray:
        """Draw the most recent transcript lines and command buffer offscreen."""
        import pygame

        surface = pygame.Surface((self.width, self.height))
        surface.fill((0, 0, 0))
        rows = max(1, (self.height - 32) // self._line_height)
        visible = re.sub(r"(?:^|\n)>[ \t]*\Z", "", self._transcript)
        lines = [part for line in visible.splitlines()
                 for part in (textwrap.wrap(line, self._columns,
                                            replace_whitespace=False) or [""])]
        lines += textwrap.wrap("> " + self._buffer, self._columns) or ["> "]
        for index, line in enumerate(lines[-rows:]):
            surface.blit(self._font.render(line, True, (235, 235, 235)),
                         (16, 16 + index * self._line_height))
        return np.transpose(pygame.surfarray.array3d(surface), (1, 0, 2)).copy()

    def get_state(self) -> bytes:
        """Return a versioned replay save; this does not issue an in-game SAVE command."""
        if self._process is None or self._broken:
            raise RuntimeError("No valid state; call reset()")
        return json.dumps({"version": 2, "story": self._story_hash,
                           "interpreter": self._executable_hash, "columns": self._columns,
                           "seed": self._seed, "commands": self._commands,
                           "buffer": self._buffer, "history_index": self._history_index,
                           "history_draft": self._history_draft, "transcript_sha256": _digest(self._transcript)},
                          sort_keys=True, separators=(",", ":")).encode("utf-8")

    def set_state(self, blob: bytes) -> tuple[np.ndarray, dict]:
        """Restart and replay; refuse mismatched story/build or divergent responses."""
        state = json.loads(blob)
        if state["version"] not in (1, 2):
            raise ValueError("Unsupported Zork save version")
        if (state["story"], state["interpreter"], state["columns"]) != (
                self._story_hash, self._executable_hash, self._columns):
            raise ValueError("Save needs the same story, dfrotz binary and terminal width")
        if not isinstance(state["seed"], int) or not 1 <= state["seed"] < 2**31:
            raise ValueError("Invalid replay seed")
        buffer = state["buffer"]
        if (not isinstance(buffer, str) or len(buffer) > self.max_command_length
                or any(not 32 <= ord(c) <= 126 for c in buffer)):
            raise ValueError("Invalid saved input buffer")
        history_index = state["history_index"] if state["version"] == 2 else None
        history_draft = state["history_draft"] if state["version"] == 2 else ""
        if history_index is not None and (
                type(history_index) is not int or not 0 <= history_index < len(state["commands"])):
            raise ValueError("Invalid saved history position")
        if (not isinstance(history_draft, str) or len(history_draft) > self.max_command_length
                or any(not 32 <= ord(c) <= 126 for c in history_draft)
                or (history_index is None and history_draft)):
            raise ValueError("Invalid saved history draft")
        self.close()
        self._seed = state["seed"]
        self._commands = []
        self._buffer = ""
        self._history_index = None
        self._history_draft = ""
        self._score = self._moves = None
        self._terminated = self._broken = False
        try:
            self._start()
            self._response, self._terminated = self._read_response()
            self._transcript = self._response
            self._update_status()
            for expected in state["commands"]:
                self.command(expected["text"])
                if self._commands[-1] != expected:
                    raise RuntimeError("Replay diverged; state was not restored")
            if _digest(self._transcript) != state["transcript_sha256"]:
                raise RuntimeError("Replay transcript differs; state was not restored")
            self._buffer = buffer
            self._history_index = history_index
            self._history_draft = history_draft
            return self.render(), self._info()
        except Exception:
            self.close()
            raise

    def close(self) -> None:
        """Release the child process, pseudo-terminal and private working directory."""
        if self._process is not None:
            if self._process.poll() is None:
                self._process.terminate()
                try:
                    self._process.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    self._process.kill()
                    self._process.wait()
            self._process = None
        if self._controller_fd is not None:
            os.close(self._controller_fd)
            self._controller_fd = None
        if self._directory is not None:
            self._directory.cleanup()
            self._directory = None
