"""The rig config: how one rig plays every run, whatever its curriculum.

A **rig** is one setup a run is played on -- a monitor, a scanner, a response
device, a trigger line -- and a team can have several. Each has its own rig
file, kept in the repo as ``configs/<team>/rigs/<rig>.json`` (the examples in
``configs/examples/rigs/``), so every team's rigs are reviewed with the code. A
curriculum says what is played and plays the same on every rig; the rig file
says how this rig plays it, and every run played on the rig reads it.

A run names its rig file (:meth:`RigConfig.open`) as it names its curriculum;
there is no default, since which window, controller and data folder a session
gets is not something to guess.

Every key is optional, :data:`DEFAULTS` where left out; the screen's ``"geometry"`` has no
default, and a rig file without one says nothing of its screen's size in degrees. A
rig's ``site`` and ``rig`` are the team's folder (:func:`site_of`) and the
file's name; written in the file they must say the same. It may describe the
rig for people -- :data:`FIELDS`, notes nothing plays from, filed with every
run -- and say how its runs are played (:data:`DEFAULTS` when left out), under the field
names of :class:`RigConfig` and :class:`ScreenConfig`, so the file and the code
say the same thing:

- ``"screen"``: ``{"size": "1024x768", "is_fullscreen": true, "monitor": 0,
  "has_vsync": true, "geometry": {...}}``, the monitor by index (0: the first); fullscreen
  scales ``size`` to the monitor, aspect kept, at the monitor's own resolution; a window of
  ``size`` only when ``is_fullscreen`` is ``false``;
  ``"geometry"`` (:class:`ScreenGeometry`) is the image's size on the screen
  and the participant's eye's distance to it, ``{"width_cm": 70.8, "height_cm": 39.8,
  "distance_cm": 120}``;
- ``"inputs"``: the rig's input devices, always the keyboard among them (the experimenter's
  keys are typed on it), by the names of :data:`humans.inputs.INPUT_DEVICE_CLASSES_BY_NAME`
  (``["keyboard", "current_designs_gamepad3"]``); each controller must be plugged in when a
  run starts;
- ``"response_keys"``: the keys a response device types by itself (a button
  box, a fORP in a key mode), each with what it stands for, ``{"1": "index
  finger", ...}``;
- ``"has_audio"``: play game audio; ``false`` mutes every block;
- ``"data_root"``: where the BIDS tree goes, ``<root>/sub-XX/ses-NNN/beh/<run>/``;
- ``"start_fixation"``, ``"end_fixation"``: seconds of fixation cross every run
  opens on after the trigger and closes on, the modality's baseline (fMRI: 10
  each, for the haemodynamic lag); left out, the run shows none;
- ``"triggers"``: the scanner's start sync and the trigger codes, over which
  line (:class:`~humans.sync.triggers.TriggerSettings`); left out, the run waits
  for ``=`` and sends no codes, and the settings mark it (``defaulted``);
- ``"photodiode_patch"``: the square under the rig's photodiode, ``{"corner": "br",
  "size_px": 120}`` (:class:`~humans.outputs.display.PhotodiodePatch`), painted in every run
  and flashed by the rig measurement; left out, the rig has no photodiode at the screen;
- ``"eyelink"``: the rig's EyeLink eye tracker, ``{"host_ip": "100.1.1.1"}``, the address of
  its Host PC (:class:`EyelinkConfig`), for the eye-tracking programs; no run here reads it;
- ``"dbp_meg"``: settings of the rig that only the DBP_MEG programs read, in their names and
  units (:class:`DbpMegConfig`); no run here reads them, and a key left out is the programs'
  own default;
- ``"rig_measurement"``: the equipment the rig's timing is measured with
  (:class:`RigMeasurementConfig`): how the photodiode is read, a microphone, the recording's
  rate, more frame rates.

**Controls and response keys**, never mixed. A curriculum's **controls** (a game
phase's ``"controls"``) are control names of the rig's input devices
(:mod:`humans.inputs`), mapped to the game's actions. A rig's **response
keys** are keyboard keys a device types itself; a curriculum binds them like
any key.

What was measured on the rig is kept beside its file (:func:`measured_latency_files`).
"""

from __future__ import annotations

import glob
import ipaddress
import json
import math
import os
import re
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

from ..inputs import (EXPERIMENTER_KEYS, INPUT_DEVICE_CLASSES_BY_NAME, Keyboard,
                      controls_of_input_devices)
from ..outputs.display import PHOTODIODE_CORNERS, PhotodiodePatch
from ..sync.triggers import TriggerError, TriggerSettings

