"""``frame_stride``: a block replays whichever of its frames it kept, one in several or none.

CartPole on the ``gym`` backend, which the core CI job plays.
"""

from __future__ import annotations

import pytest

from humans.save.logging import read_events, read_frames
from tests import verify_replay
from tests.conftest import write_curriculum

pytestmark = pytest.mark.backend("gym")

GAME = {"type": "game", "game": "CartPole-v1", "controls": {"": 0, "LEFT": 0, "RIGHT": 1},
        "fps": 50, "mode": "duration", "duration": 2.0, "show_outcome_duration": 0}


@pytest.mark.parametrize("frame_stride", [1, 3, 0])
def test_a_block_replays_whichever_frames_it_kept(tmp_path, frame_stride):
    config = write_curriculum([{**GAME, "frame_stride": frame_stride}],
                              tmp_path / "curriculum.json")
    verify_replay.record(str(config), str(tmp_path / "run"), 60, 2)
    block = str(next((tmp_path / "run").glob("block-*")))
    frames = [e["frame"] for e in read_events(block) if e["type"] == "frame"]
    assert len(frames) > 6
    if frame_stride:
        assert list(read_frames(block)[1]) == frames[::frame_stride]
    done = verify_replay.check_in_second_process(str(tmp_path / "run"))
    assert done.returncode == 0 and "PASS" in done.stdout, (
        f"the block does not replay:\n{done.stdout}\n{done.stderr[-2000:]}")
