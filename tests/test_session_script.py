"""Session scripts: the committed ones play only runs `neuroimagym play` accepts, on files that
exist, and record themselves from before their first run until they end, however they end."""

from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import time
from pathlib import Path

import pytest

from humans import play

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = sorted(REPO.glob("configs/**/*.sh"))
#: A committed session that records itself.
RECORDED = REPO / "configs" / "examples" / "sessions" / "pilot.sh"
#: What the stand-in ``uv`` answers ``neuroimagym record start`` with: a recording's events file.
RECORDING = "/recordings/1"
#: How a run's call to ``uv`` starts, the command under its full name: ``uv run neuroimagym
#: play ...``; a script may write ``nigym``, the same command (:func:`_calls_of_uv`).
PLAY = ["run", "neuroimagym", "play"]


def _uv_that_logs(tmp_path: Path, on_play: str = "true") -> dict[str, str]:
    """An environment whose ``uv`` writes each call's words into ``uv.log``, a call a line and
    a tab after each word, answers ``neuroimagym record start`` with :data:`RECORDING`, and
    runs ``on_play`` on each ``neuroimagym play`` call."""
    (tmp_path / "bin").mkdir()
    uv = tmp_path / "bin" / "uv"
    log = tmp_path / "uv.log"
    uv.write_text(f'#!/bin/sh\nprintf "%s\\t" "$@" >> "{log}"\nprintf "\\n" >> "{log}"\n'
                  f'case "$2 $3 $4" in\n'
                  f'  "neuroimagym record start"|"nigym record start") echo {RECORDING};;\n'
                  f'  "neuroimagym play "*|"nigym play "*) {on_play};;\nesac\n')
    uv.chmod(0o755)
    return {**os.environ, "PATH": f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}"}


def _calls_of_uv(tmp_path: Path) -> list[list[str]]:
    """Each call's words, the command under its full name whichever name the script wrote."""
    log = tmp_path / "uv.log"
    if not log.exists():
        return []
    calls = [line.rstrip("\t").split("\t") for line in log.read_text().splitlines()]
    return [[*call[:1], "neuroimagym", *call[2:]] if call[1:2] == ["nigym"] else call
            for call in calls]


@pytest.mark.parametrize("script", SCRIPTS, ids=[str(s.relative_to(REPO)) for s in SCRIPTS])
def test_every_run_of_a_committed_session_is_one_neuroimagym_play_accepts(tmp_path, script):
    played = subprocess.run(["sh", script], cwd=REPO, env=_uv_that_logs(tmp_path),
                            capture_output=True, text=True)
    # A session as run (configs/<team>/subjects/) may step into other programs' folders,
    # which exist on its rig and nowhere else; an example session runs anywhere.
    if played.returncode != 0 and "/subjects/" in script.relative_to(REPO).as_posix():
        pytest.skip(f"a session as run, which does not run here: {played.stderr.strip()}")
    assert played.returncode == 0, played.stderr
    runs = [call[len(PLAY):] for call in _calls_of_uv(tmp_path) if call[:len(PLAY)] == PLAY]
    assert runs, f"{script} plays no run"
    arguments = [play.build_parser().parse_args(run) for run in runs]
    for a in arguments:
        assert (REPO / a.rig).is_file(), a.rig
    missing = [a.curriculum for a in arguments if not (REPO / a.curriculum).is_file()]
    # A session as run (configs/<team>/subjects/) may have played curricula of its own branch,
    # which are not in the repository; an example session names only the repository's.
    if missing and "/subjects/" in script.relative_to(REPO).as_posix():
        pytest.skip(f"a session as run, whose curricula are not in the repository: "
                    f"{', '.join(missing)}")
    assert not missing, missing


@pytest.mark.parametrize("on_play, status", [("true", 0), ("exit 1", 1)], ids=["ends", "fails"])
def test_a_session_is_recorded_from_before_its_first_run_until_it_ends(tmp_path, on_play,
                                                                       status):
    session = subprocess.Popen(["sh", RECORDED], cwd=REPO, env=_uv_that_logs(tmp_path, on_play))
    assert session.wait() == status
    calls = _calls_of_uv(tmp_path)
    assert calls[0][:4] == ["run", "neuroimagym", "record", "start"]
    assert calls[0][-2:] == ["--session-pid", str(session.pid)]
    assert calls[-1] == ["run", "neuroimagym", "record", "stop", RECORDING]
    lines = sum(re.match(r"uv run (neuroimagym|nigym) play ", line) is not None
                for line in RECORDED.read_text().splitlines())
    assert [call[:len(PLAY)] for call in calls[1:-1]] == [PLAY] * (lines if status == 0 else 1)


@pytest.mark.parametrize("shell", [
    "sh", pytest.param("dash", marks=pytest.mark.skipif(shutil.which("dash") is None,
                                                        reason="no dash here"))])
def test_a_session_interrupted_stops_its_recording(tmp_path, shell):
    session = subprocess.Popen([shell, RECORDED], cwd=REPO,
                               env=_uv_that_logs(tmp_path, "sleep 30"), start_new_session=True)
    deadline = time.monotonic() + 10
    while len(_calls_of_uv(tmp_path)) < 2 and time.monotonic() < deadline:
        time.sleep(0.05)
    time.sleep(0.2)                                    # the first run's sleep has started
    os.killpg(session.pid, signal.SIGINT)              # Ctrl+C, to the terminal's group
    assert session.wait(timeout=10) != 0
    assert _calls_of_uv(tmp_path)[-1] == ["run", "neuroimagym", "record", "stop", RECORDING]