MODALITIES = ("fmri", "meg", "eeg", "behav")
#: The modalities that record the brain: their runs need a fixation baseline at each end.
NEUROIMAGING = ("fmri", "meg", "eeg")
#: What the rig is, for people: notes nothing plays from, each optional, filed with
#: every run (``site`` and ``rig`` are the file's place).
FIELDS = {
    "site": "the team, the folder its rigs are in (configs/<team>/rigs/): letters, digits, "
            "_ and -",
    "rig": "this rig of the team, the rig file's name, its place included (mgh-prisma): "
           "letters, digits, _ and -",
    "pi": "the PI's initials, in capitals (Momchil Tomov: MT)",
    "modality": f"one of {', '.join(MODALITIES)}",
    "monitor": "monitor or projector, make and model, and its settings that matter",
    "photodiode": "photodiode make/model and where it is plugged in",
    "audio_path": "from the sound card to the ear: amplifier, tubes, headphones",
    "trigger_hardware": "trigger box / port / scanner interface",
    "notes": "anything else (may be empty)",
}
#: What each of :data:`FIELDS` looks like, for the form's placeholders.
EXAMPLES = {
    "site": "BC", "rig": "mgh-prisma", "pi": "MT", "modality": "fmri",
    "monitor": "BOLDscreen 32 LCD, 120 Hz, 1920x1080",
    "photodiode": "BioSemi photodiode on sound card input 0",
    "audio_path": "RME Babyface -> Sensimetrics S14 insert earphones",
    "trigger_hardware": "fORP 932 USB, '=' at each volume",
}
#: How a run is played where the rig file says nothing: fullscreen, as a session needs
#: (a window only when asked for), the keyboard alone, the audio on, no fixation at
#: either end.
DEFAULTS: dict[str, Any] = {
    "screen": {"size": "1024x768", "is_fullscreen": True, "monitor": 0, "has_vsync": True},
    "inputs": ["keyboard"], "has_audio": True, "data_root": "data", "start_fixation": None,
    "end_fixation": None, "triggers": {}, "response_keys": {}, "photodiode_patch": None,
    "eyelink": None,
    "dbp_meg": {},
    "rig_measurement": {},
}
#: A rig file's ``"screen"`` ``"geometry"``, each in cm (:class:`ScreenGeometry`).
GEOMETRY_KEYS = ("width_cm", "height_cm", "distance_cm")
#: Keys refused with a pointer to ``"inputs"``, which says what they would mean.
_GONE = {"has_pad", "bindings"}
#: DBP_MEG's ``exclusive-fullscreen``: as it decides, a fullscreen of its own mode, or not.
DBP_MEG_EXCLUSIVE_FULLSCREEN = ("auto", "on", "off")
#: How the rig's photodiode can be read: not at all, on this PC's sound card
#: (input 0), or in the MEG/EEG recording (matched offline).
PHOTODIODE_READOUTS = ("none", "soundcard", "recording")
#: A rig file's ``"photodiode_patch"`` where it says nothing of a key.
PHOTODIODE_PATCH_DEFAULTS: dict[str, Any] = {"corner": "br", "size_px": 120}
#: A rig file's ``"rig_measurement"`` where it says nothing (:class:`RigMeasurementConfig`).
RIG_MEASUREMENT_DEFAULTS: dict[str, Any] = {
    "photodiode": "none", "input_device": None, "has_mic": False, "recording_hz": None,
    "frame_rates": [],
}
#: ``"rig_measurement"`` keys refused with a pointer to ``"photodiode_patch"``.
_RIG_MEASUREMENT_GONE = {"corner", "patch_px"}
#: Trigger presets the rig form offers. Each names ``sync.mode``
#: and ``backend`` outright: a section that leaves them out runs, but is
#: reported as NOT SET.
TRIGGER_PRESETS: dict[str, dict] = {
    "fMRI (wait for EQUALS, no codes)": {
        "sync": {"mode": "wait", "key": "EQUALS"}, "backend": "null"},
    # MEG and EEG alike: the stimulus PC starts the recording and marks it, over serial.
    "MEG (start from the trigger line, serial codes)": {
        "sync": {"mode": "send", "delay": 0.0}, "backend": "serial", "port": "/dev/ttyUSB0"},
    # A Mac has no parallel port: a USB DAQ's digital port wired to the trigger input instead.
    "MEG (start from the trigger line, USB-1208FS codes over HID)": {
        "sync": {"mode": "send", "delay": 0.0}, "backend": "hid", "hid_device": "mcc-1208fs",
        "port": "A"},
    "EEG (start from the trigger line, serial codes)": {
        "sync": {"mode": "send", "delay": 0.0}, "backend": "serial", "port": "/dev/ttyUSB0"},
    "Behavioural (no scanner)": {
        "sync": {"mode": "none"}, "backend": "null"},
}
#: Site and rig: values in the TSV, never in a file name, so BIDS's letters-and-digits
#: rule does not bind them; still no spaces, as rows are grouped by them when pooled.
LABEL = re.compile(r"[A-Za-z0-9_-]+")
_INITIALS = re.compile(r"[A-Z]{2,4}")
_SIZE = re.compile(r"([1-9]\d*)x([1-9]\d*)")
#: The repo's ``configs/``: a folder per team, each with its ``rigs/``, and the examples.
CONFIGS = Path(__file__).resolve().parents[2] / "configs"
#: The folder a team keeps its rig files in.
RIGS_DIRNAME = "rigs"
#: The folder beside a rig file that holds what was measured on the rig.
MEASURED_DIRNAME = "measured"


