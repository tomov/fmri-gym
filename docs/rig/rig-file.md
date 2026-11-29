# The rig file

A **rig** is one set of acquisition equipment. It has a computer and the screen the participant sees, at a known distance. It has the participant's input devices and the path of the sound to their ears. It has the trigger line to the scanner or the MEG, and possibly a photodiode. Its **rig file** describes it once, as JSON, and every run played on the rig reads it.

## One file per setup

The rig file is the one place that holds a rig's settings. Every run on the rig reads it. Other experiment programs on the same rig can read it too. So the screen's size, the viewing distance and the scanner's trigger key each have one value, never copied. Two copies of a setting eventually disagree. A stimulus is then the wrong size in degrees, or a run waits for the wrong key. Nobody notices until the data are analysed.

Every run also files the whole rig. Its manifest keeps the rig as the run read it, with every default written out ([Output and data format](../data/output.md)). To know what a run was recorded on, read its manifest, not the rig file as it is today.

## Where rig files live

```text
configs/<team>/rigs/<rig>.json                one file per rig, committed
configs/<team>/rigs/measured/<rig>-<n>.json   what each rig measurement measured, on this computer only
configs/examples/rigs/<rig>.json              the example rigs
```

The folder is the team, and the file name is the rig. The data record them as the rig's `site` and `rig`. A team usually names its folder after its PI's initials. A team with several rigs names each rig after its place and its equipment.

The `measured/` folder is beside the rig files. It holds what the rig measurements measured on this computer's hardware ([Measuring the rig](measure-the-rig.md)). Git ignores it: it describes one machine, and stays on it.

Make a rig file with `uv run nigym rig` ([Making a rig file](make-a-rig.md)). This command refuses to save a file that a run would refuse. Commit the rig file. Change it through a pull request, so that each change is reviewed and dated.

## The mock rig and the acquisition rig

Keep a mock rig for each acquisition rig. Choose between them on purpose.

| | Mock rig | Acquisition rig |
|---|---|---|
| For | trying a session, developing, training an experimenter | recording |
| Where | any computer | the stimulus computer at the scanner or the MEG |
| Screen | a window | the screen or projector the participant sees, fullscreen, with its measured geometry |
| Devices | the keyboard, or a controller like the participant's | the participant's input devices |
| Triggers | `none`, with the `null` backend | waits for the scanner's key, or sends codes to the MEG or EEG recording |
| Example | `configs/examples/rigs/laptop.json` | `configs/examples/rigs/fmri.json`, `configs/examples/rigs/meg.json` |

A session script names its rig once, on its `RIG=` line ([Session scripts](../sessions/session-scripts.md)). That line is the switch between rehearsal and recording: look at it before every acquisition. A session rehearsed on the acquisition rig away from the scanner waits for a trigger that never comes. A session recorded on the mock rig has no usable timing.

!!! warning "An acquisition rig must match real acquisition conditions"
    Make it and measure it on the stimulus computer at the scanner. Everything must be as it is during a recording:

    - the real projector or screen, fullscreen, at its real resolution;
    - the geometry measured from the participant's position: the image's size, and its distance from their eye. In a scanner, this distance goes through the mirror;
    - the real input devices, and the trigger line connected. The line is the scanner's trigger box typing its real key, or the MEG or EEG trigger input;
    - the photodiode taped where it will be;
    - the computer's own display, sound and power settings.

    Stimuli are sized in degrees, runs wait for the trigger, and frames are timed from these settings. An acquisition rig that is only "close enough" produces data that are wrong in ways nobody notices.

## Notes and settings

A rig file holds two kinds of field:

- **Notes** describe the rig for a human reader. They give the PI, the modality, the monitor or projector, the photodiode, the sound path, the trigger hardware. They are filed with every run and pooled with the rig measurements.
- **Settings** say how every run on the rig is played. They set the screen, the input devices, the sound, the data folder and the fixations. They also set the triggers, the square under the photodiode and the measurement equipment.

Programs read settings, never notes. A program could parse a size, a key or a port out of free text. Such a program would break on the next rig that words it differently.

Every key is optional, and a key left out takes its default (the tables below). The screen's `geometry` is the exception: it has no default. A rig file without it says nothing of the screen's size in degrees. A key the tables do not list is refused, and so is a value of the wrong kind.

## An example

This acquisition rig is for an MRI scanner whose trigger box types `=` at every volume. The participant answers on a Current Designs GMPD3:

