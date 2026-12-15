"""Recording-device triggers: run-start sync and per-event trigger codes.

fMRI needs one thing from the stimulus PC: to *wait* for the scanner's first
volume (a key the trigger box types, ``EQUALS``) and anchor the clock on it.
MEG/EEG need the opposite direction: the stimulus PC *sends* trigger codes onto
a trigger line -- often also to start the acquisition -- and the analyst
realigns the recording to the frame log by those codes. Both are one optional
``"triggers"`` section, the site's hardware; without it, the start waits for
the fMRI ``=`` and no codes are sent.

One section, two concerns:

* ``sync`` (:class:`SyncSettings`) -- what gates the start of the run:
  ``wait`` for a key, ``send`` a start code over the trigger backend (some MEG
  systems start recording on it), or ``none``.
* the rest (:class:`TriggerSettings`) -- which codes go out, over what.
  Backends: ``null`` (default, sends nothing), ``lsl``, ``serial``,
  ``parallel``, ``hid`` (a USB DAQ's digital port, :data:`HID_DEVICES`), and two
  boxes on a serial port that hold eight lines: ``dlpio8`` (a DLP-IO8 or
  DLP-IO8-G) and ``megttlbox`` (NeuroSpin's Arduino MEG TTL box). A
  backend that cannot be opened raises :class:`TriggerError` when
  :class:`Triggers` is built, so it can be built before anything is shown:
  better a clear stop at the desk than a silent recording without triggers.

Code scheme -- disjoint bit fields, so coincident triggers stay decodable
-----------------------------------------------------------------------
A parallel port (and most MEG trigger inputs) is a set of lines read as one
integer, and two codes written within one sample of each other are seen
OR'd together. The scheme therefore never shares bits between events:

* **frames** cycle through the low ``frame_bits`` bits (``1..2**bits-1``,
  never 0, so "no frame" is distinguishable from "frame 0") -- one code per
  stepped frame, thinned by ``frame_every``. The absolute frame index is in
  the block's npz; the stream only has to show frame boundaries.
* **lifecycle** events (``task_start``, ``task_stop``, ``episode_start``,
  ``scanner_start``) each own one higher bit. A lifecycle value is OR'd with
  the frame level in force, so ``task_stop`` landing on frame code 5 reads
  as ``16 | 5`` and both survive. :meth:`Codes.validate` refuses any scheme
  where two codes overlap.

* **inputs**, in place of the frames (``on_frame`` off): each control of
  ``codes.inputs`` owns one bit of its own, held on the lines for as long as
  the control is held, so every press and release of each button is an edge
  of its own line. A line has eight bits, the lifecycle events take four, so
  a recording marks frames or inputs, never both.

Backend deps (pylsl, pyserial, pyparallel, hidapi) are imported lazily, in the
backend that needs them, so the core stays dependency-free.
"""

from __future__ import annotations

import logging
import time
from dataclasses import asdict, dataclass, field
from typing import TYPE_CHECKING, Any, Protocol

from .clock import Clock

if TYPE_CHECKING:
    from ..save.logging import Logger


log = logging.getLogger(__name__)

LIFECYCLE_EVENTS = ("task_start", "task_stop", "episode_start", "scanner_start")
#: The codes of one bit: what each input's code must be.
_ONE_BIT_CODES = tuple(1 << bit for bit in range(8))
SYNC_MODES = ("wait", "send", "none")
TRIGGER_BACKENDS = ("null", "lsl", "serial", "parallel", "hid", "dlpio8", "megttlbox")


@dataclass(frozen=True)
class HidDevice:
    """A USB box whose digital port is the trigger line, driven by HID output reports."""

    vendor_id: int
    product_id: int
    #: its digital ports, by the name a rig's ``port`` gives, as its reports number them.
    ports: dict[str, int]
    #: report ``[dconfig, port, 0]`` makes a port an output, ``[dout, port, value]`` sets it.
    dconfig: int
    dout: int
    #: the HID interface the commands go to.
    interface: int = 0


#: The HID trigger boxes ``triggers.hid_device`` can name. The USB-1208FS's two
#: 8-bit ports come up as inputs (floating high) at power-up, so opening one
#: makes it an output at 0 before the first code; Psychtoolbox's
#: ``DaqDConfigPort`` / ``DaqDOut`` send the same reports.
HID_DEVICES = {
    "mcc-1208fs": HidDevice(vendor_id=0x09DB, product_id=0x0082, ports={"A": 0, "B": 1},
                            dconfig=0x01, dout=0x04),
}


