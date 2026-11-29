# Measuring the rig

The **rig measurement** tests what a rig really does, with the same window, trigger line, sound output and input devices as the rig's runs. It checks whether frames lock to the screen's refresh, whether every trigger code goes out and every button press arrives, and when light and sound reach the participant. Each rig measurement writes a report with a verdict per test, adds a row to the data root's table of rig measurements, and files the latencies it measured beside the rig file.

It is not a run: no participant plays, and no curriculum is played. How long each test lasts is fixed in the code, while what is tested, and with what, comes from the rig file.

## Run it

1. Place the photodiode on the rig's photodiode square, if the rig has one. Place the microphone at the participant's ear, if the rig has one. Have the participant's input device ready.
2. Start the short measurement before a session, or the long one when the rig is new or has changed:

    ```bash
    uv run nigym rig --rig configs/<team>/rigs/<rig>.json --measure          # short: under a minute
    uv run nigym rig --rig configs/<team>/rigs/<rig>.json --measure --long   # long: about 25 minutes
    ```

3. A window lists the measurements, each ticked. Untick a measurement that you cannot take now. For example, untick the controls measurement when the participant's input device is not there. An unticked measurement is reported as not run, and fails nothing. Press **Start**.
4. The screen says that this is a rig measurement and what to have ready. Press RETURN.
5. Follow the screen. Press each control that it asks for on the participant's input device. On a rig that waits for the scanner, the screen asks for the scanner's pulses. Then start a sequence, or switch the trigger box to its test mode.

Each measurement says on the screen what it is doing, then gives its verdict. At the end, the screen lists every test's verdict and the console names the report. CTRL+ESCAPE stops the measurement and files what it has measured so far. While the controls test is asking for controls, CTRL+ESCAPE skips the ones left instead, and they fail.

The rig form's last step runs the same measurements once the rig file is saved ([Making a rig file](make-a-rig.md)). `--measurements display,frames` names the measurements to take instead of showing the window, and without the `gui` extra or a screen for the window, the command takes every measurement. A rig file that is missing or invalid opens the rig form first. One that says nothing of its triggers opens the form on its Triggers step, and the answer is saved in the rig file: trigger settings are never left to a default. Without the form, the measurement stops and says what the rig file lacks. All the options: [Commands](../reference/cli.md#nigym-rig).

## Short and long

| | Short | Long (`--long`) |
|---|---|---|
| When | before each session, to show that today's rig is the one that was measured | once per rig, and again after any change of hardware, driver or operating system |
| How long | under a minute, most of it pressing the buttons | about 25 minutes |
| Frames | each frame rate for a few seconds | each frame rate for a minute, idle and then with every processor core busy, and two more rates |
| Scanner pulses, on a rig that waits for the scanner | three | every pulse for 10 minutes after the first: run a sequence that long |
| Photodiode and sound | a few flashes | hundreds of flashes: the offsets to a fraction of a millisecond, and their drift |
| Filed as the task | `rigMeasurement` | `rigMeasurementLong` |

The numbers are in [`humans/standalone/rig_setup/measure.py`](https://github.com/hyruuk/neuroimagym/blob/main/humans/standalone/rig_setup/measure.py).

## What it tests

A test that does not apply to the rig, such as the photodiode test on a rig with no photodiode, is reported as *not run*, with the reason. Every measurement runs even when another test fails, so one failure hides none of the others.

| Measurement | Test | It fails when |
|---|---|---|
| `display` | display | flips are not locked to the screen's refresh |
| `frames` | frames | a test pattern, paced as a game block is, at 60 and 30 frames per second and at the rig's own `frame_rates`, loses a frame, shows one a refresh late, or resets its pacing; or its frame codes do not mark every frame in their cycle, or, given the rig's `recording_hz`, last less than two samples of the recording |
| `triggers` | triggers | the trigger line does not open; over LSL, the codes do not read back as sent; or, on a rig that waits for the scanner, the pulses do not come (none for a minute) or come irregularly (missed or doubled). This computer's trigger outputs are listed first; then every line alone, and every code, is sent: over a serial, parallel or HID line, check them in the recording |
| `controls` | controls | a controller's calibration is stopped before it finishes, a response key is not read back as itself, or a control or response key is not pressed when the screen asks for it. Each controller with sticks is calibrated first, and later runs read the calibration it writes ([Controllers and calibration](controllers.md)) |
| `photodiode` | photodiode | the photodiode misses a flash, or sees only the flashes that carry a click (it hears the sound). With the diode read in the MEG or EEG recording, the verdict is *offline*: match it to the frame codes there |
| | audio | a click, played through the rig's sound output on every other flash, never reaches the sound card's output, or a microphone at the ear misses one; not run when the rig's `has_audio` is `false` |

The verdicts are *pass*, *fail*, *offline* (read in the recording) and *not run*, and every verdict except a pass says why.

## When a test fails

Note it in the session's notes, which test and what it said, and go on. A fault serious enough to spoil the data stops the run by itself. Before the participant's screen opens, a run checks its monitor and opens its trigger line, sound output and input devices, and it refuses to start if any of them fails ([Troubleshooting](../troubleshooting.md)). A trigger line that does not open fails the triggers test, and the other measurements run without codes. Fix the cause before the next acquisition.

`--measure` exits with status 1 when a test failed or did not finish, and 0 otherwise.

## Where the results are filed

Each rig measurement goes in the rig's data root as the next session of `sub-rig`, just as MEG-BIDS files an empty-room recording under `sub-emptyroom`:

```text
<data_root>/sub-rig/ses-<NNN>/beh/sub-rig_ses-<NNN>_task-rigMeasurement_run-001/
    manifest.json          the rig, each measurement's numbers, and each test's verdict
    <measurement>.npz      each measurement's raw numbers
    report.html            for the people who run the rig: the verdicts, the numbers, charts, and this rig's
                           previous rig measurements, in one file that opens offline
    report.md              the same verdicts and numbers, as text
    rigmeasurement.tsv     one row of fixed columns, for pooling
    rigmeasurement.json    the columns' descriptions and units
<data_root>/rigmeasurements.tsv    every rig measurement filed in the data root, one row each, oldest first
<data_root>/rigmeasurements.json   its columns' descriptions and units
```

The data root's `rigmeasurements.tsv` is rebuilt after every rig measurement, from each one's manifest. A failed rig measurement is filed too, with each failed test and why.

When a rig measurement measures a latency, it also files the result beside the rig file, as `configs/<team>/rigs/measured/<rig>-<n>.json`, where `n` is one more than the last one's. The file holds three latencies: from a flip to its light on the screen, from a flip to its sound at the sound card's output, and from the sound card's output to the ear. Each is a median, a spread and a count, or `null` where it could not be measured or its test failed. The file also holds every measurement's numbers, the rig file as it played, the software and the machine. It describes this computer's hardware, so git ignores it. A run reads the newest of these files and hands its light and ear latencies to each game block, with the delay of the run's own audio output; the block's log keeps them (`block_start`'s `latency`). A game whose timing is part of the play uses them: `stepmania` shifts its music and its arrows so that the beat heard, the arrow seen and a press judged on time fall together. A run says on the console when its rig has nothing measured beside it.

