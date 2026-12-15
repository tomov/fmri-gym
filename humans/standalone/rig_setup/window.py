"""The rig form of ``neuroimagym rig``: make, check and change a rig file, one step at a time, and
measure the rig.

A rig file (:mod:`humans.config.rig`) says how one rig plays every run: what
the rig is, its screen, sound and data folder, how the participant responds,
its triggers, and the equipment its rig measurement measures with. The window walks
through these in order; each step must be complete before the next, and a rig
measurement can only be run on the file once it is saved. The rig measurement opens the
same window on a rig whose file is missing or incomplete
(:func:`humans.standalone.rig_setup.cli.ensure_rig`).
"""

from __future__ import annotations

import copy
import glob
import json
import math
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import asdict
from typing import TYPE_CHECKING, Any, Callable, Iterator

from PySide6 import QtCore, QtWidgets
from PySide6.QtCore import Qt

from ...config import rig as rig_file
from ...outputs.display import list_monitors, monitor_label
from ...inputs import (CONTROLLER_CLASSES_BY_NAME, EXPERIMENTER_KEYS, INPUT_DEVICE_CLASSES_BY_NAME,
                       START_KEY, Keyboard, controls_of_input_devices)
from ...sync.triggers import (HID_DEVICES, SYNC_MODES, TRIGGER_BACKENDS, Codes, SyncSettings,
                        TriggerError, Triggers, TriggerSettings)
from ..forms import Field
from .. import widgets as ui
from .ruler import SQUARE_CM

if TYPE_CHECKING:
    from .measure import RigMeasurementSettings

SYNC_FIELDS = [
    Field("mode", "how a run starts", "choice", SYNC_MODES,
          tip=f"What happens after the experimenter presses {START_KEY}. wait: the run waits "
              "for the key your scanner's trigger box types at each volume (fMRI). send: the run "
              "sends a start code on the trigger line, which starts your recording (MEG, EEG). none: "
              "the run starts at once (no scanner)."),
    Field("key", "trigger key", tip="The name of the key your trigger box types at each "
                                    "volume, usually EQUALS or 5. The run starts at the first "
                                    "one."),
    Field("scanner_start", "start code", "int",
          tip="The code sent on the trigger line to start the recording. It must share no bit "
              "with the other codes."),
    Field("delay", "delay (s)", "float",
          tip="Seconds to wait after the start code before the run starts, for a recording "
              "that needs a moment to come up. 0 if it starts at once."),
]

#: Which of the start fields each way of starting uses.
SYNC_ROWS = {"wait": ("key",), "send": ("scanner_start", "delay"), "none": ()}

TRIGGER_FIELDS = [
    Field("backend", "trigger line", "choice", TRIGGER_BACKENDS,
          tip="How codes reach your recording. null: no codes are sent (fMRI, or no recording). "
              "serial: a serial or USB-serial port. parallel: a parallel port. hid: a USB box's "
              "digital port (on a computer with no parallel port, such as a Mac). lsl: a Lab "
              "Streaming Layer stream on the network. dlpio8: a DLP-IO8 box on a USB-serial "
              "port. megttlbox: NeuroSpin's MEG TTL box (an Arduino) on a USB-serial port."),
    Field("hid_device", "USB box", "choice", tuple(HID_DEVICES),
          tip="The USB box the trigger cable is plugged into. mcc-1208fs: a Measurement "
              "Computing USB-1208FS."),
    Field("port", "port", "combo", tip="The port the trigger cable is plugged into, e.g. "
                                       "/dev/ttyUSB0, COM3 or /dev/parport0; on a USB box, its "
                                       "digital port, e.g. A. The list shows the ports found on "
                                       "this computer."),
    Field("lsl_stream_name", "LSL stream", tip="The name your recording software listens to."),
    Field("pulse_ms", "pulse length (ms)", "float",
          tip="How long a code stays on the port before it is cleared."),
    Field("on_frame", "a code on every frame", "bool", default=True,
          tip="Mark every game frame shown on screen in the recording, so frames can be lined "
              "up with the data offline."),
    Field("frame_every", "frame code every N frames", "int",
          tip="Send a frame code every N frames only (1: every frame), for a trigger line too "
              "slow to keep up."),
    Field("on_episode_start", "a code at each episode start", "bool", default=True,
          tip="Mark the first frame of every episode (each new game or level) in the recording."),
]

CODE_FIELDS = [
    Field("frame_bits", "frame code bits", "int",
          tip="How many bits the frame codes count with: 3 gives frame codes 1 to 7. The other "
              "codes must use higher bits."),
    Field("task_start", "run start code", "int", tip="Sent when the run starts."),
    Field("task_stop", "run end code", "int", tip="Sent when the run ends."),
    Field("episode_start", "episode start code", "int",
          tip="Sent with the first frame of each episode."),
]

#: Which trigger-line fields each line uses.
BACKEND_ROWS = {"null": (), "serial": ("port",), "parallel": ("port", "pulse_ms"),
                "hid": ("hid_device", "port", "pulse_ms"), "lsl": ("lsl_stream_name",),
                "dlpio8": ("port", "pulse_ms"), "megttlbox": ("port", "pulse_ms")}

#: The rig file's ``"rig_measurement"``, as a form
#: (:class:`~humans.config.rig.RigMeasurementConfig`).
RIG_MEASUREMENT_FIELDS = [
    Field("photodiode", "photodiode", "choice", rig_file.PHOTODIODE_READOUTS,
          tip="A light sensor taped to the screen measures when an image really appears. "
              "none: this rig has none. soundcard: it is plugged into this computer's "
              "sound-card input, and the delay is measured then. recording: your "
              "MEG/EEG system records it, and you compare it to the frame codes afterwards."),
    Field("input_device", "sound-card input", "combo",
          tip="The sound-card input the photodiode (and the microphone) is plugged into. The "
              "list shows this computer's inputs. Blank: the default input."),
    Field("has_mic", "microphone at the ear", "bool", default=False,
          tip="A microphone at the participant's ear, on the sound card's second input: the "
              "rig measurement then measures when the sound is heard, not only when it is sent."),
    Field("recording_hz", "recording rate (Hz)", "float",
          tip="Your MEG/EEG system's sampling rate. The rig measurement checks each frame "
              "code lasts long enough to be seen in the recording. Blank if this rig records nothing."),
    Field("frame_rates", "more frame rates (fps)", "list",
          tip="Frame rates your games play at that the rig measurement also tests, separated by "
              "commas (e.g. 35). Every rig measurement already tests 60 and 30 fps."),
]

#: The rig file's ``"photodiode_patch"``, as a form
#: (:class:`~humans.outputs.display.PhotodiodePatch`).
PHOTODIODE_PATCH_FIELDS = [
    Field("corner", "photodiode corner", "choice", rig_file.PHOTODIODE_CORNERS,
          tip="The corner of the screen the photodiode is taped to: br bottom right, bl bottom "
              "left, tr top right, tl top left. Every run paints a square there, white and "
              "black in turn from one game frame to the next, and the rig measurement flashes "
              "it."),
    Field("size_px", "square's side (px)", "int",
          tip="The side of the square, in pixels: big enough to cover the photodiode."),
]

#: The rig file's ``"eyelink"``, as a form (:class:`~humans.config.rig.EyelinkConfig`); blank:
#: the rig has no EyeLink.
EYELINK_FIELDS = [
    Field("host_ip", "EyeLink Host PC address",
          tip="The IP address of the EyeLink's Host PC (an EyeLink comes set to 100.1.1.1). "
              "Blank: this rig has no EyeLink."),
]

#: The rig file's ``"dbp_meg"``, as a form (:class:`~humans.config.rig.DbpMegConfig`): each
#: row a DBP_MEG flag of the same name; blank, the program's own default.
DBP_MEG_FIELDS = [
    Field("exclusive_fullscreen", "exclusive fullscreen", "choice",
          rig_file.DBP_MEG_EXCLUSIVE_FULLSCREEN,
          tip="on: the programs switch the monitor to their resolution; off: they cover the "
              "desktop at its own; auto: they decide. Blank: the programs' default."),
    Field("is_realtime", "real-time priority", "bool", default=True,
          tip="The programs raise their scheduling priority, for steadier frame timing (their "
              "no-realtime, unticked)."),
    Field("realtime_priority", "real-time priority level", "int",
          tip="1 to 99, no higher than the RLIMIT_RTPRIO granted to the user. Blank: the "
              "programs' default."),
    Field("center_shift_x", "center shift right (px)", "int",
          tip="Everything drawn moves right by this many screen pixels (negative: left), for a "
              "projector whose image is not centred where the participant looks. The "
              "photodiode square does not move. DBP_MEG's MEG-display-calibration finds it."),
    Field("center_shift_y", "center shift up (px)", "int",
          tip="Everything drawn moves up by this many screen pixels (negative: down)."),
    Field("magnification", "magnification", "float",
          tip="Everything drawn is magnified about the centre of the screen by this factor, "
              "before the shift (1: none)."),
]

#: Window sizes offered when not fullscreen (those that fit the monitor).
WINDOW_SIZES = ((800, 600), (1024, 768), (1280, 720), (1280, 1024), (1600, 900), (1920, 1080))
#: How the window names the fields describing the rig.
_ABOUT_LABELS = {"pi": "PI", "modality": "modality", "monitor": "monitor or projector",
                 "photodiode": "photodiode", "audio_path": "sound path to the ear",
                 "trigger_hardware": "trigger hardware", "notes": "notes (optional)"}
#: The fields describing the rig that may be left blank in the window.
_OPTIONAL = ("notes",)
#: The rig's fixations, as the window names them.
_FIXATIONS = {"start_fixation": "fixation at the start (s)",
              "end_fixation": "fixation at the end (s)"}
