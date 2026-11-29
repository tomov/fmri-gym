---
hide:
  - navigation
  - toc
---

# NeuroimaGym

**Video games as neuroimaging tasks: recorded to the frame, replayed exactly, played by brains and machines alike.**

NeuroimaGym plays a game to a participant in an fMRI, MEG, EEG or behavioural session. It records every frame, button press, flip and trigger, so that each moment of a run can be placed on the recording's time, and every run replays bit for bit. Artificial agents play the same curricula, with the same seeds and the same records.

[What it is](overview/what-it-is.md){ .md-button }
[How it works](overview/how-it-works.md){ .md-button }
[Rules for reliable data](overview/rules.md){ .md-button }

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

One run plays one **curriculum** on one rig for one participant, and a **session script** holds one `nigym play` line per run, with the participant and the rig at its top. Copy an example, edit its top, start it.

```bash
uv run nigym play --rig configs/<team>/rigs/<rig>.json --curriculum configs/curricula/minihack/levels/room5x5.json \
    --subject sub-test --ses 1 --run 1 --dummy-trigger
```

```bash
mkdir -p configs/<team>/subjects/sub-01/ses-001
cp configs/examples/sessions/pilot.sh configs/<team>/subjects/sub-01/ses-001/pilot.sh
sh configs/<team>/subjects/sub-01/ses-001/pilot.sh
```

Each run writes its own folder, with a manifest, the run's log, and one log per block with its frames and sound; `uv run nigym parse-logs` turns these folders into a BIDS dataset. More: [Your first run](tutorial/first-run.md), [Session scripts](sessions/session-scripts.md), [Running a session](sessions/run-a-session.md), [Output and data format](data/output.md).

## The commands

Every tool is a subcommand of `nigym`, and `uv run nigym` alone lists them.

<!-- generated:commands start -->
| Command | What it does | Read more |
|---|---|---|
| `nigym play` | Play one run: a curriculum on a rig, for one participant | [Your first run](tutorial/first-run.md), [options](reference/cli.md#nigym-play) |
| `nigym rig` | Make, check or change a rig file in a form; --measure measures the rig | [Making a rig file](rig/make-a-rig.md), [options](reference/cli.md#nigym-rig) |
| `nigym gamepad` | Calibrate the controller plugged in, see what it sends, tune its sticks | [Controllers and calibration](rig/controllers.md), [options](reference/cli.md#nigym-gamepad) |
| `nigym next-session` | Print a subject's next free session number, for a session script | [Session scripts](sessions/session-scripts.md), [options](reference/cli.md#nigym-next-session) |
| `nigym record` | Record a session's input devices from the OS: start, mark, stop | [The session recording](sessions/recording.md), [options](reference/cli.md#nigym-record) |
| `nigym parse-logs` | Write a behavioural BIDS dataset, and each run's timeline, from the runs' logs | [From the logs to BIDS](data/parse-logs.md), [options](reference/cli.md#nigym-parse-logs) |
<!-- generated:commands end -->

## Find your way

<div class="grid cards" markdown>

-   **Running experiments**

    ---

    [The rig](rig/rig-file.md): the rig file, the form, the measurement, controllers, triggers. [Curricula](sessions/curricula.md): what a run plays, and how to write one. [Sessions](sessions/session-scripts.md): session scripts, the session itself, its recording. Before the first recording, read the [Rules for reliable data](overview/rules.md); when a run refuses to start, [Troubleshooting](troubleshooting.md) has the fix for each message.

-   **Analysing the data, playing with models**

    ---

    [Output and data format](data/output.md), [From the logs to BIDS](data/parse-logs.md), [Replay and savestates](data/replay.md) and [Timing](data/timing.md): what is recorded, where, and how each moment maps onto the recording. [Backends](backends/index.md): what each one plays and what it needs. [Playing with a model](agents/models.md): the same curricula played by an agent, with the same seeds and records.

-   **Reading or changing the code**

    ---

    [What happens in a run](sessions/what-happens-in-a-run.md), from its first check to its exit status, and the [Reference](reference/cli.md): commands, the configs folder, the glossary. [Contributing](contributing/index.md): architecture, adding a backend, tests and CI.

</div>