class TriggerError(RuntimeError):
    """A trigger setting or backend that cannot be used."""


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Codes:
    """The trigger code scheme; see the module docstring for the bit layout."""

    frame_bits: int = 3
    task_start: int = 1 << 3
    task_stop: int = 1 << 4
    episode_start: int = 1 << 5
    scanner_start: int = 1 << 6
    #: control name -> its own bit, held while the control is held
    inputs: dict[str, int] = field(default_factory=dict)

    @property
    def frame_mask(self) -> int:
        """Bit mask of the frame field (also the number of distinct frame codes)."""
        return (1 << self.frame_bits) - 1

    def frame(self, n_sent: int) -> int:
        """Frame code for the ``n_sent``-th frame trigger of a block (cycles ``1..mask``).

        :param n_sent: how many frame triggers this block has sent so far.
        :return: a value in ``1..frame_mask``, never 0.
        """
        return 1 + n_sent % self.frame_mask

    def lifecycle(self, name: str) -> int:
        """Code of a lifecycle event.

        :param name: one of :data:`LIFECYCLE_EVENTS`.
        :return: its code (a single bit by default).
        """
        return int(getattr(self, name))

    def validate(self) -> None:
        """Refuse any scheme in which two triggers could not be told apart.

        :raises ValueError: if a code leaves one byte, overlaps the frame
            field, or overlaps another lifecycle code; or if an input's code is
            not one bit, or shares it with another input or a lifecycle code.
        """
        if not 1 <= self.frame_bits <= 7:
            raise ValueError(f"triggers: frame_bits must be in 1..7, got {self.frame_bits}")
        codes = {name: self.lifecycle(name) for name in LIFECYCLE_EVENTS}
        for name, code in codes.items():
            if not 1 <= code <= 255:
                raise ValueError(f"triggers: code {name}={code} must be in 1..255")
            if code & self.frame_mask:
                raise ValueError(f"triggers: code {name}={code} overlaps the frame bits "
                                 f"(mask {self.frame_mask})")
        names = list(codes)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if codes[a] & codes[b]:
                    raise ValueError(f"triggers: codes {a}={codes[a]} and {b}={codes[b]} "
                                     "share a bit; coincident triggers could not be decoded")
        self._validate_inputs(codes)

    def _validate_inputs(self, lifecycle_codes: dict[str, int]) -> None:
        """Each input's code is one bit of the byte that no other input or lifecycle code has."""
        owners = {code: name for name, code in lifecycle_codes.items()}
        for control, code in self.inputs.items():
            if isinstance(code, bool) or not isinstance(code, int) or code not in _ONE_BIT_CODES:
                raise ValueError(f"triggers: input code {control}={code!r} must be one bit, "
                                 f"one of {_ONE_BIT_CODES}")
            taken = [owner for owned, owner in owners.items() if owned & code]
            if taken:
                raise ValueError(f"triggers: input code {control}={code} shares its bit with "
                                 f"{taken[0]}; each input needs a bit of its own")
            owners[code] = control


@dataclass(frozen=True)
class SyncSettings:
    """The ``triggers.sync`` section: what gates the start of the run."""

    #: ``wait`` for ``key`` (fMRI trigger box), ``send`` the ``scanner_start``
    #: code over the trigger backend (MEG started from the trigger line), or
    #: ``none`` (start on the experimenter's key alone).
    mode: str = "wait"
    #: the name of the keyboard key the trigger box types at every volume
    key: str = "EQUALS"
    #: ``send`` only: seconds between the start code and the clock anchor,
    #: for acquisitions that need a moment to come up.
    delay: float = 0.0

    @classmethod
    def from_dict(cls, d: dict) -> SyncSettings:
        """Build from the config section.

        :param d: the ``sync`` dict (empty for the fMRI default).
        :return: validated settings.
        :raises ValueError: on an unknown mode.
        """
        s = cls(**d)
        if s.mode not in SYNC_MODES:
            raise ValueError(f"triggers: unknown sync mode {s.mode!r}; "
                             f"expected one of {SYNC_MODES}")
        return s


