"""A controller's calibration file: for each stick axis, how it rests, how far it travels, and
how far it must be pushed.

One file per controller per measurement in :func:`calibrations_dir`, outside the
checkout since it describes this machine's controller, found by the name SDL
gives the device, in its file name (:func:`newest`), and never rewritten (:func:`write`).
Each new one is also copied to the folder version 0.2.0 (neuroimagym) reads first, so that a
machine that moves to that version, or runs both, reads its newest calibration there.
Only a device's newest file is read, so its older ones never stop a run. Each file states the
:data:`FORMAT` it is written in. Nothing here knows which axes a controller has; each axis is
read on its own (:meth:`AxisCalibration.normalize`).
"""

from __future__ import annotations

import csv
import json
import math
import os
import re
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

#: The layout of a calibration file; a file of another is refused, never converted.
FORMAT = 1


class CalibrationError(ValueError):
    """A calibration file that is not one, or a controller a run needs calibrated that is not."""


@dataclass(frozen=True)
class AxisCalibration:
    """One stick axis: where it rests, its two stops and how far its centre moves, as raw
    values; and the value past which a side is pressed (``on``) and under which it is
    released (``off``).

    ``reversal_ms`` is optional, 0 without it: a side that would be pressed within that many
    milliseconds of the other side's release is not pressed, until it is let go. It is for a
    stick that reports a push the other way when it is let go of (the Current Designs 932 at
    BC: a full left for 12 to 50 ms after a push to the right, which a turn-based game takes
    for a move). A hand does not reverse a stick that fast: the soonest of a session was
    140 ms."""

    rest: float
    low: float
    high: float
    drift: float
    on: float
    off: float
    reversal_ms: float = 0.0

    @classmethod
    def from_dict(cls, d: Any, where: str) -> AxisCalibration:
        """An axis as a calibration file writes it.

        :raises CalibrationError: naming the field that is missing, unknown or out of range.
        """
        reversal_ms = 0.0
        if isinstance(d, dict) and "reversal_ms" in d:
            d = dict(d)
            reversal_ms = _number(d, "reversal_ms", where, lambda v: 0 <= v <= 1000,
                                  "a number of milliseconds in [0, 1000]")
            del d["reversal_ms"]
        d = _checked(d, where, ("rest", "low", "high", "drift", "on", "off"))
        rest, low, high = (_number(d, k, where, math.isfinite, "a number")
                           for k in ("rest", "low", "high"))
        drift = _number(d, "drift", where, lambda v: 0 <= v < math.inf, "a number >= 0")
        if not low < rest < high:
            raise CalibrationError(f"{where}: expected low < rest < high, got low={low:g}, "
                                   f"rest={rest:g}, high={high:g}")
        on = _number(d, "on", where, lambda v: 0 < v < 1, "a number in (0, 1)")
        off = _number(d, "off", where, lambda v: 0 < v <= on, f"a number in (0, on={on:g}]")
        for side, span in (("low", rest - low), ("high", high - rest)):
            if drift >= span:           # its value would be 0 all the way to the stop
                raise CalibrationError(f"{where}: its centre drifts {drift:g}, as far as its "
                                       f"stop on its {side} side ({span:g})")
        return cls(rest, low, high, drift, on, off, reversal_ms)

    def record(self) -> dict[str, float]:
        """The axis as a calibration file writes it."""
        record = {"rest": self.rest, "low": self.low, "high": self.high, "drift": self.drift,
                  "on": round(self.on, 3), "off": round(self.off, 3)}
        if self.reversal_ms:
            record["reversal_ms"] = self.reversal_ms
        return record

    def normalize(self, raw_value: float) -> float:
        """A raw value as the normalized value: the fraction of the travel on its side of rest.

        Each side is scaled by its own span, so an axis reaching -0.5 one way and
        +1.0 the other still reports -1.0 and +1.0 at its stops.

        :param raw_value: what SDL reports.
        :return: the normalized value, -1..1.
        """
        span = (self.high - self.rest) if raw_value >= self.rest else (self.rest - self.low)
        if span <= 1e-6:
            return 0.0
        return max(-1.0, min(1.0, (raw_value - self.rest) / span))

    def value(self, raw_value: float) -> float:
        """A raw value as the axis's value: the normalized value, 0.0 within ``drift`` of rest
        and rescaled past that, so each stop still reads -1.0 or +1.0.

        Without the dead zone a stick let go of would still read a little off 0.

        :param raw_value: what SDL reports.
        :return: the value, -1..1.
        """
        normalized_value = self.normalize(raw_value)
        span = (self.high - self.rest) if raw_value >= self.rest else (self.rest - self.low)
        dead_zone = self.drift / span if span > 1e-6 else 1.0
        if abs(normalized_value) <= dead_zone:
            return 0.0
        return math.copysign((abs(normalized_value) - dead_zone) / (1.0 - dead_zone),
                             normalized_value)