#: What a new rig's fixations start on: fMRI's, for the haemodynamic lag.
NEW_RIG_FIXATION_S = 10.0
#: The screen geometry's fields, as the window names them, and what each is.
_GEOMETRY_FIELDS = {
    "width_cm": ("image width (cm)", "The width of the image on the participant's screen, "
                 "measured with a ruler: a projector's projected image, a monitor's lit area "
                 "without its frame."),
    "height_cm": ("image height (cm)", "The height of the image on the participant's screen, "
                  "measured as its width."),
    "distance_cm": ("eye to screen (cm)", "From the participant's eye to the screen; in a "
                    "scanner, from the eye to the mirror plus from the mirror to the screen."),
}
#: How far the image's shape in cm may be from its shape in pixels before the window warns.
_SHAPE_TOLERANCE = 0.03
#: The aspect ratios a screen's is written as when it is one of them, within 1%.
_COMMON_ASPECTS = ((16, 9), (16, 10), (4, 3), (5, 4), (3, 2), (21, 9))


def aspect_text(width: float, height: float) -> str:
    """``width`` to ``height`` as ``16:9`` when it is a common aspect ratio, else ``1.54:1``."""
    for across, down in _COMMON_ASPECTS:
        if abs(width / height / (across / down) - 1) < 0.01:
            return f"{across}:{down}"
    return f"{width / height:.2f}:1"


def parse_aspect(text: str) -> float:
    """An aspect ratio typed ``16:9``, ``1.78:1`` or ``1.78``, as width over height.

    :raises ValueError: when it is none of these, or not more than 0.
    """
    across, _, down = text.strip().partition(":")
    ratio = float(across) / float(down or 1)
    if not ratio > 0:
        raise ValueError(f"{text!r} is not an aspect ratio")
    return ratio


def size_from_diagonal(diagonal_cm: float, aspect: float) -> tuple[float, float]:
    """The image's width and height in cm, from its diagonal and its aspect ratio."""
    height = diagonal_cm / math.hypot(aspect, 1)
    return round(aspect * height, 1), round(height, 1)



def window_sizes(width: int, height: int) -> list[str]:
    """The window sizes to offer on a ``width`` x ``height`` monitor, its own size last."""
    fits = [f"{w}x{h}" for w, h in WINDOW_SIZES if w <= width and h <= height]
    return [*fits, f"{width}x{height}"] if f"{width}x{height}" not in fits else fits


def triggers_section(sync: dict, trigger: dict, codes: dict,
                     input_codes: dict[str, int] | None = None) -> dict:
    """Assemble the ``triggers`` section from the three forms and the input codes.

    Bools are written even at their default; the sync form's start code goes to
    ``codes``, and so do ``input_codes`` when there are any; ``sync`` keeps only its
    mode's rows (an unknown mode keeps all, for :class:`TriggerSettings` to refuse by name).
    """
    sync = dict(sync)
    start = sync.pop("scanner_start", None)
    if sync["mode"] in SYNC_ROWS:
        sync = {k: v for k, v in sync.items() if k == "mode" or k in SYNC_ROWS[sync["mode"]]}
    codes = codes if start is None else {**codes, "scanner_start": start}
    codes = {**codes, "inputs": input_codes} if input_codes else codes
    stated = {f.key: f.default for f in TRIGGER_FIELDS if f.kind == "bool"} | trigger
    ordered = {f.key: stated[f.key] for f in TRIGGER_FIELDS if f.key in stated}
    return {"sync": sync, **ordered, "codes": codes}


def describe_triggers(section: dict) -> str:
    """What a run will do on the trigger side, in a few plain lines.

    :raises ValueError: if the section does not validate.
    :raises TriggerError: if ``sync.mode`` is ``send`` with the ``null`` backend.
    """
    m = TriggerSettings.from_dict(section)
    sync = m.sync
    where = {"lsl": m.lsl_stream_name,
             "hid": f"{m.hid_device} port {m.port}"}.get(m.backend, m.port)
    if sync.mode == "wait":
        start = (f"After {START_KEY}, the run waits for {sync.key!r} from the trigger box, "
                 "then starts.")
    elif sync.mode == "send":
        start = (f"After {START_KEY}, the run sends the start code {m.codes.scanner_start} on "
                 f"{m.backend} {where}, waits {sync.delay:g} s, then starts.")
    else:
        start = f"After {START_KEY}, the run starts at once."
    if m.backend == "null":
        return start + "\nNo codes are sent: the timing is in the run's log files only."
    inputs = ", ".join(f"{control} {code}" for control, code in m.codes.inputs.items())
    frames = (f"a frame code (1 to {m.codes.frame_mask}) every {m.frame_every} frame(s)"
              if m.on_frame else f"each response button's bit while it is held ({inputs})"
              if inputs else "no frame codes")
    return "\n".join([
        start,
        f"Codes on {m.backend} {where}: run start {m.codes.task_start}, episode start "
        f"{m.codes.episode_start if m.on_episode_start else '(off)'}, {frames}, "
        f"run end {m.codes.task_stop}."])


def rig_summary(path: str | None) -> str:
    """A rig file in a few lines: what every run on it gets, or why no run would start on it.

    :param path: the rig file; ``None`` or blank: none picked yet.
    """
    if not path:
        return "No rig picked yet."
    if not os.path.isfile(path):
        return f"{path} does not exist yet."
    try:
        rig = rig_file.RigConfig.open(path)
    except ValueError as exc:
        return f"This rig file is not complete, and no run would start on it:\n{exc}"
    measured = len(rig.measured_latency_files)
    return "\n".join([_describe(rig, rig_file.load(path).get("triggers")),
                      f"Rig measurements that measured this rig on this computer: {measured}."
                      if measured else "This rig has not been measured on this computer yet: "
                      "run the long rig measurement once."])


def _describe(rig: rig_file.RigConfig, triggers: dict | None) -> str:
    """What every run on ``rig`` gets, in a few lines."""
    screen = rig.screen
    window = ("fullscreen" if screen.is_fullscreen
              else f"a {screen.size[0]}x{screen.size[1]} window")
    responses = (f"; response keys {', '.join(rig.response_keys)}" if rig.response_keys
                 else "")
    ends = [f"{s:g} s at the {end}" for end, s in (("start", rig.start_fixation),
                                                     ("end", rig.end_fixation)) if s is not None]
    fixation = f"Fixation cross: {' and '.join(ends) if ends else 'none'}" + (
        f".   WARNING: {rig.fixation_warning}" if rig.fixation_warning else "")
    return "\n".join([
        f"Screen: {window} on monitor {screen.monitor}, vsync {'on' if screen.has_vsync else 'off'}",
        f"Inputs: {', '.join(rig.inputs)}{responses}",
        f"Game sound: {'on' if rig.has_audio else 'off'}.   Data saved in: {rig.data_root}",
        fixation,
        describe_triggers(triggers) if triggers else
        f"Triggers: NOT SET -- a run waits for {SyncSettings().key!r} and sends no codes.",
        *([f"EyeLink: its Host PC at {rig.eyelink.host_ip}"] if rig.eyelink else []),
        *(["DBP_MEG only: " + ", ".join(f"{k} {v}" for k, v in rig.dbp_meg.record().items())]
          if rig.dbp_meg.record() else [])])


def measurement_plan(rig: rig_file.RigConfig) -> str:
    """What a rig measurement tests on ``rig``, and what it leaves out and why, in plain lines."""
    return "\n".join(measurement_plan_by_measurement(rig).values())


def measurement_plan_by_measurement(rig: rig_file.RigConfig) -> dict[str, str]:
    """:func:`measurement_plan`'s lines, by the name of the measurement that tests them
    (:data:`~.measure.MEASUREMENTS`, in its order)."""
    from .measure import LONG, QUICK  # pygame and numpy: only once a rig is shown

    def rates(settings: RigMeasurementSettings) -> str:
        found = [*settings.frame_rates, *rig.rig_measurement.frame_rates]
        return ", ".join(f"{r:g}" for r in dict.fromkeys(found))

    t, c = rig.triggers, rig.rig_measurement
    codes = t.backend != "null"
    lines = {"display": "• Screen: whether images change exactly with the screen's refresh.",
             "frames": f"• Frame timing: a test pattern played like a game at {rates(QUICK)} fps "
             f"(long rig measurement: {rates(LONG)})"
             + (", with its frame codes" + (f", each lasting at least 2 samples at "
                                            f"{c.recording_hz:g} Hz" if c.recording_hz else "")
                if codes and t.on_frame else "") + "."}
    line = {"lsl": t.lsl_stream_name, "hid": f"{t.hid_device} port {t.port}"}.get(t.backend,
                                                                                t.port or "")
    sent = (f"every code sent on {t.backend} {line}".strip()
            if codes else "")
    pulses = (f"the scanner's {t.sync.key!r} counted at each volume" if t.sync.mode == "wait"
              else "")
    lines["triggers"] = (f"• Triggers: {'; '.join(w for w in (sent, pulses) if w)}."
                         if sent or pulses else "• Triggers: not tested -- this rig sends no "
                                                "codes and waits for no scanner.")
    keys = ([f"each button and stick direction of the {n}" for n in rig.inputs
             if n in CONTROLLER_CLASSES_BY_NAME]
            + [f"{k} ({v or 'response key'})" for k, v in rig.response_keys.items()])
    lines["controls"] = (f"• Responses: the participant presses each when asked -- "
                         f"{', '.join(keys)}." if keys else "• Responses: not tested -- no "
                                                            "controller listed and no response "
                                                            "keys.")
    corner = f" (corner {rig.photodiode_patch.corner})" if rig.photodiode_patch else ""
    photodiode = {"none": "• Photodiode: not tested -- this rig has none.",
                  "soundcard": f"• Photodiode: the delay before each image appears, measured "
                               f"on the {c.input_device or 'default'} input{corner}.",
                  "recording": "• Photodiode: flashes for you to compare with the frame codes "
                               "in your recording."}[c.photodiode]
    sound = (("• Sound: the delay before each click leaves the sound card"
              + (", and before it reaches the ear." if c.has_mic else "."))
             if rig.has_audio else "• Sound: not tested -- game sound is off on this rig.")
    lines["photodiode"] = f"{photodiode}\n{sound}"  # the sound is clicked on the same flashes
    return lines