@dataclass(frozen=True)
class TriggerSettings:
    """The ``triggers`` section: the start sync plus what goes out, over what."""

    sync: SyncSettings = field(default_factory=SyncSettings)
    backend: str = "null"
    port: str | None = None
    lsl_stream_name: str = "neuroimagym"
    #: hid only: which box of :data:`HID_DEVICES`; ``port`` is then its digital port (``A``).
    hid_device: str = "mcc-1208fs"
    #: parallel and hid only: how long a lifecycle code is held when no frame
    #: level is in force (between blocks); inside a block the next frame clears it.
    pulse_ms: float = 10.0
    on_frame: bool = True
    frame_every: int = 1
    on_episode_start: bool = True
    codes: Codes = field(default_factory=Codes)
    #: The two settings that decide what the recording gets and that the
    #: section left unset (``"sync.mode"``, ``"backend"``); :meth:`Triggers.status`
    #: names them.
    defaulted: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, d: dict | None) -> TriggerSettings:
        """Build from the config section, filling defaults and validating.

        :param d: the ``triggers`` dict, or ``None`` for all defaults.
        :return: validated settings.
        :raises ValueError: on an unknown backend or an ambiguous code scheme.
        :raises TriggerError: if ``sync.mode`` is ``send`` with no backend to
            send on.
        """
        d = dict(d or {})
        sync_d = d.pop("sync", {})
        defaulted = tuple(key for key, given in (("sync.mode", "mode" in sync_d),
                                                 ("backend", "backend" in d)) if not given)
        sync = SyncSettings.from_dict(sync_d)
        codes = Codes(**d.pop("codes", {}))
        codes.validate()
        s = cls(sync=sync, codes=codes, defaulted=defaulted, **d)
        if s.backend not in TRIGGER_BACKENDS:
            raise ValueError(f"triggers: unknown backend {s.backend!r}; "
                             f"expected one of {TRIGGER_BACKENDS}")
        if s.backend == "hid":
            if s.hid_device not in HID_DEVICES:
                raise ValueError(f"triggers: unknown hid_device {s.hid_device!r}; "
                                 f"expected one of {tuple(HID_DEVICES)}")
            ports = HID_DEVICES[s.hid_device].ports
            if s.port is not None and s.port not in ports:
                raise ValueError(f"triggers: {s.hid_device} has no port {s.port!r}; "
                                 f"expected one of {tuple(ports)}")
        if s.frame_every < 1:
            raise ValueError("triggers: frame_every must be >= 1")
        if codes.inputs and s.on_frame:
            raise ValueError("triggers: codes.inputs marks the inputs in place of the frames, "
                             "so on_frame must be false")
        if sync.mode == "send" and s.backend == "null":
            raise TriggerError('triggers: sync.mode "send" sends scanner_start on the trigger '
                               'line, so triggers.backend must not be "null"')
        return s


# ---------------------------------------------------------------------------
# Backends
# ---------------------------------------------------------------------------


class _Backend(Protocol):
    #: True when the transport holds the last value on its lines (parallel, hid),
    #: so a lifecycle code sent between blocks must be cleared after a pulse.
    holds_level: bool

    def send(self, value: int) -> None: ...
    def clear(self) -> None: ...
    def close(self) -> None: ...


class _Null:
    holds_level = False

    def send(self, value: int) -> None:
        pass

    def clear(self) -> None:
        pass

    def close(self) -> None:
        pass


class _LSL:
    holds_level = False

    def __init__(self, stream_name: str) -> None:
        import pylsl
        info = pylsl.StreamInfo(stream_name, "Markers", 1, 0, "int32", f"{stream_name}_markers")
        self._outlet = pylsl.StreamOutlet(info)

    def send(self, value: int) -> None:
        self._outlet.push_sample([int(value)])

    def clear(self) -> None:
        pass

    def close(self) -> None:
        self._outlet = None


class _Serial:
    holds_level = False

    def __init__(self, port: str) -> None:
        import serial
        self._port = serial.serial_for_url(port, baudrate=115200, timeout=0)

    def send(self, value: int) -> None:
        self._port.write(bytes([value & 0xFF]))

    def clear(self) -> None:
        pass

    def close(self) -> None:
        self._port.close()


class _Parallel:
    holds_level = True

    def __init__(self, port: str) -> None:
        import parallel
        self._port = parallel.Parallel(port)
        self._port.setData(0)

    def send(self, value: int) -> None:
        self._port.setData(value & 0xFF)

    def clear(self) -> None:
        self._port.setData(0)

    def close(self) -> None:
        self.clear()