@dataclass(frozen=True, slots=True)
class RigMeasurementConfig:
    """The equipment the rig's timing is measured with: a rig file's ``"rig_measurement"``."""

    #: one of :data:`PHOTODIODE_READOUTS`; ``none``: the rig has no photodiode
    photodiode: str
    #: the sound-card input the diode (and microphone) are on: index or name; ``None``: default
    input_device: int | str | None
    #: a microphone at the ear on the sound card's input 1 times the sound as heard
    has_mic: bool
    #: the MEG/EEG recording's sampling rate: each frame code must last two samples there
    recording_hz: float | None
    #: frame rates this rig's games use, measured besides the usual ones
    frame_rates: tuple[float, ...]

    @classmethod
    def from_dict(cls, section: dict) -> RigMeasurementConfig:
        """Read a checked ``"rig_measurement"`` (:func:`problems`), defaults where it says
        nothing."""
        d = {**RIG_MEASUREMENT_DEFAULTS, **section}
        device = d["input_device"]
        if isinstance(device, str) and device.isdigit():
            device = int(device)
        return cls(photodiode=d["photodiode"], input_device=device, has_mic=d["has_mic"],
                   recording_hz=d["recording_hz"], frame_rates=tuple(d["frame_rates"]))

    def record(self) -> dict[str, Any]:
        """As a rig file writes it."""
        return {**asdict(self), "frame_rates": list(self.frame_rates)}


@dataclass(frozen=True, slots=True)
class EyelinkConfig:
    """The rig's EyeLink eye tracker: a rig file's ``"eyelink"``."""

    #: the IP address of the tracker's Host PC
    host_ip: str

    @classmethod
    def from_dict(cls, section: dict) -> EyelinkConfig:
        """Read a checked ``"eyelink"`` (:func:`problems`)."""
        return cls(host_ip=section["host_ip"])

    def record(self) -> dict[str, str]:
        """As a rig file writes it."""
        return asdict(self)


@dataclass(frozen=True, slots=True)
class DbpMegConfig:
    """What only the DBP_MEG programs read of the rig: a rig file's ``"dbp_meg"``.

    Each field is the program's flag of the same name (``center_shift_x`` is its
    ``center-shift-x``), in its units; ``None``, the program's own default.
    """

    #: one of :data:`DBP_MEG_EXCLUSIVE_FULLSCREEN`
    exclusive_fullscreen: str | None
    #: raise the programs' scheduling priority (their ``no-realtime`` is its opposite)
    is_realtime: bool | None
    #: the scheduling priority they ask for, 1 to 99
    realtime_priority: int | None
    #: everything drawn moved right (negative: left) and up (negative: down), in screen pixels
    center_shift_x: int | None
    center_shift_y: int | None
    #: everything drawn magnified about the centre of the screen, before the shift
    magnification: float | None

    @classmethod
    def from_dict(cls, section: dict) -> DbpMegConfig:
        """Read a checked ``"dbp_meg"`` (:func:`problems`); ``None`` where it says nothing."""
        return cls(**{name: section.get(name) for name in DBP_MEG_KEYS})

    def record(self) -> dict[str, Any]:
        """As a rig file writes it: only what it says."""
        return {name: value for name, value in asdict(self).items() if value is not None}


#: A rig file's ``"dbp_meg"`` keys (:class:`DbpMegConfig`).
DBP_MEG_KEYS = tuple(DbpMegConfig.__dataclass_fields__)


@dataclass(frozen=True, slots=True)
class ScreenGeometry:
    """The participant's view of the screen: a rig file's ``"screen"`` ``"geometry"``.

    What a degree of visual angle is on this screen follows from it. In a scanner, the
    distance is the eye's to the screen by the mirror.
    """

    #: the image on the screen, as a ruler measures it: a projector's projected image,
    #: a monitor's lit area.
    width_cm: float
    height_cm: float
    #: from the participant's eye to the screen.
    distance_cm: float

    @classmethod
    def from_dict(cls, geometry: dict) -> ScreenGeometry:
        """Read a checked ``"geometry"`` (:func:`problems`)."""
        return cls(**{k: float(geometry[k]) for k in GEOMETRY_KEYS})

    def record(self) -> dict[str, float]:
        """As a rig file writes it."""
        return {k: getattr(self, k) for k in GEOMETRY_KEYS}

    def cm_for_degrees(self, degrees: float) -> float:
        """How wide, in cm, something centred on the screen is that spans ``degrees``."""
        return 2 * self.distance_cm * math.tan(math.radians(degrees) / 2)

    def degrees_for_cm(self, cm: float) -> float:
        """How many degrees something ``cm`` wide spans, centred on the screen."""
        return math.degrees(2 * math.atan(cm / (2 * self.distance_cm)))

    def px_per_cm(self, resolution: tuple[int, int]) -> tuple[float, float]:
        """Pixels per cm across and down, on a screen showing ``resolution`` pixels."""
        return resolution[0] / self.width_cm, resolution[1] / self.height_cm

    def describe(self) -> str:
        """``70.8x39.8 cm at 120 cm (32.9x18.8 deg)``."""
        return (f"{self.width_cm:g}x{self.height_cm:g} cm at {self.distance_cm:g} cm "
                f"({self.degrees_for_cm(self.width_cm):.1f}x"
                f"{self.degrees_for_cm(self.height_cm):.1f} deg)")


def geometry_problem(geometry: Any) -> str | None:
    """What is wrong with a ``"screen"`` ``"geometry"``; ``None`` when nothing is."""
    if not isinstance(geometry, dict) or set(geometry) != set(GEOMETRY_KEYS):
        return (f'"screen": "geometry" must be {{{", ".join(map(repr, GEOMETRY_KEYS))}}}, '
                f"got {geometry!r}")
    bad = [k for k in GEOMETRY_KEYS if not _is_positive(geometry[k])]
    if bad:
        return f'"screen": "geometry": {", ".join(bad)} must be cm, more than 0'
    return None


