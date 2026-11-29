# Principles and recommendations

These are the rules the software enforces. They are also the practice it expects from the experimenters and the AI assistants who operate it. Each one says what holds, why, and what to do. The code checks most of them. When one is broken, a run refuses to start and says how to fix it. The others are yours to keep.

The words used here (environment, curriculum, run, session, rig, mock rig, acquisition rig) are defined in [Concepts](concepts.md).

## The rig file is the one description of a rig

**One rig file per rig**, in `configs/<team>/rigs/`, says everything about how that rig plays a run. It gives the screen and its geometry, the input devices, the sound and the trigger line. It also gives the photodiode, the fixations and the data folder. Every run reads it, and other experiment programs can read it too.

- *Why*: two copies of a screen size or a trigger key eventually disagree. Nobody notices until the data are analysed.
- *Do*: make it with `uv run nigym rig`, which refuses to save a file a run would refuse. Commit it. Change it through a pull request, so that each change is reviewed and dated.

**Notes are for human readers; programs read settings.** A rig file has free-text fields (the monitor, the trigger hardware, notes) and settings (`screen`, `triggers`, `inputs`...).

- *Why*: a program that parses free text breaks on the next rig that words it differently.
- *Do*: read a size, a key or a port from its setting, never from a note.

**Every run files the whole rig.** The manifest of each run keeps the rig as it was read, every default written out.

- *Do*: read a run's manifest to know what it was recorded on. Do not use the rig file as it is today.

## A mock rig and an acquisition rig, chosen on purpose

**A mock rig and an acquisition rig.** The mock rig has a window, the keyboard or a gamepad, and no trigger line. It is for trying sessions, developing and training, on any computer. The acquisition rig is the equipment at the scanner or the MEG, as it is during a recording.

- *Why*: a session rehearsed on the acquisition rig waits for a trigger that never comes. A session recorded on the mock rig has no usable timing.

**The acquisition rig is made and measured at the scanner.** Make it on the stimulus computer, with the real projector or screen at its real resolution. Measure the geometry from the participant's position (through the mirror). Use the real response devices. Connect the trigger line. Put the photodiode where it will be.

- *Why*: stimuli are sized in degrees, runs wait for the trigger, and frames are timed from these settings. A rig that is only "close enough" produces data that are wrong in ways nobody will notice.

**The session script names the rig once**, on its `RIG=` line.

- *Do*: look at that line before every acquisition. It is the switch between rehearsal and recording.

## No default that can change a recording

**There is no default rig, no default mapping of controls, no default frame rate, no default trigger settings.** Each is written in a file, or the run refuses to start.

- *Why*: what is not written would be guessed differently on another machine, or after an update.

**A default that does apply is said.** It is printed on the console when the run starts and written in the manifest. It never appears on the participant's screen.

- *Do*: read the console before you press the start key. On an acquisition rig, a trigger setting reported as not set means the rig file is incomplete. Stop and fix it.

## Never run with an invisible problem

**Every check runs at the desk**, before the participant's screen opens. Its message says how to fix the cause. The run builds each game of the curriculum once before the window. A game that cannot start thus fails there too.

- *Do*: fix the cause ([Troubleshooting](../troubleshooting.md) lists each message and its fix). Never work around a check by editing a file until the message goes away without understanding it.

**`--dummy-trigger` and `--skip-load-games` are test switches.** They announce themselves on the console and are recorded in the manifest.

- *Do*: never pass them for an acquisition, and never leave them in a committed session script.

**A run that stopped is recorded as stopped**, with how it ended. The session script stops with it.

- *Do*: decide whether to play it again, skip it or resume it. Write down what you decided and why.

## Measure, don't assume

**The rig is measured.** Run the long measurement once per rig, and after any change of hardware, driver or operating system. Run the short one before each session.

- *Why*: whether frames lock to the refresh depends on the machine, on that day. The time that light takes to reach the screen, and sound the ears, depends on it too.
- *Do*: read the verdicts. A failed test goes in your notes, and the session continues. A fault serious enough to spoil the data stops the run by itself.

**Sticks are calibrated on the machine they are used on.** Buttons need nothing. Analogue sticks drift and differ between controllers.

- *Do*: calibrate with `uv run nigym gamepad` once when the rig is made. Calibrate again for a new controller, or when a stick feels wrong. A run refuses a stick that was never calibrated on this computer.

**Timing is measured with a photodiode where it matters.** The software stamps each flip. Only a photodiode sees when the light changed.

