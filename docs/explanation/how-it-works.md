# How it works

This page follows one run from the command that starts it to the data it leaves. It also says why each stage is where it is. A run is one process. `nigym play` plays one curriculum on one rig for one participant, writes one folder, and exits. A session is that command once per line of its script ([Session scripts](../sessions/session-scripts.md)). Thus every run starts with a fresh interpreter, window and trigger line. Each run knows nothing of the runs before it.

## Three kinds of settings

A run puts together three kinds of settings, kept apart because each is shared differently:

- **The curriculum** says what is played: its phases, in order. It is the same for every participant on every rig.
- **The rig file** says how this rig plays every run. It describes the rig's screen, input devices, sound, trigger line and data folder. It is the same for every participant and every curriculum played on it.
- **The run**, its command line, says the rest: which participant, which session and run, how long. It also gives the test switches.

Neither file names the other. The run decides what needs both files. One file never rewrites the other. For example, the run checks whether the rig's devices have every control the curriculum names. It checks whether a game phase binds the key the scanner types. It also decides whether a block plays sound, from its phase's `has_audio` and the rig's. The manifest records all three as the run read them. [Principles](../overview/principles.md) says what goes in which.

## Before the window

The run checks everything it can before the participant's screen opens. Each check that fails stops the run with a message for the experimenter ([Troubleshooting](../troubleshooting.md)). The checks come in this order:

1. **The command line.** `--ses` and `--run` are required: the numbers come from the session's design, never from the disk.
2. **The curriculum** is read once. The run checks its shape. It lays each included shared phase under the phase that includes it. It makes each phase the object of its type, and fills in its defaults. The run refuses a wrong value here, and never reads it as a default. It names all the problems at once.
3. **The rig file** is read and checked. The console says which file it is and what it settles. It warns when a neuroimaging rig has no fixation at one end. It also warns when nothing was ever measured on the rig.
4. **The curriculum against the rig.** Every control the curriculum names must belong to one of the rig's input devices. No game phase may bind the key the scanner types at every volume. A `--duration` must be longer than the rig's fixations.
5. **Every game, built once.** The run builds, resets and closes each distinct game of the curriculum. The console gives the seconds each took. A game that cannot start stops the run here, naming its phase. For example, its backend's extra is not installed, or a game file is missing. This step also pays each engine's first-launch cost at the desk, not in the first block. `--skip-load-games` skips this, as a test.
6. **The run's folder and seeds.** The folder is named from the participant, the session, the task (the curriculum's path) and the run. The run adds `_02`, `_03` when the folder already exists. Each game phase that pins no seed gets one derived from the run's name and the phase's place. Thus an attempt played again meets the same episodes. No two runs meet each other's episodes. The run writes the manifest first, with what the logs are read with. Then the run's log opens. From then on, every line the console prints is in it.
7. **Where to resume**, with `--resume`: where the participant's latest run of this curriculum stopped. The run reads it from that run's manifest and last block.
8. **The devices, in this order**: the monitor, the trigger line, the sound output (its delay measured). The input devices come next: each controller plugged in, its stick calibrated if the curriculum needs it. The window opens last. Each device says on the console what it got. It goes in the manifest as it opens.

The order is the point. A port that does not open is found at the desk. A controller left unplugged and a game that cannot start are found there too. The experimenter reads the message there, not in front of the participant. A default that changes what is recorded is said on the console and written in the manifest. It is never shown to the participant.

## The trigger

The window shows the participant a ready screen. The console tells the experimenter what the run will do, which key starts it and which stops it. The experimenter presses **RETURN**. Then the run does what the rig's `triggers.sync.mode` says. With `wait`, it waits for the key the scanner's trigger box types at its first volume. With `send`, it sends the recording its start code and waits the rig's `delay`. With `none`, it starts at once.

That moment is the run's zero. Every onset in the data is counted in seconds from it, on the computer's `perf_counter` clock. The wall-clock time is kept beside it. On a rig with a trigger line, the run sends its start code. A run with a `--duration` fixes its end from here. Then comes the rig's start fixation, when it has one. `--dummy-trigger` skips the waits for RETURN and for the scanner. It also skips the waits of messages and instructions for a button press. It is a test switch, said on the console and recorded in the manifest. [Triggers and sync](../rig/triggers.md) describes the settings.

