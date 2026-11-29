# Glossary

[How it works](../overview/how-it-works.md) shows how these words fit together.

**Acquisition rig.** The rig file of a rig as it is during a recording: the stimulus computer at the scanner or the MEG, with its real screen, devices and trigger line. Opposite of a mock rig. See [The rig file](../rig/rig-file.md).

**Action.** What an environment receives at a step: a discrete choice, a set of buttons, or continuous values. A curriculum maps controls to actions.

**Adapter.** The small piece of code that presents one backend's environments to a run (`humans/adapters/<backend>.py`). See [Architecture](../contributing/architecture.md).

**Agent.** An artificial policy that plays a curriculum, as opposed to a participant. See [Playing with a model](../agents/models.md).

**Avatar.** The character that a participant or an agent moves in a game.

**Backend.** NeuroimaGym's integration of one engine that produces environments: an emulator, a game engine, a browser. A game phase names it (`"backend"`). See [Backends](../backends/index.md).

**BIDS.** The Brain Imaging Data Structure, the layout NeuroimaGym's data follows and the format `nigym parse-logs` writes. See [From the logs to BIDS](../data/parse-logs.md).

**Block.** A game phase as played in a run, with its own folder of logs.

**Button press.** Pressing any control, a key included.

**Calibration.** A controller's measured stick ranges, one file per controller per measurement, kept on the machine. See [Controllers and calibration](../rig/controllers.md).

**Codes.** What a run sends to a MEG or EEG recording while it plays: one per frame, and one at each start and end. See [Triggers and sync](../rig/triggers.md).

**Control.** A named key, button, stick direction or stick axis of an input device. See [Controllers and calibration](../rig/controllers.md).

**Curriculum.** The file a run plays: phases in order, the same for every participant and rig. See [Curricula](../sessions/curricula.md).

**Data root.** The folder a rig writes its runs into (`data_root` in the rig file).

**Engine time.** Time counted in steps of an environment. See [Timing](../data/timing.md).

**Environment.** A task with the Gymnasium interface, reset with a seed and stepped with actions. Most are games.

**Episode.** The part of a block from a reset to the end of the game.

**Experimenter.** The person at the console, who starts and stops the runs.

**Fixed-rate.** An environment stepped every few refreshes of the screen, whatever the participant does: real-time games.

**Flip.** The moment a frame reaches the screen, at a vertical blank. Every flip is stamped and logged.

**Game phase.** A phase that plays an environment (`"type": "game"`). Played in a run, it becomes a block. See [Curriculum format](curriculum.md#game).

**Human time.** Seconds on the run's clock, from the trigger; `run_time` in the logs.

**Input device.** A device the participant responds with, as the rig lists it under `inputs`: the keyboard (a button box in a key mode included), a game controller, or a Current Designs GMPD3. Its keys, buttons and sticks are controls. See [Controllers and calibration](../rig/controllers.md).

**Manifest.** `manifest.json`, the record of a run: its configuration, rig, seeds, versions and machine. See [Output and data format](../data/output.md).

**Mock rig.** A rig file for trying, developing and training on any computer, with a window, the keyboard or a gamepad, and no trigger line. See [The rig file](../rig/rig-file.md).

**Participant.** The person who plays, identified in the data by a BIDS label (`sub-01`).

**Phase.** One entry of a curriculum: a fixation, a message, a survey, or a game phase (`"type": "game"`), which plays an environment.

**Rig.** One set of acquisition equipment: a computer, a screen at a known distance, input devices, a trigger line. A rig file describes it. See [The rig file](../rig/rig-file.md).

**Rig file.** The JSON file that describes one rig, `configs/<team>/rigs/<rig>.json`: its screen, input devices, sound, trigger line, photodiode, fixations and data folder. Every run reads it. See [The rig file](../rig/rig-file.md).

**Rig measurement.** The tests `nigym rig --measure` runs on a rig: display, frames, triggers, controls, photodiode and sound. See [Measuring the rig](../rig/measure-the-rig.md).

**Run.** One curriculum played once by one participant: one command, one process, one data folder.

**Savestate.** A snapshot from which an environment is restored exactly. See [Replay and savestates](../data/replay.md).

**Session.** The runs a participant does in one visit, in order.

**Session recording.** The record of every input device during a whole session, made by `nigym record`. See [The session recording](../sessions/recording.md).

**Session script.** A shell script with one line per run of a session, also called the master script. See [Session scripts](../sessions/session-scripts.md).

**Step.** One transition of an environment, shown as one frame.

**Task label.** The BIDS `task-` of a run: its curriculum's path after `curricula/`, in camelCase. See [Output and data format](../data/output.md).

**Trigger.** What starts a run: the scanner's pulse, or a start code sent to the recording. See [Triggers and sync](../rig/triggers.md).

**Turn-based.** An environment stepped once per button press: puzzles.

## Words this documentation keeps apart

| Say | Not | Because |
|---|---|---|
| backend | platform, family, engine | an engine is the program that runs the game; the backend is NeuroimaGym's integration of it |
| curriculum | config | "config" could be any file; a curriculum is the file a run plays |
| participant | subject (except in BIDS labels: `sub-`, `--subject`) | the person, as opposed to the label |
| control | key (for a button or a stick) | a key is a keyboard's; a control is any device's |
| acquisition | scan (for MEG or EEG) | "scanner" is the MRI scanner only |
| rig measurement | rig check, setup | what `nigym rig --measure` does |
