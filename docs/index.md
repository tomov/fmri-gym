# NeuroimaGym

neuroimagym plays any Gymnasium-compatible game to a participant in an fMRI, MEG, EEG or behavioural session, and records every frame, press, flip and trigger, so that each moment of a run can be placed on the brain recording's time and every run can be replayed exactly. Artificial agents play the same curricula, with the same seeds and the same records.

New here? Read [What it is](overview/what-it-is.md) and [Concepts](overview/concepts.md), then follow the six steps below. Operating it for someone, person or AI assistant: read [Principles and recommendations](overview/principles.md) first.

## 1. Install

```bash
git clone --recursive https://github.com/hyruuk/neuroimagym
cd neuroimagym
uv sync --extra dbp --extra gui --extra triggers
```

It needs [uv](https://docs.astral.sh/uv/) and a few system libraries. More: [Installation](setup/install.md).

## 2. Make a mock rig

A **rig file** describes one setup: its screen, input devices, trigger line and data folder. Start with a **mock rig**, a window and the keyboard, to try everything on any computer:

```bash
mkdir -p configs/<team>/rigs
cp configs/examples/rigs/laptop.json configs/<team>/rigs/<name>-mock.json
uv run neuroimagym rig --rig configs/<team>/rigs/<name>-mock.json
```

The **acquisition rig**, the setup at the scanner, is made and measured there, on the stimulus computer. More: [The rig file](rig/rig-file.md), [Making a rig file](rig/make-a-rig.md).

## 3. Play a first run

```bash
uv run neuroimagym play --rig configs/<team>/rigs/<name>-mock.json --curriculum configs/curricula/minihack/levels/room5x5.json --subject sub-test --ses 1 --run 1 --dummy-trigger
```

More: [Your first run](tutorial/first-run.md).

## 4. Design a session

A **curriculum** says what one run plays; a **session script** lists a session's runs, one line each, with the participant and the rig at the top. Both are files you write, from the examples in `configs/`. More: [Curricula](sessions/curricula.md), [Session scripts](sessions/session-scripts.md).

## 5. Acquire

Measure the acquisition rig, check the room, start the session script, and watch the console. More: [Measuring the rig](rig/measure-the-rig.md), [Running a session](sessions/run-a-session.md).

## 6. Read the data

Each run writes a folder of its own: a manifest, the run's log, and one log per block with its frames and sound. `uv run neuroimagym parse-logs` turns them into a BIDS dataset. More: [Output and data format](data/output.md), [From the logs to BIDS](data/parse-logs.md), [Replay and savestates](data/replay.md).

---

When a run refuses to start, its message says why: [Troubleshooting](troubleshooting.md) gives the fix for each one. To change the code: [Contributing](contributing/index.md).
