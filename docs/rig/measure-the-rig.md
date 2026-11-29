# Measuring the rig

The **rig measurement** tests what a rig really does. It uses the same window, trigger line, sound output and input devices as the rig's runs. It tests whether frames lock to the screen's refresh, and whether every trigger code goes out. It tests whether every response control arrives, and when light and sound reach the participant. At the end, you have a report with a verdict per test. The data root's table of rig measurements gets a new row. The measured latencies are filed beside the rig file.

It is not a run: no participant plays, and no curriculum is played. The code fixes how long each test lasts. The rig file says what is tested, and with what.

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

Each measurement says on the screen what it does while it does it, then its verdict. At the end the screen lists every test's verdict, and the console names the report. CTRL+ESCAPE stops the measurement, and what it measured so far is filed. While the controls test asks for controls, CTRL+ESCAPE skips the controls left, and they fail.

The rig form's last step runs the same measurements once the rig file is saved ([Making a rig file](make-a-rig.md)). `--measurements display,frames` names the measurements to take, instead of the window. Without the `gui` extra or a screen for the window, the command takes every measurement. A rig file that is missing or invalid opens the rig form first. A rig file that says nothing of its triggers opens the form on its Triggers step. The form saves the answer in the rig file. Trigger settings are never left to a default. Without the form, the measurement stops and says what the rig file lacks. All the options: [Commands](../reference/cli.md#nigym-rig).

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

A test that does not apply to the rig is reported as *not run*, with the reason. For example, a rig with no photodiode has no photodiode test. Every measurement runs whichever test fails, so one failure hides none of the others.

| Measurement | Test | It fails when |
|---|---|---|
| `display` | display | flips are not locked to the screen's refresh |
| `frames` | frames | a test pattern, paced as a game block is, at 60 and 30 frames per second and at the rig's own `frame_rates`, loses a frame, shows one a refresh late, or resets its pacing; or its frame codes do not mark every frame in their cycle, or, given the rig's `recording_hz`, last less than two samples of the recording |
| `triggers` | triggers | the trigger line does not open; over LSL, the codes do not read back as sent; or, on a rig that waits for the scanner, the pulses do not come (none for a minute) or come irregularly (missed or doubled). This computer's trigger outputs are listed first; then every line alone, and every code, is sent: over a serial, parallel or HID line, check them in the recording |
| `controls` | controls | a controller's calibration is stopped before it finishes, a response key is not read back as itself, or a control or response key is not pressed when the screen asks for it. Each controller with sticks is calibrated first, and later runs read the calibration it writes ([Controllers and calibration](controllers.md)) |
| `photodiode` | photodiode | the photodiode misses a flash, or sees only the flashes that carry a click (it hears the sound). With the diode read in the MEG or EEG recording, the verdict is *offline*: match it to the frame codes there |
| | audio | a click, played through the rig's sound output on every other flash, never reaches the sound card's output, or a microphone at the ear misses one; not run when the rig's `has_audio` is `false` |

The verdicts are *pass*, *fail*, *offline* (read in the recording) and *not run*. Every verdict except a pass says why.

## When a test fails

Note it in the session's notes, which test and what it said, and go on. A fault serious enough to spoil the data stops the run by itself. Before the participant's screen opens, a run checks its monitor. It also opens its trigger line, its sound output and its input devices. It refuses to start when one of these fails ([Troubleshooting](../troubleshooting.md)). A trigger line that does not open fails the triggers test, and the other measurements run without codes. Fix the cause before the next acquisition.

`--measure` exits with status 1 when a test failed or did not finish, and 0 otherwise.

## Where the results are filed

Each rig measurement is filed like an empty-room recording, which MEG-BIDS files under `sub-emptyroom`. It goes in the rig's data root, as the next session of `sub-rig`:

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

