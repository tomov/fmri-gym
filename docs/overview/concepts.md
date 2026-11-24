# Concepts

neuroimagym plays **environments** to **participants** in fMRI, MEG, EEG and behavioural sessions, and records every step of them, so that each step can be placed on the time of the brain recording, and the same environments can be played by artificial **agents**. A handful of words carry the rest of this documentation; the methods paper defines the same words in the same way.

## What is played

**Environment.** A task with the [Gymnasium](https://gymnasium.farama.org) interface: it is reset with a seed, then stepped with actions, and each step gives a new frame. Most environments are games: Atari and console games, first-person games, puzzles, open-world games. The environment knows nothing about the experiment; everything about scanners, participants and triggers lives around it.

**Backend.** neuroimagym's integration of one engine that produces environments: an emulator, a game engine, a browser. Each phase of a curriculum names its backend (`"backend": "vizdoom"`). The [backends](../backends/index.md) are listed with what each needs.

**Step.** One transition of an environment, shown as one frame. An environment advances in steps in one of two ways:

- **fixed-rate**: one step every few refreshes of the screen, whatever the participant does; the action is what the participant holds at that moment (real-time games);
- **turn-based**: one step per press of a control; between two presses nothing happens in the game, and the time the participant takes is part of the data (puzzles).

On the screen's refreshes (the grey lines), the two look like this. Each box is one step, from the flip that first shows it to the next flip. When a turn-based game accepts no press for a while (an avatar asleep, say), the run steps it itself at a fixed rate, and every step is shown.

![Fixed-rate: a step every two refreshes. Turn-based: a step at the first flip after each press, and a stretch the run steps itself.](../images/stepping.svg)

**Control.** A named key, button, stick direction or stick axis of an input device, as a curriculum writes it: `UP`, `SPACE`, `CONTROLLER_BUTTON_A`, `CONTROLLER_AXIS_LEFTY_UP`, `CONTROLLER_AXIS_LEFTX`. A curriculum maps controls to the environment's actions, explicitly: there is no default mapping.

**Curriculum.** The file a run plays: a list of **phases** in order. A phase is a fixation, a message, a survey, or an environment phase (`"type": "game"`). A curriculum is the same for every participant on every rig. Curricula live in `configs/curricula/<backend>/`.

**Block.** An environment phase as it was played in a run, with its own folder of logs. **Episode**: one game inside a block, from a reset to the end of the game.

## Who plays, and where

**Participant.** The person in the scanner, the MEG or at the desk, identified by a BIDS label (`sub-01`). **Agent**: an artificial policy that plays the same curricula, with the same seeds and the same records ([Playing with a model](../agents/models.md)). **Experimenter**: the person at the console, who starts and stops the runs.

**Rig.** One acquisition setup: a computer, a screen at a known distance, input devices, a trigger line to the scanner or the MEG, and possibly a photodiode. It is described once, in a **rig file** (`configs/<team>/rigs/<rig>.json`), which every run reads. A setup has two rig files: a **mock rig** for trying things out anywhere, and an **acquisition rig** for recording. See [The rig file](../rig/rig-file.md).

## When it is played

**Run.** One curriculum played once by one participant: one command (`neuroimagym play`), one process, one data folder. In fMRI, a run is what the scanner records as one acquisition.

**Session.** The runs a participant does in one visit, in order, written as a **session script**: a shell script with one line per run (also called the master script). See [Session scripts](../sessions/session-scripts.md).

**Trigger.** The signal that starts a run: the scanner's pulse (as a key typed by the trigger box) in fMRI, or a start code the run sends to the MEG or EEG recording. The **codes** are what a run sends to that recording while it plays: one for each frame, and one at each start and end.

**Human time and engine time.** Human time is seconds on the run's clock, from the trigger. Engine time is counted in steps. Each step is stamped with the moment its frame reached the screen, the **flip**, which is how a step is placed on the brain recording's time. See [Timing](../data/timing.md).

## How they fit together

A session is a list of runs; a run, a list of phases; a game block, a list of episodes; an episode, a list of steps:

![A session of three runs; run 2's phases, from the trigger: fixation, message, two game blocks, a survey, fixation; block 1's three episodes; episode 2's steps.](../images/session.svg)

```text
session script ─┬─ run 1: neuroimagym play --curriculum A --rig R ...  ─┐
(one line per   ├─ run 2: neuroimagym play --curriculum B --rig R ...   ├─ each reads the rig file R
 run, in order) └─ run 3: neuroimagym play --curriculum A --rig R ...  ─┘  and writes its own folder
```

- The **curriculum** says what is played.
- The **rig file** says how it is shown and recorded on this setup.
- The **session script** says who plays it, in which session, in which order, on which rig.

Neither the curriculum nor the rig names the other: the same curriculum plays on every rig whose input devices have the controls it maps, and the same rig plays every curriculum.

## Words this documentation keeps apart

| Say | Not | Because |
|---|---|---|
| backend | platform, family, engine | an engine is the program that runs the game; the backend is neuroimagym's integration of it |
| curriculum | config | "config" could be any file; a curriculum is the file a run plays |
| participant | subject (except in BIDS labels: `sub-`, `--subject`) | the person, as opposed to the label |
| control | key (for a button or a stick) | a key is a keyboard's; a control is any device's |
| acquisition | scan (for MEG or EEG) | "scanner" is the MRI scanner only |
| rig measurement | rig check, setup | what `neuroimagym rig --measure` does |