class _HID:
    holds_level = True

    def __init__(self, device: str, port: str) -> None:
        import hid
        self._spec = spec = HID_DEVICES[device]
        self._port_n = spec.ports[port]
        found = [d for d in hid.enumerate(spec.vendor_id, spec.product_id)
                 if d["interface_number"] in (spec.interface, -1)]
        if not found:
            raise OSError(f"no {device} plugged in "
                          f"(USB {spec.vendor_id:04x}:{spec.product_id:04x})")
        self._dev = hid.device()
        self._dev.open_path(found[0]["path"])
        self._write([spec.dconfig, self._port_n, 0])
        self.clear()

    def _write(self, report: list[int]) -> None:
        if self._dev.write(report) < 0:
            raise OSError(f"HID write {report} failed: {self._dev.error()}")

    def send(self, value: int) -> None:
        self._write([self._spec.dout, self._port_n, value & 0xFF])

    def clear(self) -> None:
        self.send(0)

    def close(self) -> None:
        self.clear()
        self._dev.close()


class _DlpIo8:
    """A DLP-IO8: each of its eight lines is set by an ASCII byte of its own, so a code's lines
    change one after the other, within the one write that carries them."""

    holds_level = True
    _SET_HIGH = b"12345678"
    _SET_LOW = b"QWERTYUI"

    def __init__(self, port: str) -> None:
        import serial
        self._port = serial.serial_for_url(port, baudrate=115200, timeout=0.2)
        self._port.reset_input_buffer()
        self._port.write(b"'")                  # its ping, answered with Q
        if self._port.read(1) != b"Q":
            self._port.close()
            raise OSError("no DLP-IO8 answered its ping")
        self.clear()

    def send(self, value: int) -> None:
        self._port.write(bytes((self._SET_HIGH if value >> line & 1 else self._SET_LOW)[line]
                               for line in range(8)))

    def clear(self) -> None:
        self.send(0)

    def close(self) -> None:
        self.clear()
        self._port.close()


class _MegTtlBox:
    """NeuroSpin's MEG TTL box, an Arduino Mega: one opcode sets all eight lines at once when
    its firmware says it can; older firmware sets them high, then low, in one write."""

    holds_level = True
    _GET_INFO, _SET_HIGH_MASK, _SET_LOW_MASK, _SET_PORT_MASK = 1, 13, 14, 17
    _CAN_SET_PORT = 0x01
    #: the Arduino restarts when the port opens, and reads nothing while it boots
    _BOOT_S = 2.0

    def __init__(self, port: str) -> None:
        import serial
        self._port = serial.serial_for_url(port, baudrate=115200, timeout=0.3)
        self._port.dtr = True
        time.sleep(self._BOOT_S)
        self._port.reset_input_buffer()
        self._port.write(bytes([self._GET_INFO]))
        info = self._port.read(5)               # nothing at all from firmware without it
        if info and info[:3] != b"MTB":
            self._port.close()
            raise OSError(f"the device answered {info!r}, not a MEG TTL box")
        self.can_set_port = len(info) == 5 and bool(info[4] & self._CAN_SET_PORT)
        self.clear()

    def send(self, value: int) -> None:
        value &= 0xFF
        if self.can_set_port:
            self._port.write(bytes([self._SET_PORT_MASK, value]))
        else:
            self._port.write(bytes([self._SET_HIGH_MASK, value, self._SET_LOW_MASK,
                                    ~value & 0xFF]))

    def clear(self) -> None:
        self._port.write(bytes([self._SET_LOW_MASK, 0xFF]))

    def close(self) -> None:
        self.clear()
        self._port.close()


