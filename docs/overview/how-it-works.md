# How it works

NeuroimaGym plays **environments** to **participants** in fMRI, MEG, EEG and behavioural sessions, and records every step, so that each step can be placed on the time of the brain recording. Artificial **agents** can play the same environments.

## The three files of an experiment

An experiment is written in three kinds of file, each shared differently:

- A **curriculum** says what is played: fixations, messages, surveys and game phases, in order. It is the same for every participant on every rig, and lives in `configs/curricula/<backend>/`.
- A **rig file** says how one rig shows and records it: the screen at its distance, the input devices, the sound, the trigger line and the data folder. It is the same for every participant and every curriculum played on that rig.
- A **session script** says who plays, in which session, in which order and on which rig: a shell script with one line per run, also called the master script ([Session scripts](../sessions/session-scripts.md)).

Each line of a session script is a **run**: one curriculum played once by one participant, with one command (`nigym play`), in one process that writes one data folder. In fMRI, a run is what the scanner records as one acquisition. A **session** is the runs a participant does in one visit, in order.

```text
session script ─┬─ run 1: nigym play --curriculum A --rig R ...  ─┐
(one line per   ├─ run 2: nigym play --curriculum B --rig R ...   ├─ each reads the rig file R
 run, in order) └─ run 3: nigym play --curriculum A --rig R ...  ─┘  and writes its own folder
```

Neither the curriculum nor the rig file names the other: the same curriculum plays on every rig whose input devices have the controls it maps, and the same rig plays every curriculum. [How a run is defined](../sessions/curricula.md#how-a-run-is-defined) gives the options of `nigym play`, and [What happens in a run](../sessions/what-happens-in-a-run.md) follows a run from its first check to its exit status.

## From a session down to a step

A session is a list of runs; a run, a list of phases; a block, a list of episodes; and an episode, a list of steps:

![A session of three runs; run 2's phases, from the trigger: fixation, message, two game blocks, a survey, fixation; block 1's three episodes; episode 2's steps.](../images/session.svg)

A **phase** is a fixation, a message, a survey or a **game phase** (`"type": "game"`), which plays an environment. Played in a run, a game phase becomes a **block**, with its own folder of logs. An **episode** is the part of a block from a reset to the end of the game, and a **step** is one transition of the environment, shown as one frame.

## Who plays, and where

A **participant** is the person in the scanner, the MEG or at the desk, identified by a BIDS label (`sub-01`). An **agent** is an artificial policy that plays the same curricula, with the same seeds and records ([Playing with a model](../agents/models.md)). The **experimenter** is the person at the console, who starts and stops the runs.

A **rig** is one set of acquisition equipment: a computer, a screen at a known distance, input devices, a trigger line to the scanner or the MEG, and possibly a photodiode. Its rig file (`configs/<team>/rigs/<rig>.json`) describes it once, and every run reads it. Rigs come in pairs: a **mock rig** for trying things out anywhere, and an **acquisition rig** for recording ([The rig file](../rig/rig-file.md)).

## What is played

An **environment** is a task with the [Gymnasium](https://gymnasium.farama.org) interface: it is reset with a seed, then stepped with actions, and each step gives a new frame. Most environments are games: Atari and console games, first-person games, puzzles, open-world games. The environment knows nothing about the experiment; everything about scanners, participants and triggers lives around it.

A **backend** is NeuroimaGym's integration of one engine that produces environments: an emulator, a game engine, a browser. Each game phase names its backend (`"backend": "vizdoom"`), and the list of [backends](../backends/index.md) says what each one needs.

The participant plays with **controls**: the named keys, buttons, stick directions and stick axes of the input devices, as a curriculum writes them (`UP`, `SPACE`, `CONTROLLER_BUTTON_A`, `CONTROLLER_AXIS_LEFTY_UP`, `CONTROLLER_AXIS_LEFTX`). A curriculum maps controls to the environment's actions explicitly: there is no default mapping. A **button press** is pressing any control, a key included.

## How an environment advances

An environment advances in steps, in one of two ways:

- **fixed-rate**: one step every few refreshes of the screen, whatever the participant does; the action is what the participant holds at that moment (real-time games).
- **turn-based**: one step per button press; nothing happens in the game between two button presses, and the time the participant takes is part of the data (puzzles).

On the screen's refreshes (the grey lines), the two look like this. Each box is one step, from the flip that first shows it to the next flip. When a turn-based game accepts no button press for a while, for example while an avatar sleeps, the run steps it itself at a fixed rate and shows every step.

![Fixed-rate: a step every two refreshes. Turn-based: a step at the first flip after each press, and a stretch the run steps itself.](../images/stepping.svg)

## Time

A **trigger** is the signal that starts a run. In fMRI it is the scanner's pulse, typed as a key by the trigger box; in MEG or EEG it is a start code that the run sends to the recording. The **codes** are what a run sends to that recording while it plays: one for each frame, and one at each start and end.

A run keeps two times. **Human time** is seconds on the run's clock, counted from the trigger; **engine time** is counted in steps. Each step is stamped with the moment its frame reached the screen, the **flip**, which places the step on the brain recording's time ([Timing](../data/timing.md)).