@dataclass(frozen=True)
class ControllerCalibration:
    """One calibration file: each stick axis of one device, measured at ``made``.

    ``tuned_from`` names the file this one was retuned from, None for a measurement.
    """

    #: the name SDL gives the device
    device: str
    tuned_from: str | None
    made: datetime
    #: each axis, by the controller's name for it
    axes: dict[str, AxisCalibration]

    @classmethod
    def from_dict(cls, d: Any, where: str = "") -> ControllerCalibration:
        """A calibration file's contents.

        :raises CalibrationError: naming the field that is missing, unknown or wrong.
        """
        if isinstance(d, dict) and d.get("format") != FORMAT:
            raise CalibrationError(f"{_at(where, 'format')}: expected {FORMAT}, got "
                                   f"{d.get('format')!r} (a calibration of another layout)")
        d = _checked(d, where, ("format", "device", "tuned_from", "made", "axes"))
        if not isinstance(d["device"], str) or not d["device"]:
            raise CalibrationError(f"{_at(where, 'device')}: expected a name, got {d['device']!r}")
        tuned_from = d["tuned_from"]
        if tuned_from is not None and not (isinstance(tuned_from, str) and tuned_from):
            raise CalibrationError(f"{_at(where, 'tuned_from')}: expected null or a file "
                                   f"name, got {tuned_from!r}")
        if not isinstance(d["axes"], dict) or not d["axes"]:
            raise CalibrationError(f"{_at(where, 'axes')}: expected each axis by its name, "
                                   f"got {d['axes']!r}")
        axes = {name: AxisCalibration.from_dict(axis, _at(_at(where, "axes"), name))
                for name, axis in d["axes"].items()}
        return cls(d["device"], tuned_from, _made(d["made"], _at(where, "made")), axes)

    def record(self) -> dict[str, Any]:
        """The calibration file's contents."""
        return {"format": FORMAT, "device": self.device, "tuned_from": self.tuned_from,
                "made": self.made.isoformat(timespec="seconds"),
                "axes": {name: axis.record() for name, axis in self.axes.items()}}


def _at(where: str, key: str) -> str:
    """A field's name under ``where``."""
    return f"{where}.{key}" if where else key


def _checked(d: Any, where: str, keys: tuple[str, ...]) -> dict:
    """``d``, if it is a dict of exactly ``keys``.

    :raises CalibrationError: naming the first key missing or unknown.
    """
    if not isinstance(d, dict):
        raise CalibrationError(f"{where or 'the file'}: expected {{{', '.join(keys)}}}, "
                               f"got {d!r}")
    for key in keys:
        if key not in d:
            raise CalibrationError(f"{_at(where, key)}: missing")
    for key in d:
        if key not in keys:
            raise CalibrationError(f"{_at(where, key)}: unknown key "
                                   f"(expected {', '.join(keys)})")
    return d


