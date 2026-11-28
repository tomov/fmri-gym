"""The stepmania adapter lines the game's music, arrows and judging up with the rig's
measured latencies (humans/adapters/stepmania.py, "Sync")."""

from __future__ import annotations

import pytest

from humans.adapters.base import Latency
from humans.adapters.stepmania import sync_prefs


def test_the_game_is_offset_by_the_rigs_latencies():
    prefs, unmeasured = sync_prefs(Latency(photon=0.018, dac=0.030, acoustic=0.004))
    assert prefs == pytest.approx({"GlobalOffsetSeconds": -0.034, "VisualDelaySeconds": -0.018})
    assert unmeasured == []


def test_what_the_rig_measurement_did_not_measure_counts_as_zero_and_is_said():
    prefs, unmeasured = sync_prefs(Latency(photon=None, dac=0.030, acoustic=None))
    assert prefs == {"GlobalOffsetSeconds": -0.030, "VisualDelaySeconds": 0.0}
    assert unmeasured == ["flip to light (photodiode)", "sound card to ear (microphone)"]


def test_a_silent_block_has_no_sound_to_line_up_and_an_agents_block_no_rig():
    prefs, unmeasured = sync_prefs(Latency(photon=0.018, dac=None, acoustic=0.004))
    assert prefs["GlobalOffsetSeconds"] == 0.0 and unmeasured == []
    assert sync_prefs(None) == ({}, [])
