"""The tools around ``fmri-play`` that are not a run: each is a command of its own, and nothing
outside this package imports from it.

- ``rig-setup`` (:mod:`.rig_setup`): make, check and change a rig file, and measure the rig.
- ``fmri-ses`` (:mod:`.session_script`): the next free session number, for a session script.
- ``gamepad-calibration`` (:mod:`.gamepad_calibration`): calibrate a controller and see what
  it sends.
- :mod:`.photodiode`: the flip-to-photon offset of a rig.
- ``session-logger`` (:mod:`.session_logger`): a session's own recording, beside whatever it
  runs: every input device read from the OS with the OS's own time, marks, the clock.

The windows import PySide6 at the top, so the commands import them only when they open one,
and say how to install it when it is missing (:func:`needs_pyside6`).
"""

from __future__ import annotations


def needs_pyside6(exc: ImportError) -> None:
    """Re-raise a missing PySide6 with the line that installs it."""
    if not (exc.name or "").startswith("PySide6"):
        raise exc
    raise ImportError("this window needs PySide6: `uv sync --extra gui` (name the other "
                      "extras you use too, or uv removes them), or `pip install "
                      "PySide6-Essentials`") from exc
