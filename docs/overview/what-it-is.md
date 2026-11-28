# What it is, and what it is not

## What it is

NeuroimaGym is software for neuroimaging experiments in which a participant plays: a game, a puzzle, any task written as a [Gymnasium](https://gymnasium.farama.org) environment. It runs in fMRI, MEG, EEG and behavioural sessions, on Linux, macOS and Windows (a few backends are not available on all three: see [Backends](../backends/index.md)).

It does three things around the environment.

- **It presents the environment to a person.** A fullscreen window at a known size and distance, the participant's controllers and button boxes mapped to the environment's actions, the game's own sound, instructions, fixations and pauses, and the start of each run locked to the scanner's trigger or sent to the MEG or EEG recording.
- **It records everything.** Every frame and the moment it reached the screen, every press, every code sent to the recording, every line printed on the console, with the configuration, the software versions and the machine. A run can be replayed bit for bit afterwards, so the analysis can recover any state of the game at any frame.
- **It plays the same environment to an artificial agent.** The same curriculum, the same seeds, the same record: a model can be scored on the episodes a participant played, or fed the participant's own frames and actions.

One run, drawn: the three things it reads, what passes between it, the participant and the acquisition, and the folder it writes.

![A run reads the curriculum, the rig file and its own numbers; it shows frames and sound to the participant and reads their presses; it waits for the scanner's trigger or sends codes to the MEG or EEG; it writes the run's data folder.](../images/run.svg)

The environment advances in **steps**, and each step is stamped with the moment its frame was shown. That one record translates between the environment's time, counted in steps, and the participant's time, counted in seconds from the trigger: it is what places a game event, a decision or a model's internal state on the brain recording.

Around a run, it provides the tools a session needs: a form to describe each acquisition setup in a **rig file**, a measurement of the setup's display, sound and trigger timing, the calibration of controllers, a recording of every input device for the whole session, and the conversion of the logs to [BIDS](https://bids.neuroimaging.io).

## What it is not

- **Not a game.** It plays environments others wrote: Atari and console games, first-person games, puzzles, open-world games, research environments. [Backends](../backends/index.md) lists them. A game that has no Gymnasium environment is given a thin one; its rules stay its own.
- **Not an analysis package.** It writes data an analysis can trust and reconstruct, in a documented layout, and stops there.
- **Not a session launcher for other programs.** A session is a shell script, one line per run; any shell plays it, and session launchers can manage it ([Session launchers](../sessions/launchers.md)). A line of a session script can start any other program, which keeps its own data.
- **Not a scanner or recording controller.** It waits for the scanner's trigger, or sends codes to the MEG or EEG recording; the acquisition itself is the scanner's and the recording system's.

## Who uses it, and with what

Labs that put games and tasks in the scanner or the MEG, and those who compare people with artificial agents on the same tasks. Its rig file is written to be read by other experiment programs too, so that the screen's geometry, the trigger key and the data folder of a setup are written once for every program a session runs.

## Where to go next

- The words used everywhere: [Concepts](concepts.md).
- What it can do, item by item: [Features](features.md).
- How to use it well: [Principles and recommendations](principles.md).
- To try it: [Installation](../setup/install.md), then [Your first run](../tutorial/first-run.md).
