# How it works

This page follows one run from the command that starts it to the data it leaves, and says why each step is where it is. A run is one process: `neuroimagym play` plays one curriculum on one rig for one participant, writes one folder, and exits. A session is that command once per line of its script ([Session scripts](../sessions/session-scripts.md)), so every run starts with a fresh interpreter, window and trigger line, and knows nothing of the runs before it.

## Three kinds of settings

A run puts together three kinds of settings, kept apart because each is shared differently:

- **The curriculum** says what is played: its phases, in order. It is the same for every participant on every rig.
- **The rig file** says how this setup plays every run: its screen, input devices, sound, trigger line and data folder. It is the same for every participant and every curriculum played on it.
- **The run**, its command line, says the rest: which participant, which session and run, how long, and the test switches.

Neither file names the other. What needs both is decided by the run, never by one file rewriting the other: whether the rig's devices have every control the curriculum names, whether a game is bound to the key the scanner types, whether a block plays sound (its phase's `has_audio` and the rig's). The manifest records all three as the run read them. [Principles](../overview/principles.md) says what goes in which.

## Before the window

Everything that can be checked before the participant's screen opens is checked then, in this order, and each check that fails stops the run with a message for the experimenter ([Troubleshooting](../troubleshooting.md)):

1. **The command line.** `--ses` and `--run` are required: the numbers come from the session's design, never from the disk.
2. **The curriculum** is read once: its shape checked, each shared phase it includes laid under the phase, and each phase made the object of its type, its defaults filled in. A wrong value is refused here, never read as a default; every problem is named at once.
3. **The rig file** is read and checked. The console says which file it is and what it settles, and warns when a neuroimaging rig has no fixation at one end, or when nothing was ever measured on it.
4. **The curriculum against the rig.** Every control the curriculum names must belong to one of the rig's input devices; no game may be bound to the key the scanner types at every volume; a `--duration` must be longer than the rig's fixations.
5. **Every game, built once.** Each distinct game of the curriculum is built, reset and closed, and the console gives the seconds each took. A game that cannot start, a backend whose extra is not installed or a missing game file, stops the run here, naming its phase; and each engine's first-launch cost is paid at the desk rather than in the first block. `--skip-load-games` skips this, as a test.
6. **The run's folder and seeds.** The folder is named from the participant, the session, the task (the curriculum's path) and the run, with `_02`, `_03` when it already exists. Each game phase that pins no seed is given one derived from the run's name and the phase's place, so an attempt played again meets the same episodes, and no two runs meet each other's. The manifest is written first, with what the logs are read with, then the run's log opens, and from then on every line the console prints is in it.
7. **Where to resume**, with `--resume`: where the participant's latest run of this curriculum stopped, read from its manifest and its last block.
8. **The devices, in this order**: the monitor, the trigger line, the sound output (its delay measured), the input devices (each controller plugged in, its stick calibrated if the curriculum needs it), and last the window. Each says on the console what it got, and goes in the manifest as it opens.

The order is the point: a port that does not open, a controller left unplugged or a game that cannot start is found at the desk, where the experimenter reads the message, and not in front of the participant. A default that changes what is recorded is said on the console and written in the manifest, never shown to the participant.

## The trigger

The window shows the participant a ready screen, and the console tells the experimenter what the run will do, which key starts it and which stops it. The experimenter presses **RETURN**. Then, as the rig's `triggers.sync.mode` says, the run waits for the key the scanner's trigger box types at its first volume (`wait`), sends the recording its start code and waits the rig's `delay` (`send`), or starts at once (`none`).

That moment is the run's zero: every onset in the data is counted in seconds from it, on the computer's `perf_counter` clock, with the wall-clock time beside it. On a rig with a trigger line the run sends its start code, and a run with a `--duration` fixes its end from here. Then comes the rig's start fixation, when it has one. `--dummy-trigger` skips the waits for RETURN and for the scanner, and the waits of messages and instructions for a key; it is a test switch, said on the console and recorded in the manifest. [Triggers and sync](../rig/triggers.md) describes the settings.

