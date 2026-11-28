---
hide:
  - navigation
  - toc
---

# NeuroimaGym

**Any Gymnasium-compatible game as a neuroimaging task, for people and for models.**

NeuroimaGym plays a game to a participant in an fMRI, MEG, EEG or behavioural session and records every frame, press, flip and trigger, so that each moment of a run is placed on the recording's time and every run replays bit for bit. Artificial agents play the same curricula, with the same seeds and the same records.

[Get started](setup/install.md){ .md-button .md-button--primary }
[What it is](overview/what-it-is.md){ .md-button }
[Concepts](overview/concepts.md){ .md-button }

!!! tip "Operating it for someone else, person or AI assistant?"

    Read [Principles and recommendations](overview/principles.md) first: what to check before a session, what never to do on a rig.

## From a game to a dataset

<div class="grid cards" markdown>

-   :material-download:{ .lg .middle } **1. Install**

    ---

    Clone the repository and sync the extras of the games you play; uv brings the Python and the packages. A mock rig, a window and the keyboard, tries everything on any computer.

    [:octicons-arrow-right-24: Installation](setup/install.md)

-   :material-monitor:{ .lg .middle } **2. Describe the rig**

    ---

    A rig file says what one setup is: its screen, input devices, trigger line and data folder. The acquisition rig is made and measured at the scanner, on the stimulus computer.

    [:octicons-arrow-right-24: The rig file](rig/rig-file.md) · [Making a rig file](rig/make-a-rig.md) · [Measuring the rig](rig/measure-the-rig.md)

-   :material-play:{ .lg .middle } **3. Play a first run**

    ---

    One command plays one curriculum on one rig for one participant, with a test switch in place of the scanner's trigger.

    [:octicons-arrow-right-24: Your first run](tutorial/first-run.md)

-   :material-format-list-numbered:{ .lg .middle } **4. Design the session**

    ---

    A curriculum says what a run plays; a session script lists the session's runs, one line each, with the participant and the rig at the top. Both are files you write from the examples.

    [:octicons-arrow-right-24: Curricula](sessions/curricula.md) · [Session scripts](sessions/session-scripts.md)

-   :material-radiobox-marked:{ .lg .middle } **5. Acquire**

    ---

    Measure the rig, check the room, start the session script and watch the console; every input device is recorded for the whole session.

    [:octicons-arrow-right-24: Running a session](sessions/run-a-session.md) · [The session recording](sessions/recording.md)

-   :material-database:{ .lg .middle } **6. Read the data**

    ---

    Each run writes its manifest, its log and one log per block, frames and sound included; one command turns them into a BIDS dataset, and any block replays.

    [:octicons-arrow-right-24: Output and data format](data/output.md) · [From the logs to BIDS](data/parse-logs.md) · [Replay and savestates](data/replay.md)

</div>

## Find your way

<div class="grid cards" markdown>

-   **Running experiments**

    ---

    [The rig](rig/rig-file.md): the rig file, the form, the measurement, controllers, triggers. [Sessions](sessions/curricula.md): curricula, session scripts, launchers, the session itself. When a run refuses to start, [Troubleshooting](troubleshooting.md) has the fix for each message.

-   **Analysing the data, playing with models**

    ---

    [Output and data format](data/output.md), [From the logs to BIDS](data/parse-logs.md), [Replay and savestates](data/replay.md) and [Timing](data/timing.md): what is recorded, where, and how each moment maps onto the recording. [Backends](backends/index.md): each game engine, what it plays and what it needs. [Playing with a model](agents/models.md): the same curricula played by an agent, with the same seeds and records.

-   **Reading or changing the code**

    ---

    [How it works](explanation/how-it-works.md), the [Reference](reference/cli.md) (commands, curriculum format, the configs folder, glossary) and [Contributing](contributing/index.md): architecture, adding a backend, tests and CI.

</div>