def pick_measurements(rig: rig_file.RigConfig, is_long: bool) -> tuple[str, ...] | None:
    """Ask which measurements to take on ``rig``: one box per measurement, every one ticked.

    :param is_long: the long rig measurement; otherwise the quick one.
    :return: the names ticked (:data:`~.measure.MEASUREMENTS`, in its order); ``None`` when
        cancelled.
    """
    from .measure import LONG, QUICK

    ui.app()
    dialog = QtWidgets.QDialog()
    dialog.setWindowTitle("Rig measurement")
    layout = QtWidgets.QVBoxLayout(dialog)
    about = (LONG if is_long else QUICK).about
    intro = QtWidgets.QLabel(f"The {'long' if is_long else 'short'} rig measurement of "
                             f"{rig.path} ({about}). Untick a test to leave it out: the report "
                             "lists it as not run.")
    intro.setWordWrap(True)
    layout.addWidget(intro)
    boxes = {}
    for name, line in measurement_plan_by_measurement(rig).items():
        boxes[name] = QtWidgets.QCheckBox(line.replace("• ", ""))
        boxes[name].setChecked(True)
        layout.addWidget(boxes[name])
    buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Cancel)
    start = buttons.addButton("Start", QtWidgets.QDialogButtonBox.ButtonRole.AcceptRole)
    for box in boxes.values():
        box.toggled.connect(lambda _on: start.setEnabled(any(b.isChecked()
                                                             for b in boxes.values())))
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)
    if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
        return None
    return tuple(name for name, box in boxes.items() if box.isChecked())


def run_rig_measurement(path: str, is_long: bool, measurement_names: tuple[str, ...]) -> str:
    """Measure the rig whose file is at ``path``, as ``neuroimagym rig --measure`` does; say how
    it went.

    :param is_long: the long rig measurement; otherwise the quick one.
    :param measurement_names: the measurements to take (:data:`~.measure.MEASUREMENTS`).
    :return: a few lines for the person who started it: the verdict and the report's path.
    """
    from ...save.bids import next_session
    from .measure import SUBJECT

    rig = rig_file.RigConfig.open(path)
    ses = next_session(rig.data_root, SUBJECT)
    command = [sys.executable, "-m", "humans.standalone.rig_setup", "--rig", path, "--measure",
               *(["--long"] if is_long else []),
               "--measurements", ",".join(measurement_names)]
    print("neuroimagym rig: " + " ".join(command), file=sys.stderr)
    status = subprocess.run(command, check=False).returncode
    reports = glob.glob(os.path.join(rig.data_root, SUBJECT, f"ses-{ses:03d}", "*", "*",
                                     "report.html"))
    if not reports:
        return (f"The rig measurement stopped before it finished (exit status {status}). The "
                "terminal says why.")
    with open(os.path.join(os.path.dirname(reports[0]), "manifest.json")) as f:
        manifest = json.load(f)
    verdict = ("every test passed" if manifest["status"] == "pass"
               else f"failed: {manifest['failed_tests'] or 'see the report'}")
    return f"Rig measurement {verdict}.\n\nThe report: {os.path.abspath(reports[0])}"


def trigger_defaults() -> dict:
    """The backend form's defaults: :class:`TriggerSettings` minus its sub-sections."""
    d = asdict(TriggerSettings())
    for key in ("sync", "codes", "defaulted"):
        d.pop(key)
    return d


def _sound_inputs() -> list[str]:
    """This computer's sound-card inputs, by name; none when sound cannot be queried."""
    try:
        import sounddevice
        return [d["name"] for d in sounddevice.query_devices() if d["max_input_channels"] > 0]
    except Exception:  # noqa: BLE001 -- no PortAudio here: nothing to offer, the name is typed
        return []


#: Asks, in a process of its own, which controllers are plugged in and their newest
#: calibrations: finding one starts SDL's display, which must not run inside this window.
_CONTROLLER_PROBE = """
import json, os
from humans.inputs import CalibrationError, detect_controllers
try:
    found = detect_controllers()
except CalibrationError as exc:
    print(json.dumps({"devices": [], "error": str(exc)}))
else:
    for d in found:
        d["calibrated"] = d["calibration"] and os.path.getmtime(d["calibration"])
    print(json.dumps({"devices": found, "error": None}))
"""


def controller_status() -> dict[str, Any]:
    """The controllers plugged in now, and when each was last calibrated on this computer.

    :return: ``devices`` (:func:`humans.inputs.detect_controllers`'s, each with ``calibrated``: a
        time, or ``None``: never) and ``error`` (why a calibration cannot be read, or
        ``None``).
    """
    try:
        done = subprocess.run([sys.executable, "-c", _CONTROLLER_PROBE], capture_output=True,
                              text=True, timeout=15)
        return json.loads(done.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, ValueError, IndexError) as exc:
        return {"devices": [], "error": f"could not look: {exc}"}


def _controller_line(status: dict[str, Any]) -> str:
    """The controllers plugged in, in words, and what to do about their calibration."""
    if status["error"]:
        return f"Game controller: {status['error']}"
    if not status["devices"]:
        return ("No game controller is plugged in now. Plug in the participant's controller "
                "to calibrate it, then press Look again.")
    return " ".join(_device_line(d) for d in status["devices"])


def _device_line(d: dict[str, Any]) -> str:
    """One controller plugged in: what it is read as, and when it was last calibrated."""
    kind = (f'read as "{d["input"]}"' if d["input"] else
            "not a kind of device neuroimagym reads")
    if d["calibrated"] is None:
        return (f"Plugged in now: {d['device_name']}, {kind}. It has never been calibrated on "
                "this computer: calibrate it before a session.")
    when = time.strftime("%d %b %Y, %H:%M", time.localtime(d["calibrated"]))
    return (f"Plugged in now: {d['device_name']}, {kind}, last calibrated on this computer on "
            f"{when}. Calibrate it again if its sticks feel wrong.")


def _trigger_ports() -> list[str]:
    """The serial and parallel ports found on this computer, and its USB boxes' ports."""
    from .measure import detect_outputs
    return list(dict.fromkeys(p["port"] for p in detect_outputs()))


class RigPick(QtWidgets.QWidget):
    """A rig file to pick: the repo's in a drop-down, or any other with Browse...;
    ``changed`` says which file is picked now."""

    changed = QtCore.Signal(str)

    def __init__(self, path: str | None = None) -> None:
        super().__init__()
        self.combo = QtWidgets.QComboBox()
        self.combo.setEditable(True)
        self.combo.setMinimumWidth(380)
        self.combo.lineEdit().setPlaceholderText("configs/<team>/rigs/<rig>.json")
        self.combo.setToolTip("The rigs of this repository. Browse... to pick a rig file "
                              "elsewhere.")
        self.combo.addItems(rig_file.rig_files())
        self.combo.setCurrentText(path or "")
        self.combo.currentTextChanged.connect(lambda text: self.changed.emit(text.strip()))
        browse = ui.button("Browse...", self._browse)
        browse.setToolTip("Pick a rig file anywhere on this computer.")
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.combo, 1)
        layout.addWidget(browse)

    def path(self) -> str:
        """The rig file picked; blank when none."""
        return self.combo.currentText().strip()

    def set_path(self, path: str | None) -> None:
        """Pick ``path`` (a new file is added to the list)."""
        if path and self.combo.findText(path) < 0:
            self.combo.addItem(path)
        self.combo.setCurrentText(path or "")

    def _browse(self) -> None:
        start = os.path.dirname(self.path()) or str(rig_file.CONFIGS)
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Pick a rig file", start,
                                                        "Rig file (*.json)")
        if path:
            self.set_path(os.path.relpath(path) if not os.path.relpath(path).startswith("..")
                          else path)


#: Each step of the window: its title and what the user has to do on it.
_STEPS = [
    ("About this rig",
     "Describe this setup so that you, and anyone reading its rig measurement reports, can tell it "
     "apart from others. Say what is actually plugged in; write \"none\" for a part this rig "
     "does not have."),
    ("Screen, sound, fixation and data",
     "Which screen the participant sees, how the games are shown on it, how big its image is "
     "and how far the participant's eye is from it (measured with a ruler), whether game sound "
     "is played, how long the fixation cross at the start and end of every run lasts, and "
     "where the data of every run on this rig is saved."),
    ("Response devices",
     "How the participant answers. Games are played with the keyboard and the input devices "
     "ticked here; a curriculum names their controls. A button box that types keys by itself "
     "is the keyboard: list its keys under Response keys. A keyboard alone needs nothing "
     "here."),
    ("Triggers",
     "How a run starts with your scanner or recording, and which codes it sends to the "
     "recording. Pick the preset that matches your setup and press Apply, then adjust: only the "
     "options that apply to your choices are shown."),
    ("Rig measurement equipment",
     "The rig measurement measures this rig's timing with this equipment. Set what this rig has; "
     "what the rig measurement will then test is listed below."),
    ("Save and check",
     "Read the summary, then Save. A rig measurement can be run once the file is saved: the short "
     "one (under a minute) before each session, the long one (about 25 minutes) once when the "
     "rig is set up, and again after any change of hardware, drivers or system."),
]
_NO_TRIGGERS = "pick a preset and press Apply, or set the fields"