@dataclass(frozen=True, slots=True)
class ScreenConfig:
    """The window a rig's runs are shown in: a rig file's ``"screen"``."""

    #: the window, ``(width, height)`` in pixels, when not fullscreen.
    size: tuple[int, int]
    is_fullscreen: bool
    #: which monitor the window opens on, by index.
    monitor: int
    #: lock flips to the monitor refresh.
    has_vsync: bool
    #: the image's size and the eye's distance to it; ``None`` when the file says none.
    geometry: ScreenGeometry | None

    @classmethod
    def from_dict(cls, screen: dict) -> ScreenConfig:
        """Read a checked ``"screen"`` (:func:`problems`), ``DEFAULTS["screen"]`` where it
        says nothing; ``size`` is written ``<width>x<height>``."""
        screen = {**DEFAULTS["screen"], **screen}
        width, height = (int(n) for n in _SIZE.fullmatch(screen["size"]).groups())
        return cls(size=(width, height), is_fullscreen=screen["is_fullscreen"],
                   monitor=screen["monitor"], has_vsync=screen["has_vsync"],
                   geometry=(ScreenGeometry.from_dict(screen["geometry"])
                             if "geometry" in screen else None))

    def record(self) -> dict[str, Any]:
        """As a rig file writes it."""
        return {"size": f"{self.size[0]}x{self.size[1]}", "is_fullscreen": self.is_fullscreen,
                "monitor": self.monitor, "has_vsync": self.has_vsync,
                **({"geometry": self.geometry.record()} if self.geometry else {})}


@dataclass(frozen=True, slots=True)
class RigConfig:
    """One rig file, checked: what the rig is, and how every run on it is played."""

    #: the rig file, as ``--rig`` named it.
    path: str
    #: what the rig is, :data:`FIELDS` as written.
    fields: dict[str, str]
    #: the window.
    screen: ScreenConfig
    #: the input devices, always the keyboard among them, by
    #: :data:`humans.inputs.INPUT_DEVICE_CLASSES_BY_NAME` name.
    inputs: tuple[str, ...]
    #: the keys a response device types itself -> what each stands for
    response_keys: dict[str, str]
    #: play game audio; ``False`` mutes every block and opens no output.
    has_audio: bool
    #: the BIDS tree's root.
    data_root: str
    #: seconds of fixation every run opens on after the trigger; ``None``: none.
    start_fixation: float | None
    #: seconds of fixation every run closes on; ``None``: none.
    end_fixation: float | None
    #: the scanner's start sync and the trigger codes, over which line.
    triggers: TriggerSettings
    #: the equipment the rig's timing is measured with.
    #: the square under the rig's photodiode; ``None``: no photodiode at the screen.
    photodiode_patch: PhotodiodePatch | None
    #: the rig's EyeLink; ``None``: the rig has none
    eyelink: EyelinkConfig | None
    #: what only the DBP_MEG programs read
    dbp_meg: DbpMegConfig
    rig_measurement: RigMeasurementConfig

    @classmethod
    def from_dict(cls, rig: dict, path: str) -> RigConfig:
        """Read a rig file's JSON, :data:`DEFAULTS` where it says nothing.

        :param rig: the file's JSON.
        :param path: the file; its folder and name are the rig's ``site`` and ``rig``,
            which a ``site`` or ``rig`` it writes must match.
        :raises ValueError: naming each field that is unknown or invalid, and how to fix it.
        """
        found = problems(rig)
        site, rig_name = site_of(path), Path(path).stem
        found += [f'"{k}" is {rig[k]!r}, but the file is {path}: the site is its team\'s '
                  f"folder, the rig its name" for k, own in (("site", site), ("rig", rig_name))
                  if rig.get(k, own) != own]
        if found:
            raise ValueError(f"{path}: " + "; ".join(found))
        settings = {**DEFAULTS, **rig}
        fields = {"site": site, "rig": rig_name,
                  **{k: rig[k] for k in FIELDS if k in rig and k not in ("site", "rig")}}
        return cls(path=path, fields=fields,
                   screen=ScreenConfig.from_dict(rig.get("screen", {})),
                   inputs=tuple(settings["inputs"]),
                   response_keys=dict(settings["response_keys"]),
                   has_audio=settings["has_audio"],
                   data_root=settings["data_root"],
                   start_fixation=settings["start_fixation"],
                   end_fixation=settings["end_fixation"],
                   triggers=TriggerSettings.from_dict(settings["triggers"]),
                   photodiode_patch=(PhotodiodePatch(**{**PHOTODIODE_PATCH_DEFAULTS,
                                                         **settings["photodiode_patch"]})
                                     if settings["photodiode_patch"] is not None else None),
                   eyelink=(EyelinkConfig.from_dict(settings["eyelink"])
                            if settings["eyelink"] is not None else None),
                   dbp_meg=DbpMegConfig.from_dict(settings["dbp_meg"]),
                   rig_measurement=RigMeasurementConfig.from_dict(settings["rig_measurement"]))

    @classmethod
    def open(cls, path: str) -> RigConfig:
        """The rig file at ``path``, checked.

        :raises ValueError: a file that is missing, not a JSON object, or that
            :meth:`from_dict` refuses.
        """
        if not os.path.isfile(path):
            raise ValueError(f"{path}: no such rig file")
        return cls.from_dict(load(path), path)

    @property
    def has_trigger_setup(self) -> bool:
        """Whether the file says how the run starts or where codes go (not both defaulted)."""
        return set(self.triggers.defaulted) != {"sync.mode", "backend"}

    def without_trigger_line(self) -> RigConfig:
        """This rig with no trigger line (``null`` backend), for measuring the rest of it when
        the line does not open. ``send`` becomes ``none``, since it needs a line; the file
        is untouched."""
        sync = self.triggers.sync
        if sync.mode == "send":
            sync = replace(sync, mode="none")
        return replace(self, triggers=replace(self.triggers, backend="null", sync=sync))

    def record(self) -> dict[str, Any]:
        """The rig file as the run played it, every default written out: the manifest's."""
        return {"path": self.path, **self.fields, "screen": self.screen.record(),
                "inputs": list(self.inputs), "response_keys": self.response_keys,
                "has_audio": self.has_audio, "data_root": self.data_root,
                "start_fixation": self.start_fixation, "end_fixation": self.end_fixation,
                "triggers": asdict(self.triggers),
                "photodiode_patch": (asdict(self.photodiode_patch)
                                     if self.photodiode_patch is not None else None),
                "eyelink": self.eyelink.record() if self.eyelink is not None else None,
                "dbp_meg": self.dbp_meg.record(),
                "rig_measurement": self.rig_measurement.record()}

    def status(self) -> str:
        """One line for the console: which file, and what it settles."""
        screen = self.screen
        window = (f"{screen.size[0]}x{screen.size[1]} "
                  f"{'fullscreen' if screen.is_fullscreen else 'window'}")
        fixations = "".join(f" | {s:g} s fixation at the {end}" for end, s in
                            (("start", self.start_fixation), ("end", self.end_fixation))
                            if s is not None)
        return (f"{self.path} | {window} on monitor {screen.monitor}, "
                f"{screen.geometry.describe() if screen.geometry else 'no geometry'}, vsync "
                f"{'on' if screen.has_vsync else 'off'} | inputs "
                f"{', '.join(self.inputs)}"
                f" | audio {'on' if self.has_audio else 'off'} | data in {self.data_root}"
                f"{fixations}"
                f" | triggers {self.triggers.sync.mode}, codes over {self.triggers.backend}")

    @property
    def fixation_warning(self) -> str | None:
        """What is odd about the fixations for the rig's modality: a brain recording with
        no baseline at an end; ``None`` when nothing is."""
        return fixation_warning(self.fields.get("modality"), self.start_fixation,
                                self.end_fixation)

    @property
    def measured_latency_files(self) -> list[str]:
        """What was measured on this rig, oldest first (:func:`measured_latency_files`)."""
        return measured_latency_files(self.path)

    @property
    def measured_latency_warning(self) -> str | None:
        """That nothing was ever measured on this rig; ``None`` once something was."""
        if self.measured_latency_files:
            return None
        return (f"{self.path} has no measured latencies beside it: when a frame's light and "
                "sound reach the participant on this rig is not known")

    @property
    def measured_latencies(self) -> MeasuredLatencies | None:
        """What the last rig measurement filed of when a frame reaches the participant
        (:func:`measured_latencies`); ``None`` when nothing was measured on this rig."""
        return measured_latencies(self.path)


