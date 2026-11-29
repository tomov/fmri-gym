# How it works

A run is one process: `nigym play` plays one curriculum on one rig for one participant, writes one folder, and exits. A session is that command once per line of its script ([Session scripts](../sessions/session-scripts.md)). Every run therefore starts with a fresh interpreter, window and trigger line, and knows nothing of the runs before it.

## Three kinds of settings

A run puts together three kinds of settings, kept apart because each is shared differently:

- **The curriculum** says what is played: its phases, in order. It is the same for every participant on every rig.
- **The rig file** says how this rig plays every run: its screen, input devices, sound, trigger line and data folder. It is the same for every participant and every curriculum played on it.
- **The run**, its command line, says the rest: which participant, which session and run, how long, and the test switches.

Neither file names the other, so whatever needs both is decided by the run, never by one file rewriting the other. For example, the run checks whether the rig's devices have every control the curriculum names, and whether a game phase binds the key the scanner types. It also decides whether a block plays sound, from its phase's `has_audio` and the rig's. The manifest records all three as the run read them. [Principles](../overview/principles.md) says what goes in which.

## Before the window

The run checks everything it can before the participant's screen opens, and each check that fails stops the run with a message for the experimenter ([Troubleshooting](../troubleshooting.md)). The checks come in this order:

1. **The command line.** `--ses` and `--run` are required: the numbers come from the session's design, never from the disk.
2. **The curriculum** is read once, and the run checks its shape. Each shared phase that a phase includes is laid under it. Every phase then becomes the object of its type, with its defaults filled in. A wrong value is refused here, never read as a default, and every problem is named at once.
3. **The rig file** is read and checked, and the console says which file it is and what it settles. It warns when a neuroimaging rig has no fixation at one end. It also warns when nothing was ever measured on the rig.
4. **The curriculum against the rig.** Every control the curriculum names must belong to one of the rig's input devices. No game phase may bind the key the scanner types at every volume. A `--duration` must be longer than the rig's fixations.
5. **Every game, built once.** The run builds, resets and closes each distinct game of the curriculum, and prints how long each took. A game that cannot start stops the run here, naming its phase. The cause may be a backend whose extra is not installed, or a missing game file. Building them here also pays each engine's first-launch cost at the desk rather than in the first block. `--skip-load-games` skips this step, as a test.
6. **The run's folder and seeds.** The folder is named from the participant, the session, the task (the curriculum's path) and the run. The run adds `_02`, `_03` when the folder already exists. Each game phase that pins no seed gets one derived from the run's name and the phase's place. An attempt played again thus meets the same episodes, and no two runs meet each other's. The run writes the manifest first, with what the logs are read with, then opens the run's log. From then on, every line the console prints is in it.
7. **Where to resume**, with `--resume`: where the participant's latest run of this curriculum stopped. The run reads it from that run's manifest and last block.
8. **The devices, in this order**: the monitor, the trigger line, the sound output (its delay measured). The input devices come next: each controller plugged in, its stick calibrated if the curriculum needs it. The window opens last. Each device says on the console what it got, and goes in the manifest as it opens.

The order is the point. A port that does not open, a controller left unplugged or a game that cannot start is found at the desk, where the experimenter reads the message, not in front of the participant. A default that changes what is recorded is said on the console and written in the manifest, but never shown to the participant.

## The trigger

The window shows the participant a ready screen, while the console tells the experimenter what the run will do, which key starts it and which stops it. When the experimenter presses **RETURN**, the run does what the rig's `triggers.sync.mode` says. With `wait`, it waits for the key the scanner's trigger box types at its first volume. With `send`, it sends the recording its start code and waits the rig's `delay`. With `none`, it starts at once.

That moment is the run's zero: every onset in the data is counted in seconds from it, on the computer's `perf_counter` clock, with the wall-clock time kept beside it. On a rig with a trigger line, the run sends its start code, and a run with a `--duration` fixes its end from here. Then comes the rig's start fixation, if it has one.

`--dummy-trigger` skips the waits for RETURN and for the scanner, and lets messages and instructions move on without a button press. It is a test switch, said on the console and recorded in the manifest. [Triggers and sync](../rig/triggers.md) describes the settings.