def _open_backend(s: TriggerSettings) -> tuple[_Backend, str]:
    """Open the configured transport.

    :param s: trigger settings.
    :return: ``(backend, description)``; the description names what is open.
    :raises TriggerError: if the backend's package is missing, no port is
        set, or the device cannot be opened.
    """
    if s.backend == "null":
        return _Null(), "null"
    target = {"lsl": s.lsl_stream_name, "hid": f"{s.hid_device}:{s.port}"}.get(s.backend, s.port)
    if s.backend != "lsl" and not s.port:
        example = {"hid": "A or B, the box's digital port", "parallel": "/dev/parport0"}.get(
            s.backend, "/dev/ttyUSB0, /dev/ttyACM0 or COM3")
        raise TriggerError(f"triggers: backend {s.backend!r} needs a port (e.g. {example})")
    try:
        if s.backend == "lsl":
            return _LSL(s.lsl_stream_name), f"lsl:{target}"
        if s.backend == "serial":
            return _Serial(s.port), f"serial:{target}"
        if s.backend == "hid":
            return _HID(s.hid_device, s.port), f"hid:{target}"
        if s.backend == "dlpio8":
            return _DlpIo8(s.port), f"dlpio8:{target}"
        if s.backend == "megttlbox":
            box = _MegTtlBox(s.port)
            how = "" if box.can_set_port else " (firmware sets the lines in two steps)"
            return box, f"megttlbox:{target}{how}"
        return _Parallel(s.port), f"parallel:{target}"
    except ImportError as exc:
        pkg = {"lsl": "pylsl", "parallel": "pyparallel", "hid": "hidapi"}.get(s.backend,
                                                                             "pyserial")
        raise TriggerError(f"triggers: the {s.backend} backend needs the {pkg} "
                           f"package (pip install {pkg})") from exc
    except Exception as exc:  # noqa: BLE001 -- any device failure, as a TriggerError
        raise TriggerError(f"triggers: cannot open {s.backend} triggers on {target}: {exc}") \
            from exc


# ---------------------------------------------------------------------------
# Triggers
# ---------------------------------------------------------------------------