class _RigWindow(QtWidgets.QDialog):
    """One rig file, filled in step by step: Next is off until the step is complete, and the
    rig measurements are off until the file is saved as shown."""

    def __init__(self, values: dict, path: str, need_triggers: bool = False) -> None:
        super().__init__()
        self.path = path
        #: the rig as last written to ``path`` here; ``None`` until Save
        self.saved: dict | None = None
        #: the file's place, kept as written
        self._kept = {k: values[k] for k in ("site", "rig") if k in values}
        #: triggers are written once the file has them or the user chose them here
        self.has_triggers = "triggers" in values
        #: the controller plugged in (:func:`controller_status`); ``None`` until looked for
        self.controller: dict[str, Any] | None = None
        self.setWindowTitle(f"neuroimagym rig: {path}")
        self.setMinimumSize(800, 700)
        self.title = QtWidgets.QLabel()
        self.title.setStyleSheet("font-size: 16px; font-weight: 600")
        self.intro = QtWidgets.QLabel()
        self.intro.setWordWrap(True)
        self.stack = QtWidgets.QStackedWidget()
        builders: list[Callable[[], QtWidgets.QWidget]] = [
            lambda: self._about_page(values), lambda: self._screen_page(values),
            lambda: self._responses_page(values),
            lambda: self._triggers_page(values.get("triggers", {})),
            lambda: self._measurement_page(values.get("rig_measurement", {}),
                                           values.get("photodiode_patch"),
                                           values.get("eyelink")),
            self._save_page]
        for build in builders:
            scroll = QtWidgets.QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
            scroll.setWidget(build())
            self.stack.addWidget(scroll)
        #: per step, what keeps it from being complete
        self._step_problems: list[Callable[[], list[str]]] = [
            self._about_problems, self._screen_problems, self._responses_problems,
            self._triggers_problems, self._measurement_problems, self._all_problems]
        self.problems = QtWidgets.QLabel()
        self.problems.setWordWrap(True)
        self.problems.setStyleSheet("color: #c0392b")
        self.previous = ui.button("< Previous", lambda: self._go(-1))
        self.next = ui.button("Next >", lambda: self._go(1))
        self.next.setObjectName("run")
        cancel = ui.button("Close", self.reject)
        for b in (self.previous, self.next, cancel):
            b.setAutoDefault(False)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.title)
        layout.addWidget(self.intro)
        layout.addWidget(self.stack, 1)
        layout.addWidget(self.problems)
        bar = QtWidgets.QHBoxLayout()
        bar.addWidget(cancel)
        bar.addStretch(1)
        bar.addWidget(self.previous)
        bar.addWidget(self.next)
        layout.addLayout(bar)
        for form in (self.sync_form, self.code_form, self.trigger_form):
            form.changed.connect(self._triggers_edited)  # after filling: filling is not a choice
        self._show_step(3 if need_triggers else 0)
        self._opened = self._current()

    def _current(self) -> dict | None:
        """The rig the steps say; ``None`` while a number is half typed."""
        try:
            return self.rig
        except ValueError:
            return None

    # -- steps -----------------------------------------------------------------

    def _show_step(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        if index == 2 and self.controller is None:
            QtCore.QTimer.singleShot(0, self._look_for_controller)  # once the step is drawn
        title, intro = _STEPS[index]
        self.title.setText(f"Step {index + 1} of {len(_STEPS)}: {title}")
        self.intro.setText(intro)
        self.previous.setEnabled(index > 0)
        self.next.setVisible(index < len(_STEPS) - 1)
        self._check()

    def _go(self, by: int) -> None:
        index = self.stack.currentIndex()
        if by > 0 and self._step_problems[index]():
            return  # Next is off: Enter on a field does not get past it either
        self._show_step(index + by)

    def _check(self) -> None:
        """Show only the options that apply, and what keeps this step from being complete."""
        self._show_applicable()
        problems = self._step_problems[self.stack.currentIndex()]()
        last = self.stack.currentIndex() == len(_STEPS) - 1
        self.problems.setText(("To save: " if last else "To go on: ") + "; ".join(problems)
                              if problems else "")
        self.next.setEnabled(not problems)
        self._refresh_reports()

    def _show_applicable(self) -> None:
        """Hide, or turn off, what the choices made so far make irrelevant."""
        self.size_pick.setEnabled(not self.switches["is_fullscreen"].isChecked())
        self.ruler_button.setEnabled(self._picked_resolution() is not None)
        self.calibrate.setEnabled(bool((self.controller or {}).get("devices")))
        self.sync_form.show_rows(["mode", *SYNC_ROWS.get(self._value(self.sync_form, "mode"),
                                                         [f.key for f in SYNC_FIELDS])])
        backend = self._value(self.trigger_form, "backend")
        codes = backend != "null"
        on_frame = codes and bool(self._value(self.trigger_form, "on_frame"))
        self.trigger_form.show_rows(["backend", *BACKEND_ROWS.get(backend, ())]
                                    + ["on_frame", "on_episode_start"] * codes
                                    + ["frame_every"] * on_frame)
        self.code_box.setVisible(codes)
        self.input_code_box.setVisible(codes and not on_frame)
        self.code_form.show_rows(["task_start", "task_stop"] + ["frame_bits"] * on_frame
                                 + ["episode_start"] * bool(
                                     self._value(self.trigger_form, "on_episode_start")))
        self.test_button.setVisible(codes)
        diode = self._value(self.measurement_form, "photodiode")
        if diode != "soundcard" and self._value(self.measurement_form, "has_mic"):
            self.measurement_form.write("has_mic", False)  # a microphone is read beside the diode
        sound = self.switches["has_audio"].isChecked()
        self.patch_box.setVisible(diode != "none")
        self.measurement_form.show_rows(["photodiode", "frame_rates"]
                                  + ["input_device"] * (diode == "soundcard")
                                  + ["has_mic"] * (diode == "soundcard" and sound)
                                  + ["recording_hz"] * on_frame)

    @staticmethod
    def _value(form: ui.Form, key: str) -> Any:
        widget = form.widgets[key]
        return (widget.isChecked() if isinstance(widget, QtWidgets.QCheckBox)
                else widget.currentText() if isinstance(widget, QtWidgets.QComboBox)
                else widget.text())

    def _refresh_reports(self) -> None:
        """The fixation warning, the trigger summary, the rig measurement plan and the save step's
        summary, as things stand."""
        self._refresh_fixation_note()
        self._refresh_geometry_note()
        self.trigger_text.setText(self._trigger_report())
        try:
            rig = rig_file.RigConfig.from_dict(self.rig, self.path)
        except ValueError as exc:
            self.plan.setText(f"Complete the steps before to see it: {exc}")
            self.summary.setText(f"Not complete yet: {exc}")
        else:
            self.plan.setText(measurement_plan(rig))
            self.summary.setText(_describe(rig, self.rig.get("triggers")) + "\n\nA rig measurement "
                                 "will test:\n" + measurement_plan(rig))
        self._refresh_saved()

    # -- step 1: about ----------------------------------------------------------

    @staticmethod
    def _page() -> tuple[QtWidgets.QWidget, QtWidgets.QVBoxLayout]:
        page = QtWidgets.QWidget()
        return page, QtWidgets.QVBoxLayout(page)

    def _about_page(self, values: dict) -> QtWidgets.QWidget:
        page, layout = self._page()
        self.fields: dict[str, QtWidgets.QWidget] = {}
        form = QtWidgets.QFormLayout()
        for key, what in rig_file.FIELDS.items():
            if key in ("site", "rig"):   # the file's folder and name
                continue
            form.addRow(_ABOUT_LABELS.get(key, key), self._field(key, str(values.get(key, "")),
                                                          rig_file.EXAMPLES.get(key, ""), what))
        layout.addLayout(form)
        layout.addStretch(1)
        return page

    def _field(self, key: str, value: str, example: str, what: str) -> QtWidgets.QWidget:
        """The widget for one key: a choice for ``modality``, a text box for ``notes``."""
        if key == "modality":
            w = QtWidgets.QComboBox()
            w.addItems(["", *rig_file.MODALITIES])
            w.setCurrentText(value if value in rig_file.MODALITIES else "")
            w.currentTextChanged.connect(self._check)
        elif key == "notes":
            w = QtWidgets.QPlainTextEdit(value)
            w.setFixedHeight(60)
            w.textChanged.connect(self._check)
        else:
            w = QtWidgets.QLineEdit(value)
            w.setPlaceholderText(f"e.g. {example}" if example else "")
            w.textChanged.connect(self._check)
        w.setToolTip(what[0].upper() + what[1:] + ".")
        self.fields[key] = w
        return w

    def _about_problems(self) -> list[str]:
        about = self._about()
        missing = [k for k in self.fields if k not in _OPTIONAL and k not in about]
        names = [_ABOUT_LABELS.get(k, k) for k in missing]
        return (([f"fill in {', '.join(names)}"] if missing else [])
                + rig_file.problems(about))

    def _about(self) -> dict[str, str]:
        out = {}
        for key, w in self.fields.items():
            text = (w.currentText() if isinstance(w, QtWidgets.QComboBox)
                    else w.toPlainText() if isinstance(w, QtWidgets.QPlainTextEdit)
                    else w.text())
            if text.strip():   # a blank field is left out
                out[key] = text.strip()
        return out

    # -- step 2: screen, sound and data ---------------------------------------------

    def _screen_page(self, values: dict) -> QtWidgets.QWidget:
        page, layout = self._page()
        form = QtWidgets.QFormLayout()
        given = values.get("screen", {})  # an invalid file's may be anything: the form redoes it
        screen = {**rig_file.DEFAULTS["screen"], **(given if isinstance(given, dict) else {})}
        self.switches: dict[str, QtWidgets.QCheckBox] = {}
        form.addRow("participant's screen", self._monitor_pick(screen["monitor"]))
        form.addRow("fullscreen", self._switch(
            "is_fullscreen", screen["is_fullscreen"],
            "Fill the whole screen, as a session in the scanner needs. Off: the games are "
            "shown in a window of the size below, handy at a desk."))
        self.size_pick = QtWidgets.QComboBox()
        self.size_pick.setEditable(True)
        self._fill_sizes()
        self.size_pick.setEditText(str(screen["size"]))
        self.size_pick.setToolTip("The window's width x height in pixels. Not used in "
                                  "fullscreen, which takes the screen's own resolution.")
        self.monitor_pick.currentIndexChanged.connect(lambda _i: self._fill_sizes())
        self.size_pick.editTextChanged.connect(self._check)
        form.addRow("window size", self.size_pick)
        self._geometry_rows(form, screen.get("geometry"))
        form.addRow("vsync", self._switch(
            "has_vsync", screen["has_vsync"],
            "Show each image exactly on the screen's refresh. Leave it on, unless the display "
            "test (python -m humans.outputs.display) says this computer cannot do it."))
        form.addRow("game sound", self._switch(
            "has_audio", values.get("has_audio", rig_file.DEFAULTS["has_audio"]),
            "Play the games' sound to the participant. Off: every game is silent on this rig."))
        self.data_root = QtWidgets.QLineEdit(str(values.get("data_root",
                                                            rig_file.DEFAULTS["data_root"])))
        self.data_root.setToolTip("The folder every run's data is saved in, as "
                                  "<folder>/sub-XX/ses-NNN/... A relative folder is taken from "
                                  "where the run is started (the repository's folder).")
        self.data_root.textChanged.connect(self._check)
        browse = ui.button("Browse...", self._browse_data_root)
        row = QtWidgets.QHBoxLayout()
        row.addWidget(self.data_root, 1)
        row.addWidget(browse)
        form.addRow("data folder", row)
        self.fixations: dict[str, QtWidgets.QLineEdit] = {}
        for key, label in _FIXATIONS.items():
            form.addRow(label, self._fixation_field(key, values))
        self.fixation_note = QtWidgets.QLabel()
        self.fixation_note.setWordWrap(True)
        self.fixation_note.setStyleSheet("color: #d35400")
        form.addRow("", self.fixation_note)
        layout.addLayout(form)
        self.dbp_meg_form = ui.Form(DBP_MEG_FIELDS)
        self.dbp_meg_form.set(values.get("dbp_meg", {}) if isinstance(values.get("dbp_meg"),
                                                                     dict) else {})
        self.dbp_meg_form.changed.connect(self._check)
        layout.addWidget(ui.group("Read by the DBP_MEG programs only: neuroimagym play does not "
                                  "use these", self.dbp_meg_form))
        layout.addStretch(1)
        return page

    def _geometry_rows(self, form: QtWidgets.QFormLayout, geometry: Any) -> None:
        """The screen geometry's fields, the diagonal and aspect ratio kept in step with the
        width and height, what they come to in degrees, and the measurement with a ruler."""
        given = geometry if isinstance(geometry, dict) else {}
        self.geometry_fields: dict[str, QtWidgets.QLineEdit] = {}
        for key, (label, tip) in _GEOMETRY_FIELDS.items():
            value = given.get(key)
            edit = QtWidgets.QLineEdit(f"{value:g}" if isinstance(value, (int, float))
                                       else "" if value is None else str(value))
            edit.setToolTip(tip)
            edit.textChanged.connect(self._check)
            self.geometry_fields[key] = edit
        self.diagonal = QtWidgets.QLineEdit()
        self.diagonal.setToolTip("The image's diagonal, in cm: with the aspect ratio, it gives "
                                 "the width and height, and they give it.")
        self.aspect = QtWidgets.QLineEdit()
        self.aspect.setPlaceholderText("16:9")
        self.aspect.setToolTip("The image's width to its height, as 16:9 or 1.78:1; it starts "
                               "on the shape of the screen's pixels.")
        for edit in (self.geometry_fields["width_cm"], self.geometry_fields["height_cm"]):
            edit.textEdited.connect(lambda _text: self._diagonal_from_size())
        for edit in (self.diagonal, self.aspect):
            edit.textEdited.connect(lambda _text: self._size_from_diagonal())
        self._diagonal_from_size()
        resolution = self._picked_resolution()
        if not self.aspect.text() and resolution is not None:
            self.aspect.setText(aspect_text(*resolution))
        for key in ("width_cm", "height_cm"):
            form.addRow(_GEOMETRY_FIELDS[key][0], self.geometry_fields[key])
        form.addRow("image diagonal (cm)", self.diagonal)
        form.addRow("aspect ratio", self.aspect)
        self.ruler_button = ui.button("Measure on the screen...", self._measure_with_ruler)
        self.ruler_button.setToolTip(f"Resize a square on the participant's screen until a "
                                     f"ruler says it is {SQUARE_CM:g} cm each way: fills the "
                                     "width and height from it.")
        self.ruler_note = QtWidgets.QLabel()
        self.ruler_note.setWordWrap(True)
        form.addRow("", self._column(self.ruler_button, self.ruler_note))
        form.addRow(_GEOMETRY_FIELDS["distance_cm"][0], self.geometry_fields["distance_cm"])
        self.geometry_note = QtWidgets.QLabel()
        self.geometry_note.setWordWrap(True)
        form.addRow("", self.geometry_note)

    def _picked_resolution(self) -> tuple[int, int] | None:
        """The picked monitor's pixels; ``None`` when it is not connected here."""
        index = self.monitor_pick.currentData()
        if not (isinstance(index, int) and 0 <= index < len(self.monitors)):
            return None
        return self.monitors[index][0], self.monitors[index][1]

    def _diagonal_from_size(self) -> None:
        """The diagonal and aspect ratio of the width and height typed, once both are."""
        try:
            width, height = (float(self.geometry_fields[k].text()) for k in ("width_cm",
                                                                             "height_cm"))
        except ValueError:
            return
        if width > 0 and height > 0:
            self.diagonal.setText(f"{math.hypot(width, height):.1f}")
            self.aspect.setText(aspect_text(width, height))

    def _size_from_diagonal(self) -> None:
        """The width and height of the diagonal and aspect ratio typed, once both are."""
        try:
            diagonal, aspect = float(self.diagonal.text()), parse_aspect(self.aspect.text())
        except (ValueError, ZeroDivisionError):
            return
        if diagonal > 0:
            width, height = size_from_diagonal(diagonal, aspect)
            self.geometry_fields["width_cm"].setText(f"{width:g}")
            self.geometry_fields["height_cm"].setText(f"{height:g}")

    def _geometry(self) -> dict[str, float]:
        """The screen geometry typed, a blank field left out.

        :raises ValueError: a number half typed, named in the message.
        """
        out = {}
        for key, edit in self.geometry_fields.items():
            text = edit.text().strip()
            if not text:
                continue
            try:
                out[key] = float(text)
            except ValueError:
                raise ValueError(f"{_GEOMETRY_FIELDS[key][0]}: {text!r} is not a number") from None
        return out

    def _refresh_geometry_note(self) -> None:
        """What the geometry comes to in degrees, and whether its shape is the screen's."""
        try:
            geometry = rig_file.ScreenGeometry.from_dict(self._geometry())
        except (ValueError, KeyError):
            self.geometry_note.setText("")
            return
        if any(v <= 0 for v in geometry.record().values()):
            self.geometry_note.setText("")
            return
        note = (f"The image spans {geometry.degrees_for_cm(geometry.width_cm):.1f} x "
                f"{geometry.degrees_for_cm(geometry.height_cm):.1f} degrees; one degree is "
                f"{geometry.cm_for_degrees(1):.2f} cm.")
        resolution = self._picked_resolution()
        if resolution is not None:
            cm_shape = geometry.width_cm / geometry.height_cm
            px_shape = resolution[0] / resolution[1]
            if abs(cm_shape / px_shape - 1) > _SHAPE_TOLERANCE:
                note += (f" Warning: {geometry.width_cm:g} x {geometry.height_cm:g} cm is not "
                         f"the shape of the screen's {resolution[0]} x {resolution[1]} pixels: "
                         "measure them again.")
        self.geometry_note.setText(note)

    def _measure_with_ruler(self) -> None:
        """Measure the image on the participant's screen with a ruler, into the width and
        height."""
        command = [sys.executable, "-m", "humans.standalone.rig_setup.ruler",
                   "--monitor", str(self.monitor_pick.currentData()),
                   *(arg for key, value in self._sizes_typed().items()
                     for arg in (f"--{key.replace('_', '-')}", f"{value:g}"))]
        with self._set_aside():
            done = subprocess.run(command, check=False, capture_output=True, text=True)
        if done.returncode != 0:
            self.ruler_note.setText("Measurement cancelled: nothing changed." if done.returncode
                                    == 2 else f"The measurement failed: {done.stderr.strip()}")
            return
        measured = json.loads(done.stdout.strip().splitlines()[-1])
        for key in ("width_cm", "height_cm"):
            self.geometry_fields[key].setText(f"{measured[key]:g}")
        self._diagonal_from_size()
        self.ruler_note.setText(f"Measured on the screen: {measured['width_cm']:g} x "
                                f"{measured['height_cm']:g} cm.")

    def _sizes_typed(self) -> dict[str, float]:
        """The width and height typed, to start a measurement from; none half typed."""
        try:
            return {k: v for k, v in self._geometry().items() if k != "distance_cm" and v > 0}
        except ValueError:
            return {}


    def _fixation_field(self, key: str, values: dict) -> QtWidgets.QLineEdit:
        """Seconds of one of the rig's fixations; a new rig starts on fMRI's."""
        seconds = values.get(key, None if values else NEW_RIG_FIXATION_S)
        edit = QtWidgets.QLineEdit("" if seconds is None else
                                   f"{seconds:g}" if isinstance(seconds, (int, float))
                                   else str(seconds))
        edit.setPlaceholderText("none")
        edit.setToolTip(f"Seconds of fixation cross every run on this rig shows "
                        f"{'right after the trigger' if key == 'start_fixation' else 'at its end'}"
                        ", outside its curriculum: the baseline the recording needs (fMRI: "
                        "10 s, for the slow blood response; MEG, EEG: a few seconds). Blank: "
                        "none. A rig measurement shows none.")
        edit.textChanged.connect(self._check)
        self.fixations[key] = edit
        return edit

    def _fixation_seconds(self) -> dict[str, float]:
        """The fixations typed, a blank one left out.

        :raises ValueError: a number half typed, named in the message.
        """
        out = {}
        for key, edit in self.fixations.items():
            text = edit.text().strip()
            if not text:
                continue
            try:
                out[key] = float(text)
            except ValueError:
                raise ValueError(f"{_FIXATIONS[key]}: {text!r} is not a number") from None
        return out

    def _refresh_fixation_note(self) -> None:
        try:
            seconds = self._fixation_seconds()
        except ValueError:
            return  # the step's problems say it
        warning = rig_file.fixation_warning(self._about().get("modality"),
                                            seconds.get("start_fixation"),
                                            seconds.get("end_fixation"))
        self.fixation_note.setText(f"Warning: {warning}." if warning else "")

    def _browse_data_root(self) -> None:
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Data folder",
                                                            self.data_root.text() or ".")
        if folder:
            rel = os.path.relpath(folder)
            self.data_root.setText(folder if rel.startswith("..") else rel)

    def _switch(self, key: str, on: Any, tip: str) -> QtWidgets.QCheckBox:
        switch = QtWidgets.QCheckBox()
        switch.setChecked(bool(on))
        switch.setToolTip(tip)
        switch.toggled.connect(lambda _on: self._check())
        self.switches[key] = switch
        return switch

    def _monitor_pick(self, monitor: Any) -> QtWidgets.QComboBox:
        """This computer's monitors, the rig's own shown even when not connected here."""
        self.monitors = list_monitors()
        self.monitor_pick = QtWidgets.QComboBox()
        for index, size in enumerate(self.monitors):
            self.monitor_pick.addItem(monitor_label(index, size), index)
        if self.monitor_pick.findData(monitor) < 0:
            self.monitor_pick.addItem(f"{monitor}: not connected now", monitor)
        self.monitor_pick.setCurrentIndex(self.monitor_pick.findData(monitor))
        self.monitor_pick.setToolTip("The screen the participant sees, among the screens "
                                     "connected now. Screens are numbered, not named: recognise "
                                     "it by its resolution and refresh rate.")
        return self.monitor_pick

    def _fill_sizes(self) -> None:
        """Offer the window sizes that fit the picked monitor, keeping the size typed."""
        index = self.monitor_pick.currentData()
        connected = isinstance(index, int) and 0 <= index < len(self.monitors)
        typed = self.size_pick.currentText()
        self.size_pick.blockSignals(True)
        self.size_pick.clear()
        self.size_pick.addItems(window_sizes(*self.monitors[index][:2]) if connected
                                else [f"{w}x{h}" for w, h in WINDOW_SIZES])
        self.size_pick.setEditText(typed)
        self.size_pick.blockSignals(False)

    def _screen(self) -> dict[str, Any]:
        """:raises ValueError: a fixation, a measurement or a DBP_MEG number half typed, named
        in the message."""
        geometry = self._geometry()
        return {"screen": {"size": self.size_pick.currentText().strip(),
                           "is_fullscreen": self.switches["is_fullscreen"].isChecked(),
                           "monitor": self.monitor_pick.currentData(),
                           "has_vsync": self.switches["has_vsync"].isChecked(),
                           **({"geometry": geometry} if len(geometry) == len(_GEOMETRY_FIELDS)
                              else {})},
                "has_audio": self.switches["has_audio"].isChecked(),
                "data_root": self.data_root.text().strip(), **self._fixation_seconds(),
                **({"dbp_meg": dbp_meg} if (dbp_meg := self.dbp_meg_form.get()) else {})}

    def _screen_problems(self) -> list[str]:
        missing = [label for key, (label, _tip) in _GEOMETRY_FIELDS.items()
                   if not self.geometry_fields[key].text().strip()]
        if missing:
            return [f"fill in {', '.join(missing)}"]
        try:
            return rig_file.problems(self._screen())
        except ValueError as exc:
            return [str(exc)]

    # -- step 3: response devices -------------------------------------------------

    def _responses_page(self, values: dict) -> QtWidgets.QWidget:
        page, layout = self._page()
        self.controller_text = QtWidgets.QLabel()
        self.controller_text.setWordWrap(True)
        self.calibrate = ui.button("Calibrate controller...", self._calibrate)
        self.calibrate.setToolTip("Open neuroimagym gamepad on the controller plugged in: measure "
                                  "each stick axis and check every control, and "
                                  "see what it sends.")
        look = ui.button("Look again", self._look_for_controller)
        look.setToolTip("Look again for a controller plugged in, and its calibration.")
        layout.addWidget(ui.group("Controller plugged in", self._column(
            self.controller_text, ui.row(self.calibrate, look))))
        layout.addWidget(self._inputs_box(values.get("inputs", rig_file.DEFAULTS["inputs"])))
        layout.addWidget(self._response_keys_box(values.get("response_keys", {})))
        layout.addStretch(1)
        return page

    def _inputs_box(self, given: Any) -> QtWidgets.QGroupBox:
        """One checkbox per kind of input device a rig can list; the keyboard always ticked,
        since every rig has it."""
        box = QtWidgets.QGroupBox("Input devices")
        column = QtWidgets.QVBoxLayout(box)
        given = given if isinstance(given, list) else []
        self.input_boxes: dict[str, QtWidgets.QCheckBox] = {}
        for name, cls in INPUT_DEVICE_CLASSES_BY_NAME.items():
            check = QtWidgets.QCheckBox(f"{name}: {(cls.__doc__ or '').splitlines()[0]}")
            check.setChecked(name in given or name == Keyboard.name)
            check.setEnabled(name != Keyboard.name)
            check.toggled.connect(lambda _on: self._check())
            self.input_boxes[name] = check
            column.addWidget(check)
        return box

    @staticmethod
    def _column(*parts: Any) -> QtWidgets.QWidget:
        box = QtWidgets.QWidget()
        column = QtWidgets.QVBoxLayout(box)
        column.setContentsMargins(0, 0, 0, 0)
        for part in parts:
            if isinstance(part, QtWidgets.QLayout):
                column.addLayout(part)
            else:
                column.addWidget(part)
        return box

    def _look_for_controller(self) -> None:
        self.controller_text.setText("Looking for a controller...")
        QtWidgets.QApplication.processEvents()
        self.controller = controller_status()
        self.controller_text.setText(_controller_line(self.controller))
        self._check()

    def _calibrate(self) -> None:
        """Run neuroimagym gamepad in its own window, on this rig's input devices; then look
        again, so the new calibration shows here."""
        command = [sys.executable, "-m", "humans.standalone.gamepad_calibration"]
        if os.path.isfile(self.path) and self.saved is not None:
            command += ["--rig", self.path]
        with self._set_aside():
            subprocess.run(command, check=False)
        self._look_for_controller()

    def _response_keys_box(self, given: Any) -> QtWidgets.QGroupBox:
        box = QtWidgets.QGroupBox("Response keys: a button box that types keys by itself")
        layout = QtWidgets.QVBoxLayout(box)
        hint = QtWidgets.QLabel("Press each button of the box: its key is added. Then say what "
                                "it is (e.g. index finger); the rig measurement shows it "
                                "when asking for that button. The games you play on this rig must use these "
                                "keys.")
        hint.setObjectName("hint")
        hint.setWordWrap(True)
        layout.addWidget(hint)
        self.response_keys = QtWidgets.QTableWidget(0, 2)
        self.response_keys.setHorizontalHeaderLabels(["key it types", "what it is"])
        self.response_keys.horizontalHeader().setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.response_keys.verticalHeader().hide()
        for key, label in (given.items() if isinstance(given, dict) else ()):
            self._add_response_key(str(key), str(label))
        self.response_keys.itemChanged.connect(lambda _item: self._check())
        add = ui.button("Press a button...", self._capture_response_key)
        add.setToolTip("Press a button of the box: the key it types is added to the list.")
        remove = ui.button("Remove", self._remove_response_key)
        remove.setToolTip("Remove the selected key.")
        self.response_keys.setMaximumHeight(130)
        layout.addWidget(self.response_keys)
        layout.addLayout(ui.row(add, remove))
        return box

    def _add_response_key(self, key: str, label: str = "") -> None:
        row = self.response_keys.rowCount()
        self.response_keys.insertRow(row)
        item = QtWidgets.QTableWidgetItem(key)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.response_keys.setItem(row, 0, item)
        self.response_keys.setItem(row, 1, QtWidgets.QTableWidgetItem(label))

    def _remove_response_key(self) -> None:
        if self.response_keys.currentRow() >= 0:
            self.response_keys.removeRow(self.response_keys.currentRow())
            self._check()

    def _capture_response_key(self) -> None:
        dialog = ui.KeyCapture(self)
        dialog.exec()
        if dialog.name is not None:
            if dialog.name in self._response_keys():
                self.problems.setText(f"{dialog.name} is in the list already")
                return
            self._add_response_key(dialog.name)
            self.response_keys.setCurrentCell(self.response_keys.rowCount() - 1, 1)
            self.response_keys.editItem(self.response_keys.item(self.response_keys.rowCount()
                                                                - 1, 1))
            self._check()
        elif dialog.refused is not None:
            self.problems.setText(f"{dialog.refused!r} is not a key the games can read")

    def _response_keys(self) -> dict[str, str]:
        out = {}
        for row in range(self.response_keys.rowCount()):
            key, label = (self.response_keys.item(row, c) for c in (0, 1))
            if key is not None and key.text().strip():
                out[key.text().strip().upper()] = label.text().strip() if label else ""
        return out

    def _responses(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "inputs": [n for n, b in self.input_boxes.items() if b.isChecked()]}
        if self._response_keys():
            out["response_keys"] = self._response_keys()
        return out

    def _responses_problems(self) -> list[str]:
        unnamed = [k for k, v in self._response_keys().items() if not v]
        return ([f"say what response key {', '.join(unnamed)} is"] if unnamed else []) \
            + rig_file.problems(self._responses())

    # -- step 4: triggers -----------------------------------------------------------

    def _triggers_page(self, section: Any) -> QtWidgets.QWidget:
        page, layout = self._page()
        self.preset = QtWidgets.QComboBox()
        self.preset.addItems(list(rig_file.TRIGGER_PRESETS))
        self.preset.setPlaceholderText("choose your setup...")
        self.preset.setCurrentIndex(-1)
        self.preset.setMinimumWidth(360)
        apply = ui.button("Apply", self._apply_preset)
        apply.setToolTip("Fill the fields below for this setup; then adjust them to yours.")
        layout.addLayout(ui.row(QtWidgets.QLabel("preset"), self.preset, apply))
        self.sync_form = ui.Form(SYNC_FIELDS)
        self.code_form = ui.Form(CODE_FIELDS)
        self.trigger_form = ui.Form(TRIGGER_FIELDS)
        self.trigger_form.set_choices("port", _trigger_ports())
        layout.addWidget(ui.group("Start of a run", self.sync_form))
        layout.addWidget(ui.group("Codes sent to the recording", self.trigger_form))
        self.code_box = ui.group("Code values", self.code_form)
        layout.addWidget(self.code_box)
        section = dict(section) if isinstance(section, dict) else {}
        codes = {**asdict(Codes()), **section.pop("codes", {})}
        self.input_code_box = self._input_codes_box(codes.pop("inputs"))
        layout.addWidget(self.input_code_box)
        self.test_button = ui.button("Test: send the run start code", self._test_triggers)
        self.test_button.setToolTip("Open the trigger line as a run would and send the run start "
                                    "code once: check that your recording shows it.")
        layout.addLayout(ui.row(self.test_button))
        self.trigger_text = QtWidgets.QLabel()
        self.trigger_text.setObjectName("report")
        self.trigger_text.setWordWrap(True)
        self.trigger_text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.trigger_text)
        layout.addStretch(1)
        self._set_sync(section.pop("sync", {}), codes["scanner_start"])
        self.code_form.set(codes)
        self.trigger_form.set({**trigger_defaults(), **section})
        return page

    def _input_codes_box(self, given: Any) -> QtWidgets.QGroupBox:
        box = QtWidgets.QGroupBox("Response buttons marked in the recording, one bit each")
        layout = QtWidgets.QVBoxLayout(box)
        hint = QtWidgets.QLabel("With frame codes off, each button below holds its own bit of "
                                "the line for as long as it is pressed. A bit is 0 to 7, and "
                                "none may be a code value's above.")
        hint.setObjectName("hint")
        hint.setWordWrap(True)
        layout.addWidget(hint)
        self.input_codes = QtWidgets.QTableWidget(0, 2)
        self.input_codes.setHorizontalHeaderLabels(["button", "bit"])
        self.input_codes.horizontalHeader().setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.input_codes.verticalHeader().hide()
        self.input_codes.setMaximumHeight(160)
        for control, code in (given.items() if isinstance(given, dict) else ()):
            self._add_input_code(str(control), int(code).bit_length() - 1)
        add = ui.button("Add a button", self._add_input_code_row)
        add.setToolTip("Add a row: choose the button, then its bit.")
        remove = ui.button("Remove", self._remove_input_code)
        remove.setToolTip("Remove the selected button.")
        layout.addWidget(self.input_codes)
        layout.addLayout(ui.row(add, remove))
        return box

    def _add_input_code(self, control: str | None = None, bit: int | None = None) -> None:
        """A row: the button, among the participant's controls of the rig's devices, and its bit."""
        checked = [n for n, b in self.input_boxes.items() if b.isChecked()]
        controls = QtWidgets.QComboBox()
        participant_controls = controls_of_input_devices(checked) - EXPERIMENTER_KEYS
        controls.addItems(sorted(participant_controls | {control or ""} - {""}))
        if control is not None:
            controls.setCurrentText(control)
        used = {self.input_codes.cellWidget(r, 1).value()
                for r in range(self.input_codes.rowCount())}
        spin = QtWidgets.QSpinBox()
        spin.setRange(0, 7)
        spin.setValue(bit if bit is not None else min(set(range(8)) - used, default=0))
        row = self.input_codes.rowCount()
        self.input_codes.insertRow(row)
        self.input_codes.setCellWidget(row, 0, controls)
        self.input_codes.setCellWidget(row, 1, spin)
        controls.currentTextChanged.connect(lambda _text: self._triggers_edited())
        spin.valueChanged.connect(lambda _value: self._triggers_edited())

    def _add_input_code_row(self) -> None:
        self._add_input_code()
        self._triggers_edited()

    def _remove_input_code(self) -> None:
        if self.input_codes.currentRow() >= 0:
            self.input_codes.removeRow(self.input_codes.currentRow())
            self._triggers_edited()

    def _input_code_values(self) -> dict[str, int]:
        """Each button of the table and its code, the bit as a value."""
        return {self.input_codes.cellWidget(r, 0).currentText():
                1 << self.input_codes.cellWidget(r, 1).value()
                for r in range(self.input_codes.rowCount())}

    def _apply_preset(self) -> None:
        if self.preset.currentIndex() < 0:
            return
        section = copy.deepcopy(rig_file.TRIGGER_PRESETS[self.preset.currentText()])
        start = self.sync_form.get().get("scanner_start", Codes().scanner_start)  # a preset keeps it
        self._set_sync(section.pop("sync"), start)
        self.trigger_form.set({**trigger_defaults(), **section})
        self._triggers_edited()

    def _set_sync(self, sync: dict, start: int) -> None:
        self.sync_form.set({**asdict(SyncSettings()), **sync, "scanner_start": start})

    def _triggers_edited(self) -> None:
        self.has_triggers = True
        self._check()

    def _triggers(self) -> dict:
        """:raises ValueError: a number half typed, named in the message."""
        return triggers_section(self.sync_form.get(), self.trigger_form.get(),
                                self.code_form.get(), self._input_code_values())

    def _triggers_problems(self) -> list[str]:
        if not self.has_triggers:
            return [_NO_TRIGGERS]
        try:
            return rig_file.trigger_problems(self._triggers())
        except ValueError as exc:
            return [str(exc)]

    def _trigger_report(self) -> str:
        if not self.has_triggers:
            return "No triggers chosen yet."
        try:
            section = self._triggers()
        except ValueError as exc:
            return str(exc)
        problems = rig_file.trigger_problems(section)
        return "\n".join(problems) if problems else describe_triggers(section)

    def _test_triggers(self) -> None:
        """Open the trigger line exactly as a run would and send one run start code."""
        try:
            triggers = Triggers.from_dict(self._triggers())
        except (TriggerError, ValueError, TypeError) as exc:
            self.trigger_text.setText(f"The test failed: {exc}")
            return
        value = triggers.lifecycle("task_start")
        triggers.close()
        self.trigger_text.setText(f"Sent {value} on {triggers.active}: check that your "
                                  "recording shows one code.")

    # -- step 5: rig measurement equipment ------------------------------------------------

    def _measurement_page(self, section: Any, patch: Any, eyelink: Any) -> QtWidgets.QWidget:
        page, layout = self._page()
        self.measurement_form = ui.Form(RIG_MEASUREMENT_FIELDS)
        self.measurement_form.set_choices("input_device", _sound_inputs())
        given = section if isinstance(section, dict) else {}
        self.measurement_form.set({**rig_file.RIG_MEASUREMENT_DEFAULTS, **given})
        self.measurement_form.changed.connect(self._check)
        layout.addWidget(ui.group("This rig's equipment", self.measurement_form))
        self.patch_form = ui.Form(PHOTODIODE_PATCH_FIELDS)
        self.patch_form.set({**rig_file.PHOTODIODE_PATCH_DEFAULTS,
                             **(patch if isinstance(patch, dict) else {})})
        self.patch_form.changed.connect(self._check)
        self.patch_box = ui.group("The square under the photodiode, in every run",
                                  self.patch_form)
        layout.addWidget(self.patch_box)
        self.eyelink_form = ui.Form(EYELINK_FIELDS)
        self.eyelink_form.set(eyelink if isinstance(eyelink, dict) else {})
        self.eyelink_form.changed.connect(self._check)
        layout.addWidget(ui.group("EyeLink eye tracker: read by the eye-tracking programs, not "
                                  "by neuroimagym play", self.eyelink_form))
        self.plan = QtWidgets.QLabel()
        self.plan.setObjectName("report")
        self.plan.setWordWrap(True)
        layout.addWidget(ui.group("What a rig measurement will test on this rig", self.plan))
        layout.addStretch(1)
        return page

    def _rig_measurement(self) -> dict:
        """The equipment form as the file's ``"rig_measurement"``: what differs from the defaults.

        :raises ValueError: a number half typed, named in the message.
        """
        values = self.measurement_form.get()
        return {k: v for k, v in values.items() if v != rig_file.RIG_MEASUREMENT_DEFAULTS.get(k)}

    def _photodiode_patch(self) -> dict | None:
        """The square form as the file's ``"photodiode_patch"``; ``None`` for a rig whose
        photodiode is not read.

        :raises ValueError: a number half typed, named in the message.
        """
        if self._value(self.measurement_form, "photodiode") == "none":
            return None
        return self.patch_form.get()

    def _eyelink(self) -> dict | None:
        """The EyeLink form as the file's ``"eyelink"``; ``None`` when blank."""
        return self.eyelink_form.get() or None

    def _measurement_problems(self) -> list[str]:
        try:
            return rig_file.problems({"rig_measurement": self._rig_measurement(),
                                      "photodiode_patch": self._photodiode_patch(),
                                      "eyelink": self._eyelink()})
        except ValueError as exc:
            return [str(exc)]

    # -- step 6: save and check -----------------------------------------------------

    def _save_page(self) -> QtWidgets.QWidget:
        page, layout = self._page()
        self.summary = QtWidgets.QLabel()
        self.summary.setObjectName("report")
        self.summary.setWordWrap(True)
        self.summary.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        where = QtWidgets.QLabel(f"Rig file: {self.path}")
        where.setObjectName("hint")
        where.setWordWrap(True)
        layout.addWidget(where)
        layout.addWidget(ui.group("Every run on this rig", self.summary))
        self.save = ui.button("Save", self._save)
        self.save.setObjectName("run")
        self.save.setToolTip(f"Write the rig file {self.path}.")
        self.save_state = QtWidgets.QLabel()
        self.save_state.setObjectName("hint")
        self.save_state.setWordWrap(True)
        row = QtWidgets.QHBoxLayout()
        row.addWidget(self.save)
        row.addWidget(self.save_state, 1)
        layout.addLayout(row)
        self.short_measurement = ui.button("Run the short rig measurement",
                                           lambda: self._run_measurement(False))
        self.long_measurement = ui.button("Run the long rig measurement",
                                          lambda: self._run_measurement(True))
        self.short_measurement.setToolTip(
            "Under a minute: before each session, to see the rig is as "
                                    "it was measured. Have the participant's device at hand.")
        self.long_measurement.setToolTip(
            "About 25 minutes: measures this rig. Run it once when the "
                                   "rig is set up, and again after any change.")
        layout.addWidget(ui.group("Rig measurement", self._measurement_buttons()))
        layout.addStretch(1)
        return page

    def _measurement_buttons(self) -> QtWidgets.QWidget:
        box = QtWidgets.QWidget()
        column = QtWidgets.QVBoxLayout(box)
        hint = QtWidgets.QLabel("The rig measurement opens a window of its own and files a report. "
                                "Place the photodiode and the microphone first, if this rig "
                                "has them; the measurement asks for each response button in turn.")
        hint.setObjectName("hint")
        hint.setWordWrap(True)
        column.addWidget(hint)
        column.addLayout(ui.row(self.short_measurement, self.long_measurement))
        return box

    def _all_problems(self) -> list[str]:
        out = []
        for problems in self._step_problems[:-1]:
            out += problems()
        return out

    def _refresh_saved(self) -> None:
        """Save is on when the file is complete and differs from what is on disk; the rig
        rig measurements only when what is shown is what is saved."""
        complete = not self._all_problems()
        try:
            current = self.rig if complete else None
        except ValueError:
            current = None
        on_disk = current is not None and current == self.saved
        self.save.setEnabled(complete and not on_disk)
        for button in (self.short_measurement, self.long_measurement):
            button.setEnabled(on_disk)
        self.save_state.setText(
            "Complete every step to save." if not complete else
            f"Saved in {self.path}." if on_disk else
            "Not saved yet: Save before running a rig measurement." if self.saved is None else
            "Changed since it was saved: Save again before running a rig measurement.")

    def _save(self) -> None:
        if self._all_problems():
            return
        rig = self.rig
        try:
            rig_file.save(rig, self.path)
        except OSError as exc:
            QtWidgets.QMessageBox.critical(self, "neuroimagym rig", f"Could not save: {exc}")
            return
        self.saved = rig
        self._refresh_saved()

    def _run_measurement(self, is_long: bool) -> None:
        """Ask which measurements to take, then take them on the saved file in their own
        window; say how it went."""
        measurement_names = pick_measurements(rig_file.RigConfig.open(self.path), is_long)
        if measurement_names is None:
            return
        with self._set_aside():
            outcome = run_rig_measurement(self.path, is_long, measurement_names)
        QtWidgets.QMessageBox.information(self, "Rig measurement", outcome)

    @contextmanager
    def _set_aside(self) -> Iterator[None]:
        """Minimise the window while another program has the screen, then bring it back.

        Hiding it instead would end the dialog's ``exec()``: the window would come back with
        nothing behind it, and its caller would go on as if it had been closed.
        """
        self.showMinimized()
        try:
            yield
        finally:
            self.showNormal()
            self.raise_()
            self.activateWindow()

    # -- the file --------------------------------------------------------------

    @property
    def rig(self) -> dict[str, Any]:
        """The rig file the steps say.

        :raises ValueError: a number half typed, named in the message.
        """
        out = {**self._about(), **self._screen(), **self._responses()}
        if self.has_triggers:
            out["triggers"] = self._triggers()
        equipment = self._rig_measurement()
        if equipment:
            out["rig_measurement"] = equipment
        patch = self._photodiode_patch()
        if patch is not None:
            out["photodiode_patch"] = patch
        eyelink = self._eyelink()
        if eyelink is not None:
            out["eyelink"] = eyelink
        return {**out, **self._kept}

    def accept(self) -> None:
        """Enter on a field does not close the window: Close does."""

    def reject(self) -> None:
        """Close, after asking when there are changes not saved."""
        if self._current() != (self.saved if self.saved is not None else self._opened):
            answer = QtWidgets.QMessageBox.question(
                self, "neuroimagym rig", "Close without saving your changes to the rig file?")
            if answer != QtWidgets.QMessageBox.StandardButton.Yes:
                return
        super().reject()


