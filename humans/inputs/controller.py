"""A game controller: buttons, triggers and stick axes, under the names every kind of controller
shares.

A controller's controls go by :class:`ControlNames`, whatever the controller,
so the same name means the same place on any controller that has it. A kind of controller is a subclass that maps what SDL sends to
these names. Each stick axis is two controls, one per side of rest, read like a
trigger through the axis's own calibration (:mod:`humans.inputs.calibration`),
and independent of every other axis; the axis itself is a third, which has a value (where
the stick is) and is never held. SDL's joystick subsystem is started here,
since only a controller needs it.
"""

from __future__ import annotations

import sys
import time
from abc import abstractmethod
from pathlib import Path
from typing import Any, Callable, ClassVar

import pygame
from pygame._sdl2 import controller as sdl_controller

from .base import InputDevice, InputEvent
from .calibration import (AxisCalibration, CalibrationError,
                          ControllerCalibration, calibrations_dir, newest)
from .control_names import ControlNames

#: Each stick axis's two controls: the one its negative side presses, then its positive side's.
AXIS_CONTROLS: dict[ControlNames, tuple[ControlNames, ControlNames]] = {
    ControlNames.CONTROLLER_AXIS_LEFTX: (ControlNames.CONTROLLER_AXIS_LEFTX_LEFT,
                                         ControlNames.CONTROLLER_AXIS_LEFTX_RIGHT),
    ControlNames.CONTROLLER_AXIS_LEFTY: (ControlNames.CONTROLLER_AXIS_LEFTY_UP,
                                         ControlNames.CONTROLLER_AXIS_LEFTY_DOWN),
    ControlNames.CONTROLLER_AXIS_RIGHTX: (ControlNames.CONTROLLER_AXIS_RIGHTX_LEFT,
                                          ControlNames.CONTROLLER_AXIS_RIGHTX_RIGHT),
    ControlNames.CONTROLLER_AXIS_RIGHTY: (ControlNames.CONTROLLER_AXIS_RIGHTY_UP,
                                          ControlNames.CONTROLLER_AXIS_RIGHTY_DOWN),
}
#: Every whole stick axis: a control with a value that is never held; its sides are.
STICK_AXIS_NAMES = frozenset(AXIS_CONTROLS)


def value_range(control: str) -> tuple[float, float]:
    """The values a control takes, rest at 0.0.

    :param control: a control's name.
    :return: -1..1 for a whole stick axis; 0..1 for any other control (a key or button 0 or
        1, a trigger or one side of a stick how far it is pulled or pushed).
    """
    return (-1.0, 1.0) if control in STICK_AXIS_NAMES else (0.0, 1.0)


#: The face buttons, in the order a tool asks for them: round the face under a thumb.
FACE_BUTTONS = (ControlNames.CONTROLLER_BUTTON_A, ControlNames.CONTROLLER_BUTTON_X,
                ControlNames.CONTROLLER_BUTTON_Y, ControlNames.CONTROLLER_BUTTON_B)
#: How long SDL is given to announce a controller it sees late (macOS: about 0.1 s).
_SDL_DEVICE_ARRIVAL_S = 0.5


def short_name(control: str) -> str:
    """A control's name as a tile or cue shows it: without its ``CONTROLLER_BUTTON_`` or
    ``CONTROLLER_AXIS_``."""
    return control.removeprefix("CONTROLLER_BUTTON_").removeprefix("CONTROLLER_AXIS_")


def start_sdl_joysticks_and_wait_for(expected_count: int) -> None:
    """Start SDL's joystick and game-controller subsystems, and wait for the controllers.

    On macOS SDL sees a controller only with its display subsystem up (which
    opens no window), and it arrives as an event about 0.1 s after that; and an
    axis's position is read only once events have been pumped.

    :param expected_count: how many controllers to wait for; with none, SDL is not waited on.
    """
    if not pygame.joystick.get_init():
        pygame.joystick.init()
    if not sdl_controller.get_init():
        sdl_controller.init()
    if not expected_count:
        return
    pygame.display.init()
    end = time.monotonic() + _SDL_DEVICE_ARRIVAL_S
    while time.monotonic() < end and pygame.joystick.get_count() < expected_count:
        pygame.event.pump()
        time.sleep(0.05)
    pygame.event.pump()


def sdl_joystick_names() -> list[str]:
    """The name of every joystick SDL sees, by its index."""
    return [pygame.joystick.Joystick(i).get_name() for i in range(pygame.joystick.get_count())]


