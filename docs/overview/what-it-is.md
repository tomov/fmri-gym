# What it is, and what it is not

## What it is

NeuroimaGym is software for neuroimaging experiments in which a participant plays. The participant plays a game, a puzzle or any task written as a [Gymnasium](https://gymnasium.farama.org) environment. It runs in fMRI, MEG, EEG and behavioural sessions, on Linux, macOS and Windows. A few backends are not available on all three: see [Backends](../backends/index.md).

It does three things around the environment.

- **It presents the environment to a participant.** It shows a fullscreen window at a known size and distance. It maps the participant's controllers and button boxes to the environment's actions. It plays the game's own sound. It shows instructions, fixations and pauses. It starts each run on the scanner's trigger, or sends a start code to the MEG or EEG recording.
- **It records everything.** It records every frame and the moment it reached the screen. It records every button press, every code sent to the recording and every line printed on the console. It also records the configuration, the software versions and the machine. A run can be replayed bit for bit afterwards. The analysis can thus recover any state of the game at any frame.
- **It plays the same environment to an artificial agent.** The curriculum, the seeds and the record are the same. An agent can be scored on the episodes a participant played. A model can also receive the participant's own frames and actions.

The figure below shows one run: the three things it reads and the folder it writes. It also shows what passes between the run, the participant and the acquisition.

![A run reads the curriculum, the rig file and its own numbers; it shows frames and sound to the participant and reads their presses; it waits for the scanner's trigger or sends codes to the MEG or EEG; it writes the run's data folder.](../images/run.svg)

The environment advances in **steps**. The run stamps each step with the moment the screen showed its frame. That one record translates between two times. The environment's time is a count of steps. The participant's time is seconds from the trigger. The record places a game event, a decision or a model's internal state on the brain recording.

Around a run, it provides the tools a session needs. It has a form to describe each rig in a **rig file**. It measures the display, sound and trigger timing of each rig. It calibrates the controllers. It records every input device for the whole session. It converts the logs to [BIDS](https://bids.neuroimaging.io).

## What it is not

- **Not a game.** It plays environments others wrote: Atari and console games, first-person games, puzzles, open-world games, research environments. [Backends](../backends/index.md) lists them. A game that has no Gymnasium environment gets a thin one. Its rules stay its own.
- **Not an analysis package.** It writes data that an analysis can trust and reconstruct, in a documented layout. It stops there.
- **Not a session launcher for other programs.** A session is a shell script, one line per run. Any shell plays it, and session launchers can manage it ([Session launchers](../sessions/launchers.md)). A line of a session script can start any other program. That program keeps its own data.
- **Not a scanner or recording controller.** It waits for the scanner's trigger, or sends codes to the MEG or EEG recording. The scanner and the recording system control the acquisition itself.

## Who uses it, and with what

Labs that put games and tasks in the scanner or the MEG use it. Labs that compare participants with artificial agents on the same tasks also use it. Other experiment programs can read its rig file too. A rig's screen geometry, trigger key and data folder are then written once, for every program a session runs.

## Where to go next

- The words used everywhere: [Concepts](concepts.md).
- What it can do, item by item: [Features](features.md).
- How to use it well: [Principles and recommendations](principles.md).
- To try it: [Installation](../setup/install.md), then [Your first run](../tutorial/first-run.md).
