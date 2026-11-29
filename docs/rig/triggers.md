# Triggers and sync

The rig file's `triggers` say how every run on the rig starts, with the scanner or the recording. They also say which **codes** the run sends to a MEG or EEG recording while it plays. They name the line that carries these codes. This page shows how to write them for your rig, and what the console says about them. It also shows how to read the codes back in a recording.

Every key of the section is optional, and takes the default that the tables below give. A key that the section does not know is refused.

## How a run starts

Every run first waits for the experimenter's RETURN. `triggers.sync.mode` says what happens next:

| `sync.mode` | After RETURN, the run | For |
|---|---|---|
| `wait` | waits for the key the scanner's trigger box types at every volume, `sync.key` (default `EQUALS`), and starts at the first one | fMRI |
| `send` | sends the start code, `codes.scanner_start`, on the trigger line, waits `sync.delay` seconds (default 0) for the recording to come up, then starts | a MEG or EEG recording that starts from its trigger input |
| `none` | starts at once | a behavioural session, a mock rig |

The figure shows the three, and the codes a run sends on a trigger line ([The codes](#the-codes)).

![wait: after RETURN, the run waits for the scanner's key, then starts. send: after RETURN, it sends the start code and waits sync.delay, then starts. none: it starts at RETURN. The codes: scanner_start (send only), task_start at 0 s, episode_start, a code at each frame's flip, task_stop at the end.](../images/start.svg)

The run's clock starts at that moment, the trigger. Every time in its logs is counted from it ([Timing](../data/timing.md)). `sync.key` is a keyboard key's name as a curriculum writes it, `EQUALS` for `=` or `5` ([Controllers and calibration](controllers.md#control-names)). `send` needs a trigger line, and is refused with the `null` backend.

Which of these a rig needs depends on how it is connected, not on its modality:

| The rig | `sync.mode` | `backend` |
|---|---|---|
| the scanner's trigger box types a key at every volume | `wait` | `null` |
| the recording starts when the stimulus computer sends a code | `send` | a trigger line |
| the recording is started by hand, and the stimulus computer gets the scanner's key | `wait` | a trigger line |
| nothing is connected | `none` | `null` |

## The trigger line

`triggers.backend` is the line the codes go out on:

| `backend` | The line | Its settings | Package |
|---|---|---|---|
| `null` | none: no code is sent (the default) | | |
| `serial` | a serial or USB-serial port: each code is one byte, at 115200 baud | `port`: `/dev/ttyUSB0`, `/dev/ttyACM0`, `COM3`... | pyserial |
| `parallel` | a parallel port, whose eight lines hold each code | `port`: `/dev/parport0`...; `pulse_ms` | pyparallel |
| `hid` | the digital port of a USB box wired to the trigger input, for a computer with no parallel port (a Mac); it holds each code like a parallel port | `hid_device`: `mcc-1208fs`, a Measurement Computing USB-1208FS (the default); `port`: its digital port, `A` or `B`; `pulse_ms` | hidapi |
| `dlpio8` | a DLP-IO8 or DLP-IO8-G on a USB-serial port, which holds eight lines; it sets a code's lines one after the other, within one write | `port`; `pulse_ms` | pyserial |
| `megttlbox` | NeuroSpin's MEG TTL box, an Arduino on a USB-serial port, which holds eight lines. Opening it waits 2 s for the Arduino to restart; with firmware that cannot set the eight lines at once, it sets them in two steps, and the console says so | `port`; `pulse_ms` | pyserial |
| `lsl` | a Lab Streaming Layer marker stream on the network (type `Markers`, one `int32` channel), for the recording software to record | `lsl_stream_name` (default `neuroimagym`) | pylsl |

The packages are the `triggers` extra: name it in your `uv sync` line with every other extra you use ([Installation](../setup/install.md)). A run opens its line before the participant's screen opens. A missing package, a missing port, or a box that does not answer stops the run there. The message gives the cause.

Some trigger lines hold their value: `parallel`, `hid`, `dlpio8` and `megttlbox`. On these, a code sent between game blocks stays on the lines for `pulse_ms` milliseconds (default 10). Then the run clears the lines. Inside a block, the next frame code replaces it. On `serial` and `lsl`, each code is one event, and nothing is cleared.

TODO: confirm whether `dlpio8` and `megttlbox` have been tested on their hardware; the README says they have not.

## The codes

A trigger input reads its lines as one number. Two codes sent within one sample of each other are read as one. So no two kinds of code share a bit:

| Code | When it is sent | Default |
|---|---|---|
| `scanner_start` | with `sync.mode` `send`: the start code, after RETURN and before the trigger | 64 |
| `task_start` | at the trigger, when the run's clock starts | 8 |
| `episode_start` | on the flip of each episode's first frame | 32 |
| frame | on the flip of each game frame, counting through the low `frame_bits` bits, never 0 | `frame_bits` 3: 1 to 7 |
| `task_stop` | when the run ends, however it ends | 16 |

A code sent while a frame code is on the lines is combined with it. For example, `task_stop` on frame code 5 reads 21, 16 plus 5. You can still identify both codes. The codes are set under `triggers.codes`. A scheme is refused when two codes share a bit, or a code overlaps the frame bits. It is also refused when a code is not between 1 and 255.

| Setting | What it does | Default |
|---|---|---|
| `on_frame` | send a frame code on every game frame | `true` |
| `frame_every` | send it on every N-th frame only, for a line or a recording too slow for every frame | `1` |
| `on_episode_start` | send `episode_start` | `true` |

The frame codes mark where each frame begins in the recording. Each frame's own number is in the block's logs. On a line that holds its value, each frame code lasts until the next: one frame, or `frame_every` frames. Given the rig's `rig_measurement.recording_hz`, the rig measurement checks each frame code. A frame code must last two samples of the recording ([Measuring the rig](measure-the-rig.md)). Raise `frame_every` when it does not.

The run logs every code it sends, with the time it went out. The run's manifest lists the start, episode and stop codes on the run's clock ([Output and data format](../data/output.md)).

### Marking the response buttons instead of the frames

With `"on_frame": false`, `codes.inputs` gives each of the participant's buttons a bit of its own. The bit stays on the lines for as long as the button is held. So each button press and release is an edge on that button's own line. The buttons are marked this way on every screen of the run:

```jsonc
"triggers": {
  "sync": {"mode": "send", "delay": 0.0},
  "backend": "serial", "port": "/dev/ttyUSB0",
  "on_frame": false,
  "codes": {"inputs": {"CONTROLLER_BUTTON_A": 1, "CONTROLLER_BUTTON_B": 2}}
}
```

A line has eight bits, and the other codes take four. So a rig marks frames or buttons, never both. Each button's code is one bit, which no other button or code has. The button must be a control of the rig's `inputs`. It must be neither an experimenter's key nor the scanner's `sync.key`. A code sent while buttons are held is combined with their bits. The rig form's Triggers step has a table for them, shown when frame codes are off.

## Presets and examples

The rig form's Triggers step offers a preset for each common kind of rig. Pick one, press **Apply**, then adjust it ([Making a rig file](make-a-rig.md)). Each preset sets `sync.mode` and `backend` explicitly. Written by hand, in the rig file:

An fMRI rig whose trigger box types `=` at every volume:

```jsonc
"triggers": {"sync": {"mode": "wait", "key": "EQUALS"}, "backend": "null"}
```

A MEG or EEG rig whose recording starts from the trigger line, with codes over a serial port:

```jsonc
"triggers": {
  "sync": {"mode": "send", "delay": 0.0},
  "backend": "serial", "port": "/dev/ttyUSB0",
  "codes": {"frame_bits": 3, "task_start": 8, "task_stop": 16, "episode_start": 32, "scanner_start": 64}
}
```

The same on a computer with no parallel port, through port A of a Measurement Computing USB-1208FS:

```jsonc
"triggers": {"sync": {"mode": "send", "delay": 0.0}, "backend": "hid", "hid_device": "mcc-1208fs", "port": "A"}
```

A behavioural rig, with no scanner:

```jsonc
"triggers": {"sync": {"mode": "none"}, "backend": "null"}
```

## What the console says

A run says what its triggers will do before anything is shown, and again when it waits for RETURN:

```text
triggers: wait for scanner key 'EQUALS' | no trigger codes sent (backend null) | NOT SET: sync.mode, backend
```

A `triggers` section that leaves out `sync.mode` or `backend` still runs, with the default. The default is to wait for `EQUALS`, and to send no codes. The console line then ends with `NOT SET` and the settings left out. The manifest records them too (`defaulted`). On an acquisition rig, `NOT SET` means the rig file is incomplete: stop, and set them in the rig form. After RETURN, the console says when the run waits for the scanner's key, or starts the recording.

`--dummy-trigger` skips the waits for RETURN and for the scanner's key. The run says so on the console, and the manifest records it. The switch is for tests, never for an acquisition ([Principles and recommendations](../overview/principles.md)).

## Test the line

- In the rig form's Triggers step, press **Test: send the run start code**. It opens the line as a run would, and sends `task_start` once. Check that the recording shows it.
- The rig measurement's triggers test lists this computer's trigger outputs. It sends every line alone, and then every code of the rig's scheme. On a rig that waits for the scanner, it counts the scanner's pulses ([Measuring the rig](measure-the-rig.md)).

## When it fails

A trigger line that does not open stops the run before the participant's screen opens, and says why. The cause can be a package not installed, no port set, or a box unplugged or not answering. On Linux, it can also be a port that the run has no permission to open. Each message, and what to do about it, is in [Troubleshooting](../troubleshooting.md).