## What goes where: curriculum, rig, run

**A curriculum says what is played**, the same for every participant on every rig. **A rig file says how its rig plays every run.** **The run says the rest**: which participant, which session, which run, how long. Neither file names the other. A curriculum names the controls it needs, and plays on the rigs whose devices have them.

- *Do*: put a setting in the kind of file it is shared like. Never copy a rig value into a curriculum, or the reverse.

**The numbers come from the session's design, not from the disk.** `--ses` and `--run` are required. `nigym next-session` is the one command that reads the disk for a number, to start a new session.

- *Why*: a run must land where the design says, whatever happened before it.

## One run is one process; a session is a plain script

**A run is one command**, which starts one process, which plays one curriculum and writes one data folder.

**A session is a shell script** with one line per run, in order. Any shell plays it. You write it by hand from the examples. The file itself is what counts: it says exactly what was run. Session launchers (the scheduler, session-menu) can manage its unfolding. They run the same lines.

- *Do*: keep session scripts committed, under `configs/<team>/subjects/sub-<label>/ses-<NNN>/`. Change a session by changing its script.

## Nothing is ever overwritten

**A run played again goes to a new folder** (`..._02`, `..._03`) beside the first. It uses the same seeds, so it plays the same episodes again. Calibrations, session recordings and rig measurements are new files too.

- *Do*: never delete, rename or edit anything in a data folder by hand. Attempts are told apart afterwards, from their records.

## Reproducibility is the product

**Everything is recorded**: every frame, button press, flip, trigger and console line. The configuration, the software versions and the machine are recorded too. A block replays bit for bit in another process. The test suite checks it for every backend it plays.

- *Do*: acquire from a clean checkout at a known commit (the manifest records `-dirty` otherwise). Update on purpose, between sessions. After an update, play a demo session and run the short rig measurement. Do both before the next participant.

## Participants and agents play the same environment

**The rules of a task live in its environment**, never in the layer that shows it to a participant. **An agent sees only what a participant saw.**

- *Why*: otherwise participants and agents are no longer playing the same task, and comparing them means nothing.
- *Do*: pin a curriculum's seeds when participants and agents must meet the same episodes.

## Keep the stimulus computer for the run

**Nothing runs inside a run except the run.** The rig form, the measurement, the calibration and the conversion of logs are commands of their own. The session's recording is a separate process.

- *Do*: during an acquisition, run nothing else on the stimulus computer. If the screen is captured during sessions, measure the rig with the capture on.

## Install what you use, and name all of it

**`uv sync` installs exactly the extras it names**, and removes the others.

- *Do*: write the one `uv sync` line a machine needs, with every extra it uses. Keep it with the rig's notes.

## Machine facts stay on the machine

**Calibrations and measured latencies describe one machine's hardware**, and stay on it. The shared rig file describes the rig.

- *Do*: when a computer or a controller is replaced, measure and calibrate again. Never copy another machine's files.

## The experimenter's keys and the participant's screen

**RETURN starts a run and CTRL+ESCAPE stops it**. The function keys and the modifiers are reserved too, and no curriculum can bind them. ESCAPE alone does nothing.

**The participant's screen shows the task**, never a diagnostic: those go to the console.

## Data hygiene and privacy

**A session recording holds everything typed on the stimulus computer** during the session.

- *Do*: remove what was typed before a dataset leaves the lab. Keep each run's manifest with its folder.

## If you are an AI assistant operating these tools

You are operating acquisition software that participants' time and data depend on. Read this page, [Concepts](concepts.md), [Running a session](../sessions/run-a-session.md) and [Troubleshooting](../troubleshooting.md) first. Read `AGENTS.md` only when you are asked to change the code.

- Never choose a rig, a participant label, a session number or a run number yourself. Take them from the session script, or ask. Use `uv run nigym next-session` for a new session. Never derive a number from the data folder.
- Never pass `--dummy-trigger` or `--skip-load-games` unless the experimenter says this is a test. Never add them to a committed script.
- Never create, delete, rename or edit anything under a data folder, a rig's `measured/` folder, or the calibrations folder.
- Write session scripts in the documented format, from the examples. Keep their head and their recording lines as they are.
- When a check fails at start-up, report its message and the fix the troubleshooting page gives. Do not silently edit a rig file or a curriculum to make the message go away. If you edit one, say what you changed and why.
- Before an acquisition, check the `RIG=` line, the short rig measurement and the trigger setting the console printed. Then say what you checked.