The first command files rig measurements again with this version, rebuilding their reports and the data root's table; the second stacks every rig measurement under several data roots into one table:

```bash
uv run nigym rig report <data_root>/sub-rig/ses-<NNN>/beh/<folder>
uv run nigym rig pool data/ <another data root> --out rigmeasurements.tsv
```

`rig report` rebuilds the table of the data root `data` unless `--data-root` names another; without `--out`, `rig pool` writes to the console ([Commands](../reference/cli.md#nigym-rig-report)).

## The measurement equipment

The rig file's `rig_measurement` says what the rig's timing is measured with, and the rig form's Rig measurement equipment step sets it.

| Field | What it is | Default |
|---|---|---|
| `photodiode` | how the photodiode is read: `none`, the rig has none; `soundcard`, on this computer's sound-card input, the offset measured on the spot; `recording`, by the MEG or EEG recording beside the trigger codes, matched afterwards | `none` |
| `input_device` | the sound-card input the photodiode, and the microphone, are plugged into: an index or a name | the default input |
| `has_mic` | a microphone at the participant's ear on the sound card's second input, which times when the sound is heard; needs `"photodiode": "soundcard"` | `false` |
| `recording_hz` | the MEG or EEG recording's sampling rate: the frame test checks that each frame code lasts two samples | `null`: not checked |
| `frame_rates` | the frame rates the rig's games play at, in frames per second, tested besides 60 and 30 | `[]` |

A rig whose photodiode is read also needs a `photodiode_patch`, the square under the diode ([The settings](rig-file.md#the-settings)).

## The photodiode and the flip-to-photon offset

The flip time that a run stamps on each frame is when the computer handed the frame to the screen ([Timing](../data/timing.md)). The light leaves the screen some time later, delayed by the depth of the graphics card's queue, the panel's response and any compositor. That **flip-to-photon offset** is constant for a computer and a monitor, and only a photodiode on the screen sees it. Measure it once per rig, and subtract it from the flip times in the analysis.

The rig's `photodiode_patch` puts a square under the diode in every run. Because the square alternates between white and black from one game frame to the next, each game frame's flip is an edge in the diode's signal. The rig measurement flashes the same square:

- read on this computer's sound card (`soundcard`), the measurement reports the offset itself;
- read by the MEG or EEG recording (`recording`), each white flash carries a frame code. Match the codes to the diode's edges in the recording, with `match_edges(trigger_times, edge_times)` from [`humans/standalone/photodiode.py`](https://github.com/hyruuk/neuroimagym/blob/main/humans/standalone/photodiode.py).

The photodiode task measures the offset on its own, with the trigger line of a rig file:

```bash
uv run python -m humans.standalone.photodiode --fullscreen --monitor <monitor> --rig configs/<team>/rigs/<rig>.json   # the diode into the MEG or EEG
uv run python -m humans.standalone.photodiode --fullscreen --monitor <monitor> --audio                             # the diode into this computer's sound card
uv run python -m humans.standalone.photodiode --fullscreen --monitor <monitor> --audio --audio-click --mic         # and a microphone at the ear, on input 1
```

Give it the participant's monitor, the rig's `screen.monitor`: the offset is that monitor's own. `--audio-click` also plays a click on every other white flash, through the sound output that the runs use, and times when each click leaves the sound card. With `--mic`, it times when the microphone hears each click too. `--list-audio-devices` lists the sound-card inputs, and `--audio-device` picks one. The task writes `data/photodiode_<date>-<time>/`: `photodiode.npz`, each flash's flips, code and click, and `photodiode.json`, its settings and the offsets.