def fill_rig(values: dict, path: str, need_triggers: bool = False) -> dict[str, Any] | None:
    """The rig window on ``path``, started from ``values``; it saves the file itself.

    :param values: what is known so far (an invalid file's content, or nothing).
    :param path: the rig file.
    :param need_triggers: start on the Triggers step.
    :return: the rig as last saved, or ``None`` if the window was closed without saving.
    """
    ui.app()
    window = _RigWindow(values, path, need_triggers)
    window.exec()
    return window.saved


_CHOOSER_INTRO = (
    "Pick the rig you are about to use or set up, or make a new one. A rig is one setup: the "
    "participant's screen, response device and sound, the trigger line, and the folder the "
    "data is saved in. Every run names the rig it is played on.")


class _RigChooser(QtWidgets.QDialog):
    """Which rig file to open: the repo's, one elsewhere, or a new one; what each settles."""

    def __init__(self) -> None:
        super().__init__()
        #: the rig file to open: the one picked, or a new one (not on disk until its Save)
        self.chosen = ""
        self.setWindowTitle("neuroimagym rig: pick a rig")
        self.setMinimumWidth(680)
        layout = QtWidgets.QVBoxLayout(self)
        intro = QtWidgets.QLabel(_CHOOSER_INTRO)
        intro.setWordWrap(True)
        layout.addWidget(intro)
        self.pick = RigPick()
        self.pick.changed.connect(lambda _path: self._refresh())
        layout.addLayout(ui.row(QtWidgets.QLabel("rig file"), self.pick, stretch=False))
        self.summary = QtWidgets.QLabel()
        self.summary.setObjectName("report")
        self.summary.setWordWrap(True)
        layout.addWidget(ui.group("Every run on this rig", self.summary))
        self.open_button = ui.button("Open", self._open)
        self.open_button.setObjectName("run")
        self.open_button.setToolTip("Go through this rig's settings, change them, and run its "
                                    "rig measurements.")
        new = ui.button("New rig...", self._new)
        new.setToolTip("Make a rig file for a setup that has none yet.")
        layout.addLayout(ui.row(new, ui.button("Close", self.reject), self.open_button))
        self._refresh()

    def _refresh(self) -> None:
        path = self.pick.path()
        self.summary.setText(rig_summary(path))
        self.open_button.setEnabled(bool(path) and os.path.isfile(path))

    def _open(self) -> None:
        self.chosen = self.pick.path()
        self.accept()

    def _new(self) -> None:
        path = ask_new_rig(self)
        if path is not None:
            self.chosen = path
            self.accept()