def fixation_warning(modality: str | None, start: float | None,
                     end: float | None) -> str | None:
    """A neuroimaging rig whose runs have no fixation at one end, or both, in words.

    :return: the warning; ``None`` for another modality, or fixations at both ends.
    """
    if modality not in NEUROIMAGING:
        return None
    missing = [name for name, s in (("start_fixation", start), ("end_fixation", end)) if not s]
    if not missing:
        return None
    return (f"the rig's modality is {modality}, but it has no {' and no '.join(missing)}: its "
            "runs have no fixation baseline there (10 s each is usual for fMRI)")


@dataclass(frozen=True, slots=True)
class MeasuredLatencies:
    """When a frame reaches the participant on a rig, as its last rig measurement filed it
    beside the rig file (:func:`measured_latency_files`), in seconds from the flip: its light
    leaving the screen (the photodiode) and its sound going from the sound card to the ear
    (the microphone); ``None`` where that measurement did not measure it."""

    #: the file the values are read from
    path: str
    #: seconds from a flip to its light leaving the screen; ``None`` when not measured
    photon: float | None
    #: seconds from a sound leaving the sound card to its reaching the ear; ``None`` when not
    acoustic: float | None


def measured_latencies(rig_path: str) -> MeasuredLatencies | None:
    """The latencies the last rig measurement filed beside the rig file at ``rig_path``;
    ``None`` when nothing was measured on the rig.

    :raises ValueError: a file beside the rig that is not one the rig measurement writes.
    """
    files = measured_latency_files(rig_path)
    if not files:
        return None
    path = files[-1]
    try:
        with open(path) as f:
            latency = json.load(f)["latency"]
        return MeasuredLatencies(path=path, photon=_seconds(latency["flip_to_photon"]),
                                 acoustic=_seconds(latency["dac_to_ear"]))
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise ValueError(f"{path}: not a file the rig measurement writes ({e!r}); move it "
                         "away, or measure the rig again") from e


