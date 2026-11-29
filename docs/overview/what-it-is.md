# What it is, and what it is not

## What it is

NeuroimaGym is software for neuroimaging experiments in which a participant plays a game, a puzzle or any other task written as a [Gymnasium](https://gymnasium.farama.org) environment. It runs in fMRI, MEG, EEG and behavioural sessions, on Linux, macOS and Windows, although a few backends are not available on all three (see [Backends](../backends/index.md)).

It does three things around the environment.

- **It presents the environment to a participant.** It shows a fullscreen window at a known size and distance, maps the participant's controllers and button boxes to the environment's actions, and plays the game's own sound. It also shows instructions, fixations and pauses, and starts each run either on the scanner's trigger or with a start code sent to the MEG or EEG recording.
- **It records everything.** Every frame is logged with the moment it reached the screen, as are every button press, every code sent to the recording and every line printed on the console. The configuration, the software versions and the machine are recorded too. A run can be replayed bit for bit afterwards, so an analysis can recover any state of the game at any frame.
- **It plays the same environment to an artificial agent.** With the same curriculum, seeds and record, an agent can be scored on the episodes a participant played, and a model can be fed the participant's own frames and actions.

The figure below shows one run: the three things it reads, the folder it writes, and what passes between the run, the participant and the acquisition.

![A run reads the curriculum, the rig file and its own numbers; it shows frames and sound to the participant and reads their presses; it waits for the scanner's trigger or sends codes to the MEG or EEG; it writes the run's data folder.](../images/run.svg)

The environment advances in **steps**, and the run stamps each step with the moment the screen showed its frame. That one record translates between the environment's time, counted in steps, and the participant's time, counted in seconds from the trigger. It is what places a game event, a decision or a model's internal state on the brain recording.

Around a run, NeuroimaGym provides the tools a session needs: a form to describe each rig in a **rig file**, a measurement of each rig's display, sound and trigger timing, and controller calibration. It also records every input device for the whole session, and converts the logs to [BIDS](https://bids.neuroimaging.io).

## What it is not

- **Not a game.** It plays environments that others wrote: Atari and console games, first-person games, puzzles, open-world games and research environments, all listed in [Backends](../backends/index.md). A game that has no Gymnasium environment gets a thin one, and its rules stay its own.
- **Not an analysis package.** It writes data that an analysis can trust and reconstruct, in a documented layout, and stops there.
- **Not a session launcher for other programs.** A session is a shell script with one line per run: any shell plays it, and [session launchers](../sessions/launchers.md) can manage it. A line of a session script can start any other program, which keeps its own data.
- **Not a scanner or recording controller.** It waits for the scanner's trigger or sends codes to the MEG or EEG recording; the scanner and the recording system control the acquisition itself.

## Who uses it, and with what

It is used by labs that put games and tasks in the scanner or the MEG, and by labs that compare participants with artificial agents on the same tasks. Other experiment programs can read its rig file too, so that a rig's screen geometry, trigger key and data folder are written once for every program a session runs.

## Where to go next

- The words used everywhere: [Concepts](concepts.md).
- What it can do, item by item: [Features](features.md).
- How to use it well: [Principles and recommendations](principles.md).
- To try it: [Installation](../setup/install.md), then [Your first run](../tutorial/first-run.md).
