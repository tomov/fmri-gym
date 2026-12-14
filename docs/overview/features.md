# Features

## Playing

- Any Gymnasium environment, and the games of [15 backends](../backends/index.md), in one session and one installation.
- A run plays a [curriculum](../sessions/curricula.md): fixations, messages (text and images), surveys and game phases, in order.
- Real-time games step at a fixed rate, and puzzles once per decision. A stretch that a game plays by itself is stepped and shown, never skipped ([How it works](how-it-works.md#how-an-environment-advances)).
- A block lasts a duration or a number of episodes. A level can repeat until the participant wins it, play can rewind a few seconds after a loss, and each episode can end on its outcome ([Curriculum format](../reference/curriculum.md)).
- A pause menu (reset, forfeit, resume) and a hint, each opened by holding a control down so that neither happens by accident. A status strip with the time left and the score.
- Instructions with images of the controller and what each control does.
- A run can stop at a given duration, resume where the participant's previous run stopped (mid-episode included), or loop the curriculum until its duration ends. A block can end each run after a number of its episodes and go on in the next run. A game can carry something from one episode to the next, as a staircase carries its level, and a resumed run brings it back.
- Seeds derived from each run's name, or pinned in the curriculum so that every participant and every agent plays the same episodes.
- The speed of each block reported against the game's own rate.

## The rig

- One [rig file](../rig/rig-file.md) per rig, validated when it is read, with its defaults said on the console and written in every manifest.
- A six-step [form](../rig/make-a-rig.md) to make and change it, with presets for fMRI, MEG and EEG trigger lines and an on-screen ruler for the screen's geometry.
- A short and a long [rig measurement](../rig/measure-the-rig.md) (display, frame pacing, triggers, controls, photodiode, sound), with reports. A table pools the results across rigs, and the measured latencies are filed beside the rig.
- Fixations at the start and end of every run, set per rig.

## Input devices

- Keyboards, game controllers and MRI- and MEG-compatible button boxes and gamepads, under one vocabulary of named [controls](../rig/controllers.md).
- A stick's directions as buttons, or a stick's axis as a continuous value.
- Controller calibration per machine, with a live view and tuning ([Controllers and calibration](../rig/controllers.md)).
- A curriculum that names a control the rig does not have is refused before the window opens.

## Display and sound

- A fixed canvas scaled to fill any monitor, its aspect kept.
- Vertical synchronisation measured, not assumed; every flip stamped and logged ([Timing](../data/timing.md)).
- A photodiode patch that alternates with each frame.
- The game's own sound, each chunk timed to its frame's flip. A rig can mute it and still record it, and a phase can leave it out, neither played nor recorded.

## Triggers and synchronisation

- A run starts on the scanner's trigger, sends a start code to a MEG or EEG recording, or starts at once ([Triggers and sync](../rig/triggers.md)).
- Codes for every frame and for the run's start and end, or for the participant's responses.
- Lab Streaming Layer, serial, parallel, USB data-acquisition boxes; every code sent is logged.

## Data

- One folder per run, BIDS-style, never overwritten: a run played again goes beside the first, with the same seeds ([Output](../data/output.md)).
- A manifest with the full configuration, the versions and the machine; the run's log; and one log per block with its frames and sound. A crash loses at most a second.
- Savestates, and bit-exact [replay](../data/replay.md) of any block.
- A behavioural BIDS dataset and a readable timeline of each run ([From the logs to BIDS](../data/parse-logs.md)), each block's row pointing to its recorded frames and sound.

## Sessions

- [Session scripts](../sessions/session-scripts.md): plain shell scripts, one line per run, written by hand from the examples.
- The next free session number for a participant (`nigym next-session`).
- A [recording of the whole session](../sessions/recording.md): every input device the operating system sees, with its own timestamps, plus the application in focus, the machine's stalls and the session's marks.
- Compatible with [session launchers](../sessions/launchers.md) that manage a script's runs.
- [Eye tracking](../sessions/eye-tracking.md) with an EyeLink, through eyelink-track: calibrated before the first run, then recorded during each run from the same trigger.

## Agents

- A random policy and a vision-language model policy play the same curricula, with the same seeds and records ([Playing with a model](../agents/models.md)).
- A vision-language model can read a logged block frame by frame.

## For developers

- A test suite that plays, records, replays and runs every backend headless, and selects what a branch touches ([Tests and CI](../contributing/testing.md)).
- Import contracts that keep the layers apart; a Docker image; procedures for AI coding assistants ([Contributing](../contributing/index.md)).

## Experimental

- A controller for OBS, to compare screen recordings with the run's own record ([`tools/recording_obs.md`](https://github.com/hyruuk/neuroimagym/blob/main/tools/recording_obs.md)).