def _seconds(summary: dict | None) -> float | None:
    """An offset's summary as the rig measurement files it (``median_ms``, ...), in seconds;
    ``None`` for none."""
    return None if summary is None else summary["median_ms"] / 1000


def measured_latency_files(rig_path: str) -> list[str]:
    """What was measured on the rig file at ``rig_path``, in the order it was filed:
    ``<rig>-<n>.json`` in :data:`MEASURED_DIRNAME` beside it, by ``n``."""
    folder = os.path.join(os.path.dirname(rig_path), MEASURED_DIRNAME)
    rig = Path(rig_path).stem
    numbered = {}
    for path in Path(folder).glob(f"{glob.escape(rig)}-*.json"):
        n = re.fullmatch(rf"{re.escape(rig)}-(\d+)\.json", path.name)
        if n:
            numbered[int(n[1])] = str(path)
    return [numbered[n] for n in sorted(numbered)]


def next_measured_latency_file(rig_path: str) -> str:
    """Where the next measurement of the rig file at ``rig_path`` is filed: one more than
    the last :func:`measured_latency_files`."""
    rig = Path(rig_path).stem
    return os.path.join(os.path.dirname(rig_path), MEASURED_DIRNAME,
                        f"{rig}-{len(measured_latency_files(rig_path)) + 1}.json")


def site_of(path: str) -> str:
    """The site a rig file is filed under: the folder holding its ``rigs/`` folder
    (``configs/<team>/rigs/<rig>.json``: the team), or else its own folder."""
    folder = Path(os.path.abspath(path)).parent
    return folder.parent.name if folder.name == RIGS_DIRNAME else folder.name


def repo_rig_files() -> list[Path]:
    """The rig files kept in the repo: every team's (``configs/<team>/rigs/``), examples
    included."""
    return sorted(CONFIGS.glob(f"*/{RIGS_DIRNAME}/*.json"))


def rig_files() -> list[str]:
    """The rig files kept in the repo (:func:`repo_rig_files`), as paths from the working
    directory where they can be."""
    files = repo_rig_files()
    return [os.path.relpath(f) if not os.path.relpath(f).startswith("..") else str(f)
            for f in files]


def load(path: str) -> dict:
    """The rig file at ``path`` as written, unchecked (the form edits an invalid one).

    :raises ValueError: a file that is not a JSON object.
    """
    where = path
    try:
        with open(where) as f:
            rig = json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{where}: not JSON ({exc})") from None
    if not isinstance(rig, dict):
        raise ValueError(f"{where}: expected a JSON object")
    return rig


def draft(path: str) -> dict:
    """What the rig form starts from for the rig file at ``path``: the file as written;
    nothing when it does not exist yet or is not JSON."""
    try:
        return load(path) if os.path.isfile(path) else {}
    except ValueError:
        return {}