def ask_new_rig(parent: QtWidgets.QWidget) -> str | None:
    """Ask the team and the rig's name of a new rig file; ``None`` if cancelled.

    :return: ``configs/<team>/rigs/<rig>.json``, which does not exist yet.
    """
    dialog = QtWidgets.QDialog(parent)
    dialog.setWindowTitle("New rig")
    layout = QtWidgets.QVBoxLayout(dialog)
    intro = QtWidgets.QLabel("The new rig file is saved as configs/<team>/rigs/<rig>.json in "
                             "this repository; commit it, so the other teams see it. The team "
                             "is your PI's initials; name the rig after its place and setup "
                             "(mgh-prisma, mit-desk). Both appear in every run's data and "
                             "every rig measurement report.")
    intro.setWordWrap(True)
    layout.addWidget(intro)
    form = QtWidgets.QFormLayout()
    site, rig = QtWidgets.QLineEdit(), QtWidgets.QLineEdit()
    site.setPlaceholderText(f"e.g. {rig_file.EXAMPLES['site']} (letters, digits, _ and -)")
    rig.setPlaceholderText(f"e.g. {rig_file.EXAMPLES['rig']} (letters, digits, _ and -)")
    teams = sorted(p.parent.name for p in rig_file.CONFIGS.glob(f"*/{rig_file.RIGS_DIRNAME}")
                   if p.parent.name != "examples")
    if teams:
        site.setText(teams[0] if len(teams) == 1 else "")
        site.setToolTip("Teams with rigs already: " + ", ".join(teams))
    form.addRow("team", site)
    form.addRow("rig", rig)
    layout.addLayout(form)
    problem = QtWidgets.QLabel()
    layout.addWidget(problem)
    buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Ok
                                         | QtWidgets.QDialogButtonBox.StandardButton.Cancel)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)

    def path() -> str:
        return os.path.relpath(rig_file.CONFIGS / site.text().strip() / rig_file.RIGS_DIRNAME
                               / f"{rig.text().strip()}.json")

    def check() -> None:
        names = (site.text().strip(), rig.text().strip())
        why = ("" if not all(names) else
               "use letters, digits, _ and - only" if not all(rig_file.LABEL.fullmatch(n)
                                                              for n in names)
               else f"{path()} exists already: pick it instead" if os.path.exists(path()) else "")
        problem.setText(why or (f"Will make {path()}" if all(names) else ""))
        problem.setStyleSheet("color: #c0392b" if why else "color: gray")
        buttons.button(QtWidgets.QDialogButtonBox.StandardButton.Ok).setEnabled(
            all(names) and not why)

    site.textChanged.connect(check)
    rig.textChanged.connect(check)
    check()
    if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
        return None
    return path()


def edit_rigs(rig_path: str | None) -> None:
    """Go through the rig file at ``rig_path``; without one, pick a rig file (or make one), as
    many times as the experimenter likes.

    :param rig_path: the rig file, made when missing; ``None`` to pick one in a window.
    """
    if rig_path:
        _edit(rig_path)
        return
    ui.app()
    chooser = _RigChooser()
    while chooser.exec() == QtWidgets.QDialog.DialogCode.Accepted:
        _edit(chooser.chosen)
        if os.path.isfile(chooser.chosen):  # a new rig saved: picked, so the summary shows it
            chooser.pick.set_path(chooser.chosen)
        chooser._refresh()


def _edit(path: str) -> None:
    """The rig window on ``path``; says on the console what became of the file."""
    if fill_rig(rig_file.draft(path), path) is None:
        print(f"neuroimagym rig: {path} not saved", file=sys.stderr)
        return
    print(f"saved: {path} ({time.strftime('%H:%M')})")