class Controller(InputDevice):
    """A game controller SDL opens: its buttons, and its stick axes read through its calibration.

    A subclass maps SDL's button and axis numbers to the shared names, opens
    the handle SDL gives it (:attr:`HANDLE`) and reads its events in its
    :meth:`handle`, pressing buttons with :meth:`_press`, triggers with
    :meth:`_pull` and moving stick axes with :meth:`_move_axis`.

    Its :attr:`device_handle` is the handle it reads through, set by :meth:`attach`.
    """

    #: its buttons, in the order a tool asks for them
    BUTTON_NAMES: ClassVar[tuple[str, ...]]
    #: its stick axes (:data:`AXIS_CONTROLS`)
    AXIS_NAMES: ClassVar[tuple[str, ...]]
    #: what SDL opens it as, by SDL's joystick index
    HANDLE: ClassVar[Callable[[int], Any]]

    def __init__(self, handle: Any, calibrated: bool = True) -> None:
        """Read the controller SDL opened as ``handle``.

        :param calibrated: read the axes through its newest calibration file;
            ``False`` leaves it uncalibrated, for a tool that shows the error itself.
        :raises CalibrationError: when a calibration file is malformed.
        """
        super().__init__()
        #: the calibration file the axes are read through, and its contents; None: uncalibrated
        self.calibration_path: Path | None = None
        self.calibration: ControllerCalibration | None = None
        self._said_gone = False
        self.device_name = ""
        #: each stick axis's raw value, as of the last event that moved it
        self._raw_values: dict[str, float] = {}
        #: :meth:`set_stick_reversal_ms`; then when each side of an axis was last let go, and
        #: the sides whose push was taken for the stick's own (not pressed until let go)
        self._reversal_ms = 0.0
        self._let_go: dict[str, float] = {}
        self._not_pressed: set[str] = set()
        self.attach(handle)
        if calibrated:
            self.load_calibration()
        self._take_raw_values()

    # -- SDL: which joystick it is -----------------------------------------------------
    @classmethod
    @abstractmethod
    def accepts(cls, joystick: pygame.joystick.Joystick, is_controller: bool) -> bool:
        """Whether SDL's ``joystick`` is a controller of this kind.

        :param is_controller: whether SDL has a game-controller mapping for it.
        """

    @classmethod
    def plugged_in_indices(cls) -> list[int]:
        """SDL's joystick indices of the controllers of this kind plugged in now."""
        start_sdl_joysticks_and_wait_for(1)
        return [i for i in range(pygame.joystick.get_count())
                if cls.accepts(pygame.joystick.Joystick(i), sdl_controller.is_controller(i))]

    @classmethod
    def open(cls, calibrated: bool = True) -> Controller:
        """The first controller of this kind plugged in.

        :raises ValueError: when none is.
        :raises CalibrationError: when a calibration file is malformed.
        """
        indices = cls.plugged_in_indices()
        if not indices:
            raise ValueError(f'no "{cls.name}" is plugged in '
                             f"(joysticks SDL sees: {sdl_joystick_names() or 'none'})")
        return cls(cls.HANDLE(indices[0]), calibrated)

    @abstractmethod
    def attach(self, handle: Any) -> None:
        """Read through ``handle`` from now on: set :attr:`device_handle` and
        :attr:`device_name`, and remember the id its events carry.

        :param handle: what SDL opened the controller as (:attr:`HANDLE`).
        """

    def raw_value(self, axis_name: str) -> float:
        """A stick axis's raw value, as of the last :meth:`handle`.

        :param axis_name: one of :attr:`AXIS_NAMES`.
        :return: the raw value, about -1..1; 0.0 while the controller is closed.
        """
        return self._raw_values.get(axis_name, 0.0)

    @abstractmethod
    def _read_raw_value(self, axis_name: str) -> float:
        """A stick axis's raw value, read through the open handle.

        :param axis_name: one of :attr:`AXIS_NAMES`.
        :return: the raw value, about -1..1.
        """

    def _take_raw_values(self) -> list[InputEvent]:
        """Move each stick axis to the raw value the open handle reads: no event says where a
        stick already pushed is."""
        return [e for axis_name in self.AXIS_NAMES
                for e in self._move_axis(axis_name, self._read_raw_value(axis_name))]

    def is_open(self) -> bool:
        """Whether the handle it reads through is still open."""
        return self.device_handle.get_init()

    def _reopen_if_closed(self) -> list[InputEvent]:
        """A game that quits pygame closes every joystick handle: forget the values read
        through it, then take a new one and read its axes, or say once that the controller is
        gone.

        :return: the input events the new handle's axes make.
        """
        if self.is_open():
            return []
        self._values.clear()
        self._raw_values.clear()
        for index in self.plugged_in_indices():
            if pygame.joystick.Joystick(index).get_name() == self.device_name:
                self.attach(self.HANDLE(index))
                return self._take_raw_values()
        if not self._said_gone:
            self._said_gone = True
            print(f"{self.name}: {self.device_name!r} is gone; its controls press nothing",
                  file=sys.stderr)
        return []

    def close(self) -> None:
        """Forget the values read, and let go of the handle."""
        self._values.clear()
        self._raw_values.clear()
        if self.is_open():
            self.device_handle.quit()

    # -- the axes and their calibration ------------------------------------------------
    def axis_controls(self) -> tuple[str, ...]:
        """The two controls of each of its axes, in :attr:`AXIS_NAMES` order."""
        return tuple(c for name in self.AXIS_NAMES for c in AXIS_CONTROLS[name])

    def load_calibration(self) -> None:
        """Read the axes through the newest calibration file of this controller, if there is one.

        :raises CalibrationError: when a calibration file is malformed, or is not of these axes.
        """
        self.set_calibration(newest(self.device_name))

    def set_calibration(self,
                        calibration_file: tuple[Path, ControllerCalibration] | None) -> None:
        """Read the axes through ``calibration_file`` (its path and its contents), or
        uncalibrated when None.

        :raises CalibrationError: when it does not calibrate exactly this controller's axes.
        """
        if calibration_file is None:
            self.calibration_path, self.calibration = None, None
            return
        path, calibration = calibration_file
        if set(calibration.axes) != set(self.AXIS_NAMES):
            raise CalibrationError(f"{path}: calibrates the axes {sorted(calibration.axes)}, but "
                                   f"{self.device_name!r} has {sorted(self.AXIS_NAMES)}")
        self.calibration_path, self.calibration = path, calibration

    def require_calibrated_axes_for(self, required_controls: frozenset[str]) -> None:
        """Refuse ``required_controls`` that include a control of an axis with no calibration.

        :raises CalibrationError: naming the controller and the folder its calibration is read from.
        """
        if self.calibration is not None or not required_controls & {*self.AXIS_NAMES,
                                                                     *self.axis_controls()}:
            return
        raise CalibrationError(f"no calibration of {self.device_name!r} in {calibrations_dir()}, "
                               "and its stick controls are required")

    def status(self) -> str:
        """One line: the controller, and the calibration its axes are read through."""
        if not self.AXIS_NAMES:
            return f"{self.name}: {self.device_name!r}"
        if self.calibration is None:
            return f"{self.name}: {self.device_name!r}; axes UNCALIBRATED"
        axes = ", ".join(f"{name} {axis.on:.2f}/{axis.off:.2f}"
                         for name, axis in self.calibration.axes.items())
        return f"{self.name}: {self.device_name!r}; {axes} ({self.calibration_path})"

    def record(self) -> dict[str, Any]:
        """The controller, its calibration file and that file's contents; both None uncalibrated."""
        if self.calibration is None:
            return {"input": self.name, "device_name": self.device_name,
                    "calibration_file": None, "calibration": None}
        return {"input": self.name, "device_name": self.device_name,
                "calibration_file": str(self.calibration_path),
                "calibration": self.calibration.record()}

    def set_stick_reversal_ms(self, ms: float) -> None:
        """A side of a stick axis that would be pressed within ``ms`` of the other side's
        release is not pressed, until it is let go; 0 presses it as any other.

        For a stick that reports a push the other way when it is let go of (the Current
        Designs 932 at BC: a full left for 12 to 50 ms after a push to the right, at times
        the right again after it), which a turn-based game takes for a move. A hand does not
        reverse a stick that fast: the soonest of the runs it was measured in was 140 ms.
        """
        self._reversal_ms = float(ms)
        self._not_pressed.clear()

    # -- for a subclass's handle() -----------------------------------------------------
    def _pull(self, name: str, value: float, on: float, off: float) -> list[InputEvent]:
        """Press ``name`` once its ``value`` reaches ``on``, release it under ``off``."""
        if value >= on:
            return self._press(name)
        if value < off:
            return self._release(name)
        return []

    def _move_axis(self, axis_name: str, raw_value: float) -> list[InputEvent]:
        """Take a raw value of an axis: set the axis's value (-1..1) and each side's (how far
        it is pushed that way, 0..1), and press or release each side by its value.

        An uncalibrated axis keeps only its raw value: no value, nothing pressed.
        """
        self._raw_values[axis_name] = raw_value
        if self.calibration is None:
            return []
        axis: AxisCalibration = self.calibration.axes[axis_name]
        value = axis.value(raw_value)
        negative, positive = AXIS_CONTROLS[axis_name]
        self._set(axis_name, value)
        self._set(negative, max(0.0, -value))
        self._set(positive, max(0.0, value))
        if not self._reversal_ms:
            return (self._pull(negative, -value, axis.on, axis.off)
                    + self._pull(positive, value, axis.on, axis.off))
        # The releases first: a value that jumps from one side to the other lets go of the
        # first side before the second is looked at.
        now = time.perf_counter()
        sides = ((negative, -value, positive), (positive, value, negative))
        events: list[InputEvent] = []
        for side, pushed, _ in sides:
            if pushed < axis.off and (side in self._held or side in self._not_pressed):
                self._let_go[side] = now
                self._not_pressed.discard(side)
                events += self._release(side)
        for side, pushed, other in sides:
            if pushed >= axis.on and side not in self._held and side not in self._not_pressed:
                if now - self._let_go.get(other, -1e9) < self._reversal_ms / 1000.0:
                    self._not_pressed.add(side)   # the stick's own push, on its way back
                else:
                    events += self._press(side)
        return events