def save(rig: dict, path: str) -> None:
    """Write ``rig`` as the rig file at ``path``, its folder made if need be."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        json.dump(rig, f, indent=2)
        f.write("\n")


def problems(rig: dict) -> list[str]:
    """What keeps ``rig`` from being a rig file: :data:`FIELDS` and :data:`DEFAULTS` of
    the right type where given, the screen's ``"geometry"`` among them, and no other key.

    :return: one line per problem; empty when it is valid.
    """
    out = [f"unknown key {k!r}" + (': "bindings" and "has_pad" are gone: list the controller '
                                   'under "inputs" and name its controls in the curriculum'
                                   if k in _GONE else "")
           for k in rig if k not in FIELDS and k not in DEFAULTS]
    fields = {k: v for k, v in rig.items() if k in FIELDS}
    out += [f"{k!r} must be a string" for k, v in fields.items() if not isinstance(v, str)]
    out += [f"{k!r} is empty" for k, v in fields.items() if k != "notes" and v == ""]
    for k in ("site", "rig"):
        if isinstance(rig.get(k), str) and rig[k] and not LABEL.fullmatch(rig[k]):
            out.append(f"{k!r} must be letters, digits, _ or -, got {rig[k]!r}")
    if isinstance(rig.get("pi"), str) and rig["pi"] and not _INITIALS.fullmatch(rig["pi"]):
        out.append(f"'pi' must be 2 to 4 capital letters (initials), got {rig['pi']!r}")
    if rig.get("modality") not in (*MODALITIES, "", None):
        out.append(f"'modality' must be one of {MODALITIES}, got {rig['modality']!r}")
    return out + _setting_problems(rig)


def _setting_problems(rig: dict) -> list[str]:
    """What is wrong with the file's ``screen``, ``inputs``, ``has_audio``, ``data_root``,
    fixations, triggers, response keys, ``photodiode_patch``, ``eyelink``, ``dbp_meg`` and
    ``rig_measurement``."""
    screen = rig.get("screen", {})
    if not isinstance(screen, dict):
        return [f'"screen": expected {{"size", "is_fullscreen", "monitor", "has_vsync", '
                f'"geometry"}}, got {screen!r}']
    out = [f'"screen": unknown key {k!r}' for k in screen
           if k not in DEFAULTS["screen"] and k != "geometry"]
    geometry = "geometry" in screen and geometry_problem(screen["geometry"])
    out += [geometry] if geometry else []
    size = screen.get("size", DEFAULTS["screen"]["size"])
    if not (isinstance(size, str) and _SIZE.fullmatch(size)):
        out.append(f'"screen": "size" must be <width>x<height> such as 1024x768, got {size!r}')
    monitor = screen.get("monitor", DEFAULTS["screen"]["monitor"])
    if not isinstance(monitor, int) or isinstance(monitor, bool) or monitor < 0:
        out.append(f"\"screen\": \"monitor\" must be a monitor's index (0: the first), "
                   f"got {monitor!r}")
    flags = (("screen.is_fullscreen", screen.get("is_fullscreen", True)),
             ("screen.has_vsync", screen.get("has_vsync", True)),
             ("has_audio", rig.get("has_audio", True)))
    out += [f'"{k}" must be true or false, got {v!r}' for k, v in flags if not isinstance(v, bool)]
    root = rig.get("data_root", DEFAULTS["data_root"])
    if not isinstance(root, str) or not root:
        out.append(f'"data_root" must be a folder, got {root!r}')
    out += [f'"{k}" must be seconds, 0 or more, or null for none, got {rig[k]!r}'
            for k in ("start_fixation", "end_fixation")
            if rig.get(k) is not None and not _is_seconds(rig[k])]
    return (out + trigger_problems(rig.get("triggers", {})) + _input_device_problems(rig)
            + _input_code_problems(rig)
            + _response_key_problems(rig) + _photodiode_patch_problems(rig)
            + _eyelink_problems(rig.get("eyelink"))
            + _dbp_meg_problems(rig.get("dbp_meg", {}))
            + _rig_measurement_problems(rig.get("rig_measurement", {})))


def _input_code_problems(rig: dict) -> list[str]:
    """``triggers.codes.inputs``: controls of the rig's input devices that only the participant
    presses (not the scanner's key, nor an experimenter's key)."""
    triggers = rig.get("triggers", {})
    names = rig.get("inputs", DEFAULTS["inputs"])
    if trigger_problems(triggers) or _input_device_problems(rig):
        return []
    settings = TriggerSettings.from_dict(triggers)
    provided = controls_of_input_devices(names)
    out = [f"triggers: input code {c!r} is no control of the rig's inputs ({', '.join(names)})"
           for c in settings.codes.inputs if c not in provided]
    out += [f"triggers: input code {c!r} is an experimenter's key, not a participant's"
            for c in settings.codes.inputs if c in EXPERIMENTER_KEYS]
    if settings.sync.mode == "wait" and settings.sync.key in settings.codes.inputs:
        out.append(f"triggers: input code {settings.sync.key!r} is the key the scanner types "
                   "at every volume (triggers.sync.key)")
    return out


def _input_device_problems(rig: dict) -> list[str]:
    """``inputs``: distinct names of the kinds of input device the rig has, the keyboard
    among them, since the experimenter's keys are typed on it."""
    names = rig.get("inputs", DEFAULTS["inputs"])
    known = INPUT_DEVICE_CLASSES_BY_NAME
    if not (isinstance(names, list) and all(isinstance(n, str) and n in known for n in names)
            and len(set(names)) == len(names)):
        return [f'"inputs": expected a list of distinct names from {sorted(known)}, '
                f'got {names!r}']
    if Keyboard.name not in names:
        return [f'"inputs": every rig has the {Keyboard.name!r}, got {names!r}']
    return []


def _response_key_problems(rig: dict) -> list[str]:
    """``response_keys``: keys a device types, each to a short text of what it stands for."""
    keys = rig.get("response_keys", {})
    if not isinstance(keys, dict):
        return [f'"response_keys": expected {{key: what it stands for}}, got {keys!r}']
    return ([f'"response_keys": {k!r} is not a keyboard key name (as in '
             "humans/inputs/keyboard.py)" for k in keys if k not in Keyboard.CONTROLS]
            + [f'"response_keys": {k!r}: say what it stands for, as text' for k, v in keys.items()
               if not isinstance(v, str)])


def _photodiode_patch_problems(rig: dict) -> list[str]:
    """``photodiode_patch``: a corner and a size, or null; one is needed by a rig whose
    photodiode is read."""
    section = rig.get("photodiode_patch")
    measurement = rig.get("rig_measurement", {})
    readout = measurement.get("photodiode", "none") if isinstance(measurement, dict) else "none"
    if section is None:
        return ([] if readout == "none" else
                [f'"rig_measurement": "photodiode" is {readout!r}, so the rig needs a '
                 '"photodiode_patch": the corner the photodiode is taped to, and the size of '
                 "the square under it"])
    if not isinstance(section, dict):
        return [f'"photodiode_patch": expected {{"corner", "size_px"}} or null, got {section!r}']
    d = {**PHOTODIODE_PATCH_DEFAULTS, **section}
    out = [f'"photodiode_patch": unknown key {k!r}'
           for k in section if k not in PHOTODIODE_PATCH_DEFAULTS]
    if d["corner"] not in PHOTODIODE_CORNERS:
        out.append(f'"photodiode_patch": "corner" must be one of {PHOTODIODE_CORNERS}, got '
                   f'{d["corner"]!r}')
    if not _is_positive(d["size_px"], int):
        out.append(f'"photodiode_patch": "size_px" must be a whole number of pixels, got '
                   f'{d["size_px"]!r}')
    return out