def _number(d: dict, key: str, where: str, ok: Callable[[float], bool], expected: str) -> float:
    """``d[key]``, if it is a number that is ``ok``.

    :raises CalibrationError: naming the field, what it should be and what it is.
    """
    value = d[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not ok(value):
        raise CalibrationError(f"{_at(where, key)}: expected {expected}, got {value!r}")
    return float(value)


def _made(value: Any, where: str) -> datetime:
    """A time with its zone, as ISO 8601.

    :raises CalibrationError: when it is not one.
    """
    try:
        made = datetime.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        made = None
    if made is None or made.tzinfo is None:
        raise CalibrationError(f"{where}: expected a time such as 2026-10-21T14:15:00+00:00, "
                               f"got {value!r}")
    return made


def calibrations_dir() -> Path:
    """Where this machine's calibrations are kept, one file per controller per measurement."""
    return _config_home() / "fmri-gym" / "pads"


def _later_calibrations_dir() -> Path:
    """Where version 0.2.0 (neuroimagym) keeps the calibrations. It reads a controller's newest
    file there, and this version's folder only when it has none of the controller's there. Each
    new calibration is copied to it (:func:`write`); nothing here reads it."""
    return _config_home() / "neuroimagym" / "pads"


def _config_home() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME") or "~/.config").expanduser()


def read(path: Path) -> ControllerCalibration:
    """A calibration file's contents.

    :raises CalibrationError: naming the file and the field that is wrong.
    """
    try:
        d = json.loads(path.read_text())
    except ValueError as exc:
        raise CalibrationError(f"{path}: not JSON ({exc})") from None
    try:
        return ControllerCalibration.from_dict(d)
    except CalibrationError as exc:
        raise CalibrationError(f"{path}: {exc}") from None


def newest(device: str) -> tuple[Path, ControllerCalibration] | None:
    """The newest calibration file of ``device`` in :func:`calibrations_dir`, by file time,
    and its contents; or None. Only that file is read: older ones, and other devices', are not.

    :raises CalibrationError: when that file is malformed.
    """
    files_of_device = [(path.stat().st_mtime_ns, path.name, path)
                       for path in calibrations_dir().glob(f"{_slug(device)}_*.json")]
    if not files_of_device:
        return None
    _, _, path = max(files_of_device)
    return path, read(path)


def _slug(name: str) -> str:
    """A name as part of a file name."""
    return re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-") or "pad"


def write(calibration: ControllerCalibration, samples: list[dict] | None = None) -> Path:
    """Write ``calibration`` to a new file, never over another, and its recording beside it.

    :param samples: the frames it was measured from, written as the ``.csv`` of the same name.
    A copy of the calibration, under the same name, goes to the folder of version 0.2.0
    (:func:`_later_calibrations_dir`). A copy that cannot be written is said on the console,
    and the calibration stands.

    :return: the calibration's path: ``<device>_<YYYYmmdd-HHMMSS>.json`` in
        :func:`calibrations_dir`.
    """
    record = calibration.record()
    ControllerCalibration.from_dict(record)         # what is written reads back
    folder, later = calibrations_dir(), _later_calibrations_dir()
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"{_slug(calibration.device)}_{time.strftime('%Y%m%d-%H%M%S')}"
    path, n = folder / f"{stem}.json", 1
    while path.exists() or path.with_suffix(".csv").exists() or (later / path.name).exists():
        n += 1
        path = folder / f"{stem}-{n}.json"
    text = json.dumps(record, indent=2) + "\n"
    with path.open("x") as fh:
        fh.write(text)
    try:
        later.mkdir(parents=True, exist_ok=True)
        with (later / path.name).open("x") as fh:
            fh.write(text)
    except OSError as exc:
        print(f"calibration: no copy of {path.name} in {later}, where version 0.2.0 "
              f"(neuroimagym) reads a controller's calibration ({exc})", file=sys.stderr)
    if samples:
        with path.with_suffix(".csv").open("x", newline="") as fh:
            out = csv.DictWriter(fh, fieldnames=list(samples[0]))
            out.writeheader()
            out.writerows(samples)
    return path