## The phases

The run plays its curriculum's phases in order, from where `--resume` put it, and a resumed run first plays the opening phases marked `include_on_resume`. With `--loop`, it goes back to the first phase after the last, until the duration ends.

- **Fixation**: a cross, for its duration.
- **Message**: text, and images, until its duration ends, one of its controls is pressed, or whichever comes first.
- **Survey**: one question at a time, answered by pressing the control of a point on the scale, with each answer logged.
- **Game**: a block of one or more episodes, below.

A game phase first shows its instructions, headed with the game's title, then *Loading* while its adapter builds a fresh environment. Each block has its own environment, so nothing leaks from one block to the next. The block's log opens in a folder of its own, and the sound output starts. The episodes then follow until the block's duration ends, its count of episodes is reached, the participant forfeits the block from the pause menu, or the run's time is up.

Each episode resets the environment with its seed (the block's seed plus the episodes counted so far), so a level repeated until it is won stays the same level. An episode that continues one from an earlier run first restores a savestate. The episode then shows its first frame, and its start code goes out on that frame's flip. Then comes the frame loop, once per step:

1. **Inputs.** The run waits for the frame's tick, or in a turn-based block for a button press. It reads the input devices as it waits, stamping and logging each event as it is read. A held control can open the pause menu or the hint over the game.
2. **Action.** In real time, it is the controls held at the tick and those pressed during the frame. The phase's `controls` resolve them, and a tap shorter than a frame still counts. In a turn-based block, it is the action of the button press. When the environment takes no action for a stretch, as in Crafter's sleep, the adapter names one. The block then steps on without waiting for a button press, and shows every frame.
3. **Step.** The environment advances one step.
4. **Capture.** The adapter's analysis variables, and a savestate every `state_stride` frames.
5. **Flip.** The frame is drawn, with the status strip above it, and shown at the next refresh of the screen. The frame's code goes out on that flip. On a rig with a photodiode patch, the patch changes colour.
6. **Sound.** The step's sound is queued to start a constant delay after that flip.
7. **Log.** A `frame` line records the action, the controls pressed and held, the reward and the flags. It also records the run time, the flip's time, the variables, the code sent and the sound's chunk. The frame goes in `frames.h5`, and the sound in `audio.h5`.

A stall longer than a frame restarts the schedule from the late flip, rather than catching up with a burst of short frames, and is logged. [Timing](../data/timing.md) says what each time stamp measures.

When an episode ends, the participant sees the score and how it ended (won, lost, out of time) for the phase's `show_outcome_duration`. When the block ends, its summary is written in its log and in the manifest, and the environment is closed.

## The end

After the last phase comes the rig's end fixation, then *Done. Thank you!* if the curriculum was played to its end. The run sends its stop code and writes the manifest a last time, with the codes sent and what the rig file left to defaults. It ends its log with how the run ended: `finished`, `time_up` (its duration stopped it), `quit`, or `error` with the message. It closes the log first, so the data is saved whatever fails after it, then the input devices, the trigger line, the sound output and the window.

Lines, frames and sound go to disk through a writer process that flushes every second, so a crash, a killed process or a machine that stops loses at most the last second. See [Output and data format](../data/output.md).

## The exit status

| status | the run |
|---|---|
| 0 | played to its end: the curriculum's, or its duration's |
| 3 | was quit: CTRL+ESCAPE, the window closed, or Ctrl+C in the terminal |
| other | stopped on an error, at start-up or during the run, with the error's message |

A session script that sets `set -e`, as the examples do, stops at the first line whose status is not 0. A run that was quit or failed therefore never starts the next one by itself, and the experimenter decides what comes next ([Running a session](../sessions/run-a-session.md)).

## The loop never knows the engine

The run reaches each environment only through its adapter, which builds the environment, maps the controls to its actions, renders its frame, hands over its sound and says what to log. The rules of the game stay in the environment, which is what lets an agent play the same game ([Architecture](../contributing/architecture.md), [Playing with a model](../agents/models.md)).