class Triggers:
    """Sends trigger codes for one run and remembers the lifecycle ones.

    :meth:`from_dict` on ``None`` gives the ``null`` backend, whose methods
    send nothing, so they are safe to call unconditionally. Events are stamped
    with ``perf_counter``; :meth:`describe` converts them to run time once
    given the clock.

    :ivar sync: the start-sync settings.
    :ivar enabled: ``False`` for the ``null`` backend, which sends no codes.
    :ivar events: every lifecycle trigger sent, with its value and times.
    """

    def __init__(self, settings: TriggerSettings, logger: Logger | None = None) -> None:
        """Open the backend.

        :param settings: validated trigger settings.
        :param logger: the log that gets a ``trigger_sent`` line (``name``, ``value``) for
            each code a backend puts on the line, and for each clear (``value`` 0); ``None``
            logs nothing.
        :raises TriggerError: if the backend cannot be opened.
        """
        self.settings = settings
        self.sync = settings.sync
        self.codes = settings.codes
        self._backend, self.active = _open_backend(settings)
        self.enabled = settings.backend != "null"
        self.events: list[dict[str, Any]] = []
        #: value sent by the latest :meth:`frame` call (0 if none).
        self.last_frame = 0
        self._level = 0     # frame code currently on the lines (0 between blocks)
        self._n_sent = 0    # frame triggers sent in the current block
        self._logger = logger
        self._held_inputs_level = 0     # the bits of the inputs held

    @classmethod
    def from_dict(cls, section: dict | None, logger: Logger | None = None) -> Triggers:
        """Build from a ``triggers`` section.

        :param section: the dict, or ``None`` for the defaults (``null``
            backend, wait for the scanner key).
        :param logger: the log of what is sent (see :meth:`__init__`); ``None`` logs nothing.
        :return: an open :class:`Triggers`.
        :raises TriggerError: if the backend cannot be opened.
        :raises ValueError: on an invalid section.
        """
        return cls(TriggerSettings.from_dict(section), logger)

    def _log_sent(self, perf_time: float, name: str, value: int) -> None:
        """Log a code put on the line, when there is a log and a backend that sends.

        :param perf_time: ``perf_counter`` when it was sent.
        :param name: the lifecycle event, ``frame``, ``pulse``, ``inputs`` or ``clear``.
        :param value: the code; 0 for ``clear``.
        """
        if self._logger is not None and self.enabled:
            self._logger.log_run_event("trigger_sent", perf_time, name=name, value=value)

    def lifecycle(self, name: str) -> int:
        """Send a lifecycle trigger, OR'd with the frame level in force.

        Between blocks on a level-holding transport the code is pulsed for
        ``pulse_ms`` then cleared; inside a block the next frame clears it.

        :param name: one of :data:`LIFECYCLE_EVENTS`.
        :return: the value sent.
        """
        value = self.codes.lifecycle(name) | self._level | self._held_inputs_level
        self._backend.send(value)
        perf_time = time.perf_counter()
        self.events.append({"name": name, "value": value,
                            "wall_time": time.time(), "perf_time": perf_time})
        self._log_sent(perf_time, name, value)
        if self._backend.holds_level and self._level == 0:
            time.sleep(self.settings.pulse_ms / 1000.0)
            self._restore_held_inputs_level()
        return value

    def hold_input_codes(self, held_controls: frozenset[str]) -> int:
        """Put the bit of each input in ``held_controls`` on the lines, and drop the others'.

        :param held_controls: every control held now; those without a code are ignored.
        :return: the bits now held; sent only when they changed.
        """
        level = 0
        for control, code in self.codes.inputs.items():
            if control in held_controls:
                level |= code
        if level != self._held_inputs_level:
            self._held_inputs_level = level
            self._backend.send(level)       # a release too: on serial and LSL, a value is an event
            self._log_sent(time.perf_counter(), "inputs", level)
        return level

    def _restore_held_inputs_level(self) -> None:
        """Leave only the bits of the inputs held on the lines, on a transport that holds them."""
        if self._held_inputs_level and self._backend.holds_level:
            self._backend.send(self._held_inputs_level)
            self._log_sent(time.perf_counter(), "inputs", self._held_inputs_level)
            return
        self._backend.clear()
        self._log_sent(time.perf_counter(), "clear", 0)

    def frame(self) -> int:
        """Send the next frame trigger of the block, if this frame gets one.

        :return: the value sent, or 0 when this frame is thinned out or frame
            triggers are off (the level then stays as it was).
        """
        s = self.settings
        n = self._n_sent
        self._n_sent += 1
        self.last_frame = 0
        if not s.on_frame or n % s.frame_every:
            return 0
        self._level = self.codes.frame(n // s.frame_every)
        self._backend.send(self._level)
        self._log_sent(time.perf_counter(), "frame", self._level)
        self.last_frame = self._level
        return self._level

    def episode_start(self) -> int:
        """Send ``episode_start`` if enabled.

        :return: the value sent, or 0.
        """
        if not self.settings.on_episode_start:
            return 0
        return self.lifecycle("episode_start")

    def block_end(self) -> None:
        """Drop the frame level at the end of a game block."""
        self._level = 0
        self._n_sent = 0
        self._restore_held_inputs_level()

    def close(self) -> None:
        """Close the transport."""
        self._backend.close()

    def pulse(self, value: int, hold_s: float) -> float:
        """Put an arbitrary ``value`` on the line for ``hold_s``, then clear it.

        For testing the lines; only :meth:`frame` and :meth:`lifecycle` keep the
        code scheme.

        :param value: the byte to send.
        :param hold_s: seconds before the lines are cleared.
        :return: seconds the send call itself took.
        """
        t0 = time.perf_counter()
        self._backend.send(value)
        took = time.perf_counter() - t0
        self._log_sent(t0 + took, "pulse", value)
        time.sleep(hold_s)
        self._backend.clear()
        self._log_sent(time.perf_counter(), "clear", 0)
        return took

    def status(self) -> str:
        """One line saying what the triggers will do.

        Names the start sync, the transport (or that nothing is sent) and any
        setting the section left to its default, so that a recording without
        triggers is known before it starts.

        :return: e.g. ``"wait for scanner key 'EQUALS' | no trigger codes sent
            (backend null) | NOT SET: sync.mode, backend"``.
        """
        sync = self.sync
        start = {"wait": f"wait for scanner key {sync.key!r}",
                 "send": f"send scanner_start, then wait {sync.delay:g} s",
                 "none": "no scanner sync (start on the experimenter's key)"}[sync.mode]
        out = (f"codes over {self.active}" if self.enabled
               else "no trigger codes sent (backend null)")
        parts = [start, out]
        if self.codes.inputs and self.enabled:
            parts.append("inputs marked, not frames: " + ", ".join(
                f"{control}={code}" for control, code in self.codes.inputs.items()))
        if self.settings.defaulted:
            parts.append("NOT SET: " + ", ".join(self.settings.defaulted))
        return " | ".join(parts)

    def describe(self, clock: Clock | None = None) -> dict[str, Any]:
        """Settings, the open transport, and the lifecycle events sent.

        :param clock: a triggered clock; each event then also gets a
            ``run_time`` (negative for ``scanner_start``, which precedes
            the anchor).
        :return: a JSON-serializable dict.
        """
        events = [dict(e) for e in self.events]
        if clock is not None and clock.t0_perf is not None:
            for e in events:
                e["run_time"] = clock.from_perf(e["perf_time"])
        settings = asdict(self.settings)
        defaulted = settings.pop("defaulted")
        return {"settings": settings, "defaulted": defaulted, "active": self.active,
                "events": events}