def _eyelink_problems(section: Any) -> list[str]:
    """``eyelink``: null, or the IP address of its Host PC and nothing else."""
    if section is None:
        return []
    if not isinstance(section, dict) or set(section) != {"host_ip"}:
        return [f'"eyelink": expected {{"host_ip": "<its Host PC\'s address>"}} or null, got '
                f"{section!r}"]
    if not _is_ip_address(section["host_ip"]):
        return [f'"eyelink": "host_ip" must be an IP address such as 100.1.1.1, got '
                f'{section["host_ip"]!r}']
    return []


def _is_ip_address(v: Any) -> bool:
    try:
        return isinstance(v, str) and bool(ipaddress.ip_address(v))
    except ValueError:
        return False


def _dbp_meg_problems(section: Any) -> list[str]:
    """``dbp_meg``: :data:`DBP_MEG_KEYS`, each of the kind the DBP_MEG programs take."""
    if not isinstance(section, dict):
        return [f'"dbp_meg": expected an object, got {section!r}']
    out = [f'"dbp_meg": unknown key {k!r}' for k in section if k not in DBP_MEG_KEYS]
    exclusive = section.get("exclusive_fullscreen", "auto")
    if exclusive not in DBP_MEG_EXCLUSIVE_FULLSCREEN:
        out.append(f'"dbp_meg": "exclusive_fullscreen" must be one of '
                   f"{DBP_MEG_EXCLUSIVE_FULLSCREEN}, got {exclusive!r}")
    if not isinstance(section.get("is_realtime", True), bool):
        out.append(f'"dbp_meg": "is_realtime" must be true or false, got '
                   f'{section["is_realtime"]!r}')
    priority = section.get("realtime_priority", 1)
    if not (_is_positive(priority, int) and priority <= 99):
        out.append(f'"dbp_meg": "realtime_priority" must be 1 to 99, got {priority!r}')
    out += [f'"dbp_meg": "{k}" must be a whole number of pixels, got {section[k]!r}'
            for k in ("center_shift_x", "center_shift_y")
            if k in section and (isinstance(section[k], bool) or not isinstance(section[k], int))]
    if "magnification" in section and not _is_positive(section["magnification"]):
        out.append(f'"dbp_meg": "magnification" must be more than 0, got '
                   f'{section["magnification"]!r}')
    return out


def _rig_measurement_problems(section: Any) -> list[str]:
    """``rig_measurement``: :data:`RIG_MEASUREMENT_DEFAULTS`' keys, each of the right kind."""
    if not isinstance(section, dict):
        return [f'"rig_measurement": expected an object, got {section!r}']
    d = {**RIG_MEASUREMENT_DEFAULTS, **section}
    out = [f'"rig_measurement": unknown key {k!r}'
           + (': the photodiode\'s square is the rig\'s "photodiode_patch" ("corner", '
              '"size_px")' if k in _RIG_MEASUREMENT_GONE else "")
           for k in section if k not in RIG_MEASUREMENT_DEFAULTS]
    if d["photodiode"] not in PHOTODIODE_READOUTS:
        out.append(f'"rig_measurement": "photodiode" must be one of {PHOTODIODE_READOUTS}, '
                   f'got {d["photodiode"]!r}')
    if not isinstance(d["has_mic"], bool):
        out.append(f'"rig_measurement": "has_mic" must be true or false, got {d["has_mic"]!r}')
    if d["has_mic"] and d["photodiode"] != "soundcard":
        out.append('"rig_measurement": "has_mic" needs "photodiode": "soundcard" -- the microphone '
                   "is read on the sound card, next to the diode")
    if d["recording_hz"] is not None and not _is_positive(d["recording_hz"]):
        out.append(f'"rig_measurement": "recording_hz" must be a rate in Hz, or null, got '
                   f'{d["recording_hz"]!r}')
    rates = d["frame_rates"]
    if not (isinstance(rates, list) and all(_is_positive(r) for r in rates)):
        out.append(f'"rig_measurement": "frame_rates" must be a list of frames per second, got '
                   f"{rates!r}")
    if not (d["input_device"] is None or isinstance(d["input_device"], (int, str))):
        out.append(f'"rig_measurement": "input_device" must be an index or a name, got '
                   f'{d["input_device"]!r}')
    return out


def _is_positive(v: Any, kind: type | tuple[type, ...] = (int, float)) -> bool:
    return isinstance(v, kind) and not isinstance(v, bool) and v > 0


def _is_seconds(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0


def trigger_problems(section: Any) -> list[str]:
    """What :class:`~humans.sync.triggers.TriggerSettings` refuses in a ``triggers`` section,
    as text.

    Two checks are added here: the settings accept a missing port, which the
    backend refuses only on opening, and a scanner key that is no keyboard key,
    which a run would wait for forever.

    :return: at most one problem (the first the settings raise).
    """
    if not isinstance(section, dict):
        return [f'"triggers": expected an object, got {section!r}']
    try:
        s = TriggerSettings.from_dict(section)
    except (TypeError, ValueError, TriggerError) as exc:
        return [str(exc)]
    if s.backend not in ("null", "lsl") and not s.port:
        return [f"triggers: backend {s.backend!r} needs a port"]
    if s.sync.mode == "wait" and s.sync.key not in Keyboard.CONTROLS:
        return [f"triggers: sync.key {s.sync.key!r} is not a keyboard key name (as in "
                "humans/inputs/keyboard.py): name the key the trigger box types"]
    return []