## The phases

The run plays its curriculum's phases in order, from where `--resume` put it. A resumed run plays the opening phases marked `include_on_resume` first. With `--loop`, it plays again from the first phase, until the duration ends.

- **Fixation**: a cross, for its duration.
- **Message**: text, and images, until its duration ends, one of its controls is pressed, or whichever comes first.
- **Survey**: one question at a time. The participant presses the control of a point of the scale to answer. Each answer is logged.
- **Game**: a block of one or more episodes, below.

A game phase shows its instructions first, headed with the game's title. It then shows *Loading* while its adapter builds a fresh environment. Each block has its own environment, so nothing leaks from one block to the next. The block's log opens in a folder of its own, and the sound output starts. Then the episodes follow. They stop when the block's duration ends or its count of episodes is reached. They also stop when the participant forfeits the block from the pause menu. The end of the run's time stops them too.

Each episode resets the environment with its seed. That seed is the block's seed plus the episodes counted so far. Thus a level repeated until won is the same level. When the episode carries on an earlier run's episode, it restores a savestate. It then shows its first frame. The episode's start code goes out on that frame's flip. Then the frame loop, once per step:

1. **Inputs.** The run waits for the frame's tick, or in a turn-based block for a button press. It reads the input devices as it waits. It stamps each event when it reads it, and logs it. A held control can open the pause menu or the hint over the game.
2. **Action.** In real time, it is the controls held at the tick and those pressed during the frame. The phase's `controls` resolve them. A tap shorter than a frame still counts. In a turn-based block, it is the action of the button press. Sometimes the environment takes no action for a stretch, as in Crafter's sleep. Then the adapter names one, and the block steps on without waiting for a button press. It shows every frame.
3. **Step.** The environment advances one step.
4. **Capture.** The adapter's analysis variables, and a savestate every `state_stride` frames.
5. **Flip.** The frame is drawn, the status strip above it, and shown at the next refresh of the screen. The frame's code goes out on that flip. On a rig with a photodiode patch, the patch changes colour.
6. **Sound.** The step's sound is queued to start a constant delay after that flip.
7. **Log.** A `frame` line records the action, the controls pressed and held, the reward and the flags. It also records the run time, the flip's time, the variables, the code sent and the sound's chunk. The frame goes in `frames.h5`, and the sound in `audio.h5`.

A stall longer than a frame restarts the schedule from the late flip. The run does not catch up with a burst of short frames. The stall is logged. When an episode ends, the participant sees the score and how it ended (won, lost, out of time). The outcome stays on the screen for the phase's `show_outcome_duration`. When the block ends, its summary is written in its log and in the manifest. The environment is then closed. [Timing](../data/timing.md) says what each time stamp measures.

## The end

After the last phase, the rig's end fixation, then *Done. Thank you!* when the curriculum was played to its end. The run sends its stop code. It writes the manifest a last time, with the codes sent. The manifest also says what the rig file left to defaults. It ends its log with how the run ended. This is one of `finished`, `time_up` (its duration stopped it), `quit`, or `error` with the message. It closes the log first, so the data is saved whatever fails after it. Then it closes the input devices, the trigger line, the sound output and the window.

Lines, frames and sound go to disk through a writer process that flushes every second. A crash, a killed process or a machine that stops thus loses at most the last second. See [Output and data format](../data/output.md).

## The exit status

| status | the run |
|---|---|
| 0 | played to its end: the curriculum's, or its duration's |
| 3 | was quit: CTRL+ESCAPE, the window closed, or Ctrl+C in the terminal |
| other | stopped on an error, at start-up or during the run, with the error's message |

A session script can set `set -e`, as the examples do. It then stops at the first line whose status is not 0. Thus a run that was quit or failed never starts the next one by itself. The experimenter decides what comes next ([Running a session](../sessions/run-a-session.md)).

## The loop never knows the engine

Nothing above names a game. The run reaches each environment only through its adapter. The adapter builds the environment and maps the controls to its actions. It renders its frame, hands over its sound and says what to log. The rules of the game stay in the environment. This lets an agent play the same game ([Architecture](../contributing/architecture.md), [Playing with a model](../agents/models.md)).
