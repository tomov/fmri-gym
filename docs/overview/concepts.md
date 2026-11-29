# Concepts

NeuroimaGym plays **environments** to **participants** in fMRI, MEG, EEG and behavioural sessions. It records every step, so that each step can be placed on the time of the brain recording. Artificial **agents** can play the same environments. This page defines the main words of this documentation. The methods paper defines the same words in the same way.

## What is played

**Environment.** A task with the [Gymnasium](https://gymnasium.farama.org) interface. It is reset with a seed, then stepped with actions. Each step gives a new frame. Most environments are games: Atari and console games, first-person games, puzzles, open-world games. The environment knows nothing about the experiment. Everything about scanners, participants and triggers lives around it.

**Backend.** NeuroimaGym's integration of one engine that produces environments: an emulator, a game engine, a browser. Each phase of a curriculum names its backend (`"backend": "vizdoom"`). The list of [backends](../backends/index.md) says what each needs.

**Step.** One transition of an environment, shown as one frame. An environment advances in steps in one of two ways:

- **fixed-rate**: one step every few refreshes of the screen, whatever the participant does. The action is what the participant holds at that moment (real-time games).
- **turn-based**: one step per button press. Between two button presses, nothing happens in the game. The time the participant takes is part of the data (puzzles).

On the screen's refreshes (the grey lines), the two look like this. Each box is one step, from the flip that first shows it to the next flip. A turn-based game can accept no button press for a while, for example while an avatar sleeps. The run then steps it itself at a fixed rate, and shows every step.

![Fixed-rate: a step every two refreshes. Turn-based: a step at the first flip after each press, and a stretch the run steps itself.](../images/stepping.svg)

**Control.** A named key, button, stick direction or stick axis of an input device. A curriculum writes it by name: `UP`, `SPACE`, `CONTROLLER_BUTTON_A`, `CONTROLLER_AXIS_LEFTY_UP`, `CONTROLLER_AXIS_LEFTX`. A curriculum maps controls to the environment's actions explicitly. There is no default mapping. **Button press**: pressing any control, a key included.

**Curriculum.** The file a run plays: a list of **phases** in order. A phase is a fixation, a message, a survey or a **game phase** (`"type": "game"`). A game phase plays an environment. A curriculum is the same for every participant on every rig. Curricula live in `configs/curricula/<backend>/`.

**Block.** A game phase as it was played in a run, with its own folder of logs. **Episode**: the part of a block from a reset to the end of the game.

## Who plays, and where

**Participant.** The person in the scanner, the MEG or at the desk, identified by a BIDS label (`sub-01`). **Agent**: an artificial policy that plays the same curricula, with the same seeds and records ([Playing with a model](../agents/models.md)). **Experimenter**: the person at the console, who starts and stops the runs.

**Rig.** One set of acquisition equipment: a computer, a screen at a known distance and input devices. It also has a trigger line to the scanner or the MEG, and possibly a photodiode. It is described once, in a **rig file** (`configs/<team>/rigs/<rig>.json`), which every run reads. Rigs come in pairs: a **mock rig** for trying things out anywhere, and an **acquisition rig** for recording. See [The rig file](../rig/rig-file.md).

## When it is played

**Run.** One curriculum played once by one participant: one command (`nigym play`), one process, one data folder. In fMRI, a run is what the scanner records as one acquisition.

**Session.** The runs a participant does in one visit, in order. They are written as a **session script**: a shell script with one line per run. The session script is also called the master script. See [Session scripts](../sessions/session-scripts.md).

**Trigger.** The signal that starts a run. In fMRI, it is the scanner's pulse (as a key typed by the trigger box). In MEG or EEG, it is a start code that the run sends to the recording. The **codes** are what a run sends to that recording while it plays. It sends one for each frame, and one at each start and end.

**Human time and engine time.** Human time is seconds on the run's clock, from the trigger. Engine time is counted in steps. Each step is stamped with the moment its frame reached the screen: the **flip**. The flip places each step on the brain recording's time. See [Timing](../data/timing.md).

## How they fit together

A session is a list of runs. A run is a list of phases. A block is a list of episodes. An episode is a list of steps:

![A session of three runs; run 2's phases, from the trigger: fixation, message, two game blocks, a survey, fixation; block 1's three episodes; episode 2's steps.](../images/session.svg)

```text
session script ─┬─ run 1: nigym play --curriculum A --rig R ...  ─┐
(one line per   ├─ run 2: nigym play --curriculum B --rig R ...   ├─ each reads the rig file R
 run, in order) └─ run 3: nigym play --curriculum A --rig R ...  ─┘  and writes its own folder
```

- The **curriculum** says what is played.
- The **rig file** says how it is shown and recorded on this rig.
- The **session script** says who plays it, in which session, in which order, on which rig.

Neither the curriculum nor the rig names the other. The same curriculum plays on every rig whose input devices have the controls it maps. The same rig plays every curriculum.

## Words this documentation keeps apart

| Say | Not | Because |
|---|---|---|
| backend | platform, family, engine | an engine is the program that runs the game; the backend is NeuroimaGym's integration of it |
| curriculum | config | "config" could be any file; a curriculum is the file a run plays |
| participant | subject (except in BIDS labels: `sub-`, `--subject`) | the person, as opposed to the label |
| control | key (for a button or a stick) | a key is a keyboard's; a control is any device's |
| acquisition | scan (for MEG or EEG) | "scanner" is the MRI scanner only |
| rig measurement | rig check, setup | what `nigym rig --measure` does |