```json
{
  "pi": "AB",
  "modality": "fmri",
  "monitor": "MR-compatible LCD screen, 1920x1080, 120 Hz",
  "photodiode": "none",
  "audio_path": "sound card -> MR-safe insert earphones",
  "trigger_hardware": "trigger box typing = at each volume",
  "notes": "",
  "screen": {"size": "1024x768", "is_fullscreen": true, "monitor": 1, "has_vsync": true,
             "geometry": {"width_cm": 70.8, "height_cm": 39.8, "distance_cm": 120}},
  "inputs": ["keyboard", "current_designs_gamepad3"],
  "has_audio": true,
  "data_root": "data",
  "start_fixation": 10,
  "end_fixation": 10,
  "triggers": {"sync": {"mode": "wait", "key": "EQUALS"}, "backend": "null"}
}
```

## The notes

| Field | What it is |
|---|---|
| `site` | the team: the folder its rigs are in. Taken from the file's place; written in the file, it must say the same |
| `rig` | the rig: the file's name. Taken from the file's place; written in the file, it must say the same |
| `pi` | the PI's initials, 2 to 4 capital letters |
| `modality` | `fmri`, `meg`, `eeg` or `behav` |
| `monitor` | the monitor or projector, make and model, and its settings that matter |
| `photodiode` | the photodiode, make and model, and where it is plugged in |
| `audio_path` | from the sound card to the ear: amplifier, tubes, headphones |
| `trigger_hardware` | the trigger box, port or scanner interface |
| `notes` | anything else |

`site` and `rig` are letters, digits, `_` and `-`. A note that is written may not be empty, except `notes`. The rig form and every run warn when an `fmri`, `meg` or `eeg` rig has no start fixation. They also warn when it has no end fixation.

## The settings