## The phases

The run plays its curriculum's phases in order, from where `--resume` put it (the opening phases marked `include_on_resume` first), and with `--loop` from the first again, until the duration ends.

- **Fixation**: a cross, for its duration.
- **Message**: text, and images, until its duration ends, one of its controls is pressed, or whichever comes first.
- **Survey**: one question at a time, each answered by a press of the control of a point of the scale, and each answer logged.
- **Game**: a block of one or more episodes, below.

A game phase shows its instructions first, headed with the game's title, and *Loading* while its adapter builds a fresh environment: each block has its own, so nothing leaks from one block to the next. The block's log opens in a folder of its own, the sound output starts, and the episodes follow, until the block's duration ends, its count of episodes is reached, the participant forfeits it from the pause menu, or the run's time is up.

Each episode resets the environment with its seed (the block's seed plus the episodes counted so far, so a level repeated until won is the same level), restores a savestate when it carries on an earlier run's episode, and shows its first frame, on whose flip the episode's start code goes out. Then the frame loop, once per step:

1. **Inputs.** The run waits for the frame's tick, or in a turn-based block for a press, reading the input devices as it waits, so each event is stamped when it is read and logged. A held control can open the pause menu or the hint over the game.
2. **Action.** In real time, the controls held at the tick and those pressed during the frame, resolved by the phase's `controls`: a tap shorter than a frame still counts. Turn-based, the press's action; and when the environment takes no action for a stretch (Crafter's sleep), the adapter names one and the block steps on without waiting for a press, showing every frame.
3. **Step.** The environment advances one step.
4. **Capture.** The adapter's analysis variables, and a savestate every `state_stride` frames.
5. **Flip.** The frame is drawn, the status strip above it, and shown at the next refresh of the screen. The frame's code goes out on that flip, and on a rig with a photodiode patch the patch changes colour.
6. **Sound.** The step's sound is queued to start a constant delay after that flip.
7. **Log.** A `frame` line: the action, the controls pressed and held, the reward, the flags, the run time, the flip's time, the variables, the code sent, the sound's chunk; the frame in `frames.h5`; the sound in `audio.h5`.

A stall longer than a frame restarts the schedule from the late flip rather than catching up with a burst of short frames, and is logged. When an episode ends, the participant sees the score and how it ended (won, lost, out of time) for the phase's `show_outcome_duration`. When the block ends, its summary is written in its log and in the manifest, and the environment is closed. [Timing](../data/timing.md) says what each time stamp measures.

## The end

After the last phase, the rig's end fixation, then *Done. Thank you!* when the curriculum was played to its end. The run sends its stop code, writes the manifest a last time, with the codes sent and what the rig file left to defaults, and ends its log with how the run ended: `finished`, `time_up` (its duration stopped it), `quit`, or `error` with the message. It closes the log first, so the data is saved whatever fails after it, then the input devices, the trigger line, the sound output and the window.

Lines, frames and sound go to disk through a writer process that flushes every second, so a crash, a killed process or a machine that stops loses at most the last second ([Output and data format](../data/output.md)).

## The exit status

| status | the run |
|---|---|
| 0 | played to its end: the curriculum's, or its duration's |
| 3 | was quit: CTRL+ESCAPE, the window closed, or Ctrl+C in the terminal |
| other | stopped on an error, at start-up or during the run, with the error's message |

A session script that sets `set -e`, as the examples do, stops at the first line whose status is not 0, so a run that was quit or failed never starts the next one by itself; the experimenter decides what comes next ([Running a session](../sessions/run-a-session.md)).

## The loop never knows the engine

Nothing above names a game. The run reaches each environment only through its adapter, which builds it, maps the controls to its actions, renders its frame, hands over its sound and says what to log; the rules of the game stay in the environment, which is what lets a model play the same game ([Architecture](../contributing/architecture.md), [Playing with a model](../agents/models.md)).
