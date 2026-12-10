# Controllers and calibration

A rig lists the participant's input devices under `inputs`. Every key, button and stick direction of those devices is a named control, and a curriculum maps controls to actions by these names. Buttons need nothing more, but a controller's sticks are calibrated on the computer they are used on.

## The input devices

| In `inputs` | The device | Its controls |
|---|---|---|
| `keyboard` | the keyboard, and anything that types keys: a button box in a key mode, the scanner's trigger box | every key |
| `xbox_controller` | a controller SDL has a mapping for: Xbox, PlayStation, 8BitDo... | its buttons, its two triggers, its two sticks |
| `current_designs_gamepad3` | a Current Designs GMPD3 on its 932 interface in joystick mode | four face buttons, two index-finger buttons, one stick |

Every rig lists the `keyboard`, because the experimenter starts and stops runs on it: a rig file without it is refused, and the rig form keeps it ticked. A controller the rig lists must be plugged in when a run starts, or the run does not start. A plugged-in joystick that the rig does not list is ignored, and the console and the manifest say so.

A controller that SDL has a mapping for is read through that mapping, because its raw button numbers change with the operating system and the connection. The GMPD3 has no mapping, so it is read by its own button numbers. A joystick counts as the GMPD3 when SDL does not take it for a game controller and it has at least six buttons and two axes. In the 932 interface's keyboard mode, the GMPD3 types keys and so is the keyboard. List its keys under the rig's `response_keys` ([The rig file](rig-file.md#the-settings)).

## Control names

A control has one name, the same on every device that has it, after pygame's constant for it. The full list is [`humans/inputs/control_names.py`](https://github.com/hyruuk/neuroimagym/blob/main/humans/inputs/control_names.py).

| Control | Its name | Its value |
|---|---|---|
| a keyboard key | pygame's constant without its `K_`, in capitals: `UP`, `SPACE`, `A`, `5`, `EQUALS`, `KP_PLUS` | whether it is held |
| a controller button | `CONTROLLER_BUTTON_A`, `CONTROLLER_BUTTON_B`, `CONTROLLER_BUTTON_X`, `CONTROLLER_BUTTON_Y`, the shoulders, the D-pad, the sticks' clicks | whether it is held |
| a trigger | `CONTROLLER_AXIS_TRIGGERLEFT`, `CONTROLLER_AXIS_TRIGGERRIGHT`; held past half its travel (on the GMPD3, a button) | how far it is pulled, 0 to 1 |
| one side of a stick axis | `CONTROLLER_AXIS_LEFTX_LEFT`, `CONTROLLER_AXIS_LEFTX_RIGHT`, `CONTROLLER_AXIS_LEFTY_UP`, `CONTROLLER_AXIS_LEFTY_DOWN`, and the right stick's | how far the stick is pushed that way, 0 to 1 |
| a whole stick axis | `CONTROLLER_AXIS_LEFTX`, `CONTROLLER_AXIS_LEFTY`, `CONTROLLER_AXIS_RIGHTX`, `CONTROLLER_AXIS_RIGHTY` | where the stick is, -1 to 1 |

- **A side of a stick is a button.** It is pressed once its value reaches the axis's `on` threshold and released under its `off` threshold, both taken from the axis's calibration. Nothing ties one axis to the other, so a push between two directions holds both, as two arrow keys held together do, and the curriculum says what the pair means.
- **A whole stick axis is never pressed.** Its value is where the stick is, and it only sets one dimension of a continuous action ([Curriculum format](../reference/curriculum.md)): a curriculum that waits for it to be pressed is refused.
- **The same names on every controller.** The GMPD3's controls have the names that an Xbox controller gives the same places. Its four face buttons are `A`, `B`, `X` and `Y`, its two index-finger buttons are the triggers, and its stick is the left stick. A curriculum written for the GMPD3 therefore plays as it is on an Xbox controller, which has all of the GMPD3's controls.

`nigym gamepad` names each control as you press it, which makes it the quickest way to see which button has which name.

## The experimenter's keys

Some keys of the keyboard are the experimenter's. No curriculum may bind them, in a game phase, a menu, a message or a survey: a curriculum that does is refused before the run starts.

| Key | What it does |
|---|---|
| RETURN | starts a run, and the rig measurement |
| ESCAPE | with CTRL held, stops a run and keeps what was recorded; alone, it does nothing, so a single stray button press cannot end a run |
| F1 to F12, LSHIFT, RSHIFT, LCTRL, RCTRL, LALT, RALT | kept free for the experimenter |

On a rig that waits for the scanner, a curriculum that binds the scanner's trigger key, the key its trigger box types at every volume, is refused too ([Triggers and sync](triggers.md)).

## Calibrate a controller

A stick neither rests at 0 nor travels as far one way as the other, and its centre moves between sessions. A calibration therefore measures each stick axis on the computer that uses it: where the axis rests, how far it travels each way, and how far its centre drifts. Calibrate a controller with sticks once when you make the rig. Calibrate again for a new controller, or when a stick feels wrong.

1. Plug the controller in, and open the calibration window on the controllers of the rig:

    ```bash
    uv run nigym gamepad --rig configs/<team>/rigs/<rig>.json
    ```

    It opens on the first plugged-in controller of a kind the rig lists, or on any controller without `--rig`. The rig form's **Calibrate controller...** opens the same window.

2. Press **Calibrate**, and follow the screen. It waits on the controller at every step, never on a clock:

    1. Take your hands off the controller until every axis is still.
    2. Roll each stick round its edge, pushed to its stop, until every dot of the ring is lit.
    3. Let go, hands off, until every axis is still again.
    4. Push each stick each way, and press each button, as the screen asks, each twice in a row. A wrong one is named, and asked for again.

3. The window says `calibrated:` and the new file's name, and reads the controller through this file from then on. Push the sticks, and watch each side press and release.

Cancel, or ESC, stops the calibration, and nothing is written. The keyboard does nothing else in this window, so that a program that makes a controller type keys cannot drive it. The rig measurement's controls test also calibrates each controller with sticks, before it asks for the controls ([Measuring the rig](measure-the-rig.md)).

### Tune a stick

The window plots the axis shown against its thresholds, with its value, its raw value and where it rests, and a lane for each side that lights while that side is pressed. Pick the axis with its button. Move its `on` (pressed from) and `off` (released under) with **-** and **+**; the change applies at once. **Save** writes the calibration with the tuning as a new file, which names the file it came from (`tuned_from`); that file stays as it was. The window reloads by itself when a calibration is added or the one in use changes. All the options: [Commands](../reference/cli.md#nigym-gamepad).

## Where calibrations are kept

Each calibration is a new file in this computer's calibrations folder, one per controller per measurement, never written over another:

```text
~/.config/neuroimagym/pads/<controller>_<YYYYmmdd-HHMMSS>.json   the calibration
~/.config/neuroimagym/pads/<controller>_<YYYYmmdd-HHMMSS>.csv    the recording it was fitted from
```

The folder is `$XDG_CONFIG_HOME/neuroimagym/pads/` when `XDG_CONFIG_HOME` is set. It lives outside the repository because it describes this computer's controller, not the task. Calibrate on each computer, and never copy another computer's files.

- A run reads the newest file of each controller it opens, by the file's time, and names it on the console and in the manifest. To read a controller through another file, give the file to the run with `--calibration <file>`, once per controller ([Commands](../reference/cli.md#nigym-play)).
- When a curriculum maps a stick control, the stick's controller needs a calibration on this computer, or the run refuses to start. A curriculum that maps no stick control needs no calibration, and an axis with no calibration presses nothing.
- A calibration is never applied to another kind of controller: a run refuses a file whose axes are not the controller's.

A calibration file holds, for each stick axis, four raw values (where the axis rests, its two stops, and how far its centre drifted from cold) and two thresholds, as fractions of its travel:

```json
{"format": 1, "device": "Current Designs, Inc. 932", "tuned_from": null, "made": "2026-10-21T14:15:00+00:00",
 "axes": {"CONTROLLER_AXIS_LEFTX": {"rest": -0.16, "low": -0.526, "high": 0.995, "drift": 0.075, "on": 0.5, "off": 0.3},
          "CONTROLLER_AXIS_LEFTY": {"rest": -0.013, "low": -0.683, "high": 0.867, "drift": 0.006, "on": 0.5, "off": 0.3}}}
```

Each side of an axis is scaled by its own travel, so that each stop reads 1. A value within `drift` of rest reads 0, so that a released stick reads 0.

If a controller has no file in the folder, a run reads `~/.config/fmri-gym/pads/`, the folder of versions before 0.2.0, and says so on the console: copy the files to `~/.config/neuroimagym/pads/`. Each new calibration is also copied to that folder, under the same name. Other programs read a controller's newest calibration there (DBP_MEG's tasks do), so keep its files.

## When it fails

A run stops with a message when a controller is not plugged in, when a stick was never calibrated on this computer, or when a calibration is of other axes or of another format. Each message, and what to do about it, is in [Troubleshooting](../troubleshooting.md).