| Field | What it is | Default |
|---|---|---|
| `screen.size` | the canvas every screen is drawn on, `"<width>x<height>"` in pixels: the window's size or, in fullscreen, scaled up to fill the monitor at the monitor's own resolution and refresh rate, its shape kept, with black bars where the shapes differ | `"1024x768"` |
| `screen.is_fullscreen` | fullscreen, or a window | `true` |
| `screen.monitor` | the monitor the participant sees, by index, 0 the first | `0` |
| `screen.has_vsync` | lock flips to the monitor's refresh | `true` |
| `screen.geometry` | `width_cm` and `height_cm`, the image as a ruler measures it on the screen (a projector's projected image, a monitor's lit area), and `distance_cm`, from the participant's eye to it (in a scanner, through the mirror); a degree of visual angle follows from them | none |
| `inputs` | the rig's input devices, by name (`keyboard`, `xbox_controller`, `current_designs_gamepad3`), the keyboard always among them ([Controllers and calibration](controllers.md)) | `["keyboard"]` |
| `response_keys` | the keyboard keys an input device types by itself (a button box in a key mode), each with what it stands for: `{"1": "index finger"}`. Listing a key binds nothing: a curriculum that uses it names it like any key. The rig measurement asks for each | none |
| `has_audio` | play the games' sound; `false` mutes every block on the rig, whose sound is still logged | `true` |
| `data_root` | the folder the runs' data go to, as `<data_root>/sub-<label>/ses-<NNN>/beh/<run>/`; a relative folder is read from where the run is started, the repository's root | `"data"` |
| `start_fixation`, `end_fixation` | seconds of fixation cross every run shows right after the trigger and at its end, outside its curriculum: the recording's baseline (fMRI: 10 each, for the haemodynamic lag; MEG and EEG: a few seconds); `null` for none | none |
| `triggers` | how a run starts, and which codes the recording gets, over which line: `sync` (`mode`, `key`, `delay`), `backend`, `port`, `hid_device`, `lsl_stream_name`, `pulse_ms`, `on_frame`, `frame_every`, `on_episode_start` and `codes`, each with its default in [Triggers and sync](triggers.md) | wait for the `EQUALS` key, send no codes, and say `NOT SET` on the console |
| `photodiode_patch` | the square under the photodiode: `corner` (`br`, `bl`, `tr`, `tl`) and `size_px`, its side in pixels of the canvas (`br` and `120` when left out of the section). Every run paints it, white and black in turn from one game frame to the next and black on every other screen, and the rig measurement flashes it. Required when `rig_measurement.photodiode` is not `none` | `null`: no square |
| `rig_measurement` | the equipment the rig measurement measures with: `photodiode` (how it is read), `input_device`, `has_mic`, `recording_hz` and `frame_rates`, each with its default in [Measuring the rig](measure-the-rig.md#the-measurement-equipment) | no photodiode, no microphone |
| `eyelink` | the eye tracker's Host PC, `{"host_ip": "<IP address>"}`, for the eye-tracking programs; no run reads it | `null`: no eye tracker |
| `dbp_meg` | settings only other experiment programs read, in their names and units: `exclusive_fullscreen` (`auto`, `on`, `off`), `is_realtime`, `realtime_priority` (1 to 99), `center_shift_x` and `center_shift_y` (screen pixels, right and up), `magnification`; no run reads them | each program's own default |

## The example rigs

`configs/examples/rigs/` holds rigs that play as they are, one per kind of rig. Each says what it stands for in its `notes`. Each screen geometry is a typical one: measure your own. The data record their site as `examples`. Every run names its rig file, so a run never uses an example by default.

| File | What it stands for | `inputs` | Screen | After RETURN, the run |
|---|---|---|---|---|
| `minimal.json` | a screen geometry alone (a typical laptop's), every other setting its default | keyboard | fullscreen | waits for the `EQUALS` key, said `NOT SET` |
| `laptop.json` | a laptop and its keyboard, no scanner | keyboard | a 1024x768 window | starts at once (`none`) |
| `xbox.json` | an Xbox controller at a desk, no scanner | keyboard, `xbox_controller` | a 1024x768 window | starts at once (`none`) |
| `gmpd3.json` | a Current Designs GMPD3 on its 932 interface, at a desk, no scanner | keyboard, `current_designs_gamepad3` | a 1024x768 window | starts at once (`none`) |
| `fmri.json` | an MRI scanner whose 932 interface types `=` at each volume; 10 s fixations | keyboard, `current_designs_gamepad3` | fullscreen | waits for `EQUALS` (`wait`), and sends no codes |
| `meg.json` | a MEG whose recording the run starts and marks over a serial port, the photodiode recorded by the MEG; 2 s fixations | keyboard, `current_designs_gamepad3` | fullscreen | sends the start code over `serial` (`send`) |

Copy one of them into your team's folder to start your own rig ([Making a rig file](make-a-rig.md#make-a-mock-rig-from-the-laptop-example)).

## Reading the rig file from another program

Another experiment program on the same rig can take its screen, geometry and trigger settings from the rig file. Its stimuli then have the same size in degrees, and it waits for the same key. Give it the path of the rig file that the session script's `RIG=` line names. Have it read the settings, never the notes.

| What | Setting | Unit |
|---|---|---|
| the canvas | `screen.size` | `"<width>x<height>"`, pixels |
| fullscreen | `screen.is_fullscreen` | `true` or `false` |
| the participant's monitor | `screen.monitor` | an index, 0 the first |
| the image's size, and the eye's distance to it | `screen.geometry.width_cm`, `height_cm`, `distance_cm` | centimetres |
| how a run starts | `triggers.sync.mode` | `wait`, `send` or `none` |
| the key the scanner's trigger box types | `triggers.sync.key` | a key's name as [`humans/inputs/control_names.py`](https://github.com/hyruuk/neuroimagym/blob/main/humans/inputs/control_names.py) writes it: `EQUALS`, `5` |
| the trigger line | `triggers.backend`, `triggers.port` | a backend's name; a port |
| the fixations | `start_fixation`, `end_fixation` | seconds, or `null` for none |
| the eye tracker | `eyelink.host_ip` | an IP address |

A minimal rig file leaves most keys out: `configs/examples/rigs/minimal.json` holds a screen geometry and nothing else. A program that reads the file must apply the defaults that a run applies. They are `DEFAULTS` in [`humans/config/rig.py`](https://github.com/hyruuk/neuroimagym/blob/main/humans/config/rig.py), and the trigger defaults in [`humans/sync/triggers.py`](https://github.com/hyruuk/neuroimagym/blob/main/humans/sync/triggers.py). Otherwise, the program must require the keys it reads, and refuse a file without them. The geometry has no default: refuse a rig without one, never assume one.

A program in Python can let NeuroimaGym read the file. `RigConfig.open(<path>)`, in `humans/config/rig.py`, checks the file as a run does. It refuses what a run refuses, and fills in every default. Its `record()` is the rig with every default written out, as a run's manifest keeps it.

TODO: a JSON Schema of the rig file is planned. Programs in other languages can then check a file against it.

## What the rig file is not

- **Not the session.** The rig file says how runs are shown and recorded on the rig. Which participant plays which curriculum, in which session and in which order, is the [session script](../sessions/session-scripts.md).
- **Not a curriculum's controls.** Which button does what in a game phase is the curriculum's `controls` ([Curriculum format](../reference/curriculum.md)). The rig file lists only which input devices are there. A curriculum plays on every rig whose input devices have the controls it maps. Neither file names the other.
- **Not this computer's measurements.** What the rig measurements measured stays in `measured/`. Controller calibrations stay in the computer's calibrations folder ([Controllers and calibration](controllers.md)). Both describe one machine's hardware, and are never committed.