When the rig measurement measured a latency, it also files the result beside the rig file. The file is `configs/<team>/rigs/measured/<rig>-<n>.json`, where `n` is one more than the last one's. The file holds three latencies. The first is from a flip to its light on the screen. The second is from a flip to its sound at the sound card's output. The third is from the sound card's output to the ear. Each latency is a median, a spread and a count. A latency is `null` where it could not be measured, or where its test failed. The file also holds every measurement's numbers, the rig file as it played, the software and the machine. It describes this computer's hardware, so git ignores it. A run says on the console when its rig has nothing measured beside it.

The first command files rig measurements again with this version: their reports and the data root's table. The second stacks every rig measurement under several data roots into one table:

```bash
uv run nigym rig report <data_root>/sub-rig/ses-<NNN>/beh/<folder>
uv run nigym rig pool data/ <another data root> --out rigmeasurements.tsv
```

`rig report` rebuilds the table of the data root `data`, unless `--data-root` names another. `rig pool` writes to the console without `--out` ([Commands](../reference/cli.md#nigym-rig-report)).

## The measurement equipment

The rig file's `rig_measurement` says what the rig's timing is measured with. The rig form's Rig measurement equipment step sets it.

| Field | What it is | Default |
|---|---|---|
| `photodiode` | how the photodiode is read: `none`, the rig has none; `soundcard`, on this computer's sound-card input, the offset measured on the spot; `recording`, by the MEG or EEG recording beside the trigger codes, matched afterwards | `none` |
| `input_device` | the sound-card input the photodiode, and the microphone, are plugged into: an index or a name | the default input |
| `has_mic` | a microphone at the participant's ear on the sound card's second input, which times when the sound is heard; needs `"photodiode": "soundcard"` | `false` |
| `recording_hz` | the MEG or EEG recording's sampling rate: the frame test checks that each frame code lasts two samples | `null`: not checked |
| `frame_rates` | the frame rates the rig's games play at, in frames per second, tested besides 60 and 30 | `[]` |

A rig whose photodiode is read also needs a `photodiode_patch`, the square under the diode ([The settings](rig-file.md#the-settings)).

## The photodiode and the flip-to-photon offset

A run stamps a flip time on each frame. This is when the computer handed the frame to the screen ([Timing](../data/timing.md)). The light leaves the screen some time later. The delay comes from the depth of the graphics card's queue, the panel's response and any compositor. That **flip-to-photon offset** is constant for a computer and a monitor. Only a photodiode on the screen sees it. Measure it once per rig, and subtract it from the flip times in the analysis.

The rig's `photodiode_patch` puts a square under the diode in every run. The square alternates between white and black from one game frame to the next. This makes each game frame's flip an edge in the diode's signal. The rig measurement flashes the same square:

- read on this computer's sound card (`soundcard`), the measurement reports the offset itself;
- read by the MEG or EEG recording (`recording`), each white flash carries a frame code. Match the codes to the diode's edges in the recording, with `match_edges(trigger_times, edge_times)` from [`humans/standalone/photodiode.py`](https://github.com/hyruuk/neuroimagym/blob/main/humans/standalone/photodiode.py).

The photodiode task measures the offset on its own, with the trigger line of a rig file:

```bash
uv run python -m humans.standalone.photodiode --fullscreen --monitor <monitor> --rig configs/<team>/rigs/<rig>.json   # the diode into the MEG or EEG
uv run python -m humans.standalone.photodiode --fullscreen --monitor <monitor> --audio                             # the diode into this computer's sound card
uv run python -m humans.standalone.photodiode --fullscreen --monitor <monitor> --audio --audio-click --mic         # and a microphone at the ear, on input 1
```

Give it the participant's monitor, the rig's `screen.monitor`: the offset is that monitor's own. `--audio-click` also plays a click on every other white flash, through the sound output that the runs use. It times when each click leaves the sound card. With `--mic`, it also times when the microphone hears each click. `--list-audio-devices` lists the sound-card inputs, and `--audio-device` picks one. The task writes `data/photodiode_<date>-<time>/`: `photodiode.npz`, each flash's flips, code and click, and `photodiode.json`, its settings and the offsets.
