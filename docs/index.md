---
hide:
  - navigation
  - toc
---

# NeuroimaGym

**Video games as neuroimaging tasks: recorded to the frame, replayed exactly, played by brains and machines alike.**

NeuroimaGym plays a game to a participant in an fMRI, MEG, EEG or behavioural session. It records every frame, button press, flip and trigger. So each moment of a run is placed on the recording's time. Every run also replays bit for bit. Artificial agents play the same curricula, with the same seeds and the same records.

[What it is](overview/what-it-is.md){ .md-button }
[Concepts](overview/concepts.md){ .md-button }
[Principles and recommendations](overview/principles.md){ .md-button }

## 1. Install

```bash
git clone --recursive https://github.com/hyruuk/neuroimagym
cd neuroimagym
uv sync --extra dbp --extra gui --extra triggers
```

[uv](https://docs.astral.sh/uv/) brings the Python and the packages; each game is an extra. The command is `nigym`, or `neuroimagym` in full. More: [Installation](setup/install.md).

## 2. Set up the rig

A **rig file** describes one rig: its screen, input devices, trigger line and data folder. Start from an example, fill the form, and measure the rig where it is, at the scanner.

```bash
mkdir -p configs/<team>/rigs
cp configs/examples/rigs/laptop.json configs/<team>/rigs/<rig>.json
uv run nigym rig --rig configs/<team>/rigs/<rig>.json             # the form
uv run nigym rig --rig configs/<team>/rigs/<rig>.json --measure   # at the scanner
```

More: [The rig file](rig/rig-file.md), [Making a rig file](rig/make-a-rig.md), [Measuring the rig](rig/measure-the-rig.md).

## 3. Run a session

One run plays one **curriculum** on one rig for one participant. A **session script** is one such line per run, with the participant and the rig at its top. Copy an example, edit its top, start it.

```bash
uv run nigym play --rig configs/<team>/rigs/<rig>.json --curriculum configs/curricula/minihack/levels/room5x5.json \
    --subject sub-test --ses 1 --run 1 --dummy-trigger
```

```bash
mkdir -p configs/<team>/subjects/sub-01/ses-001
cp configs/examples/sessions/pilot.sh configs/<team>/subjects/sub-01/ses-001/pilot.sh
sh configs/<team>/subjects/sub-01/ses-001/pilot.sh
```

Each run writes its own folder. The folder holds a manifest, the run's log, and one log per block with its frames and sound. `uv run nigym parse-logs` turns them into a BIDS dataset. More: [Your first run](tutorial/first-run.md), [Session scripts](sessions/session-scripts.md), [Running a session](sessions/run-a-session.md), [Output and data format](data/output.md).

## Find your way

<div class="grid cards" markdown>

-   **Running experiments**

    ---

    [The rig](rig/rig-file.md): the rig file, the form, the measurement, controllers, triggers. [Sessions](sessions/curricula.md): curricula, session scripts, launchers, the session itself. When a run refuses to start, [Troubleshooting](troubleshooting.md) has the fix for each message.

-   **Analysing the data, playing with models**

    ---

    [Output and data format](data/output.md), [From the logs to BIDS](data/parse-logs.md), [Replay and savestates](data/replay.md) and [Timing](data/timing.md): the data. They say what is recorded, where, and how each moment maps onto the recording. [Backends](backends/index.md): each game engine, what it plays and what it needs. [Playing with a model](agents/models.md): the same curricula played by an agent, with the same seeds and records.

-   **Reading or changing the code**

    ---

    [How it works](explanation/how-it-works.md) and the [Reference](reference/cli.md) (commands, curriculum format, the configs folder, glossary). [Contributing](contributing/index.md): architecture, adding a backend, tests and CI.

</div>
