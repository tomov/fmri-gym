# NeuroimaGym

**Video games as neuroimaging tasks: recorded to the frame, replayed exactly, played by brains and machines alike.** A participant plays any Gymnasium environment in an fMRI, MEG, EEG or behavioural session while NeuroimaGym records every frame, button press, flip and trigger. Every run replays bit for bit, and artificial agents play the same curricula with the same seeds and records.

> **Renamed from fmri-gym in 0.2.0.** One command, `nigym`, replaces the seven commands of before, and [`CHANGELOG.md`](CHANGELOG.md) maps each old name to its new one. After `git pull`, run `uv sync` with your extras.

## What it does

- **Plays an environment to a participant**: fullscreen, at a known size and distance, with the game's own sound, along with instructions, fixations and pauses. The participant's controls are mapped explicitly to the environment's actions.
- **Synchronises with the acquisition**: a run starts on the scanner's trigger, or sends start and frame codes to a MEG or EEG recording, and a photodiode patch follows every frame.
- **Records everything**: each frame and the moment it reached the screen, each button press and each code, along with the configuration, the software versions and the machine. Any block replays bit for bit, and nothing is ever overwritten.
- **Describes each rig once**: a rig file per rig, made in a form. NeuroimaGym then measures the rig (display, frames, triggers, controls, photodiode, sound) and calibrates its controllers.
- **Plays sessions as plain scripts**: one shell line per run, with every input device recorded for the whole session.
- **Plays the same curricula to agents**: random and vision-language-model policies, with the same seeds and the same records.

The games come from 16 backends: Atari (`ale`), consoles (`retro`), any Gymnasium id (`gym`), VGDL, Crafter, MiniHack, NetHack, the AI GameStore browser games, ARC-AGI-3, ViZDoom, COOM, Baba Is AI, Baba Is You on baba-is-auto, Rush Hour, Flappy Bird and SuperTuxKart. See [Backends](docs/backends/index.md).

## Install

```bash
git clone --recursive https://github.com/hyruuk/neuroimagym
cd neuroimagym
uv sync --extra dbp --extra gui --extra triggers
```

It needs [uv](https://docs.astral.sh/uv/) and a few system libraries. Each backend is an extra, and `uv sync` installs exactly the extras it names. See [Installation](docs/setup/install.md).

## First run

```bash
mkdir -p configs/<team>/rigs
cp configs/examples/rigs/laptop.json configs/<team>/rigs/<name>-mock.json
uv run nigym play --rig configs/<team>/rigs/<name>-mock.json --curriculum configs/curricula/minihack/levels/room5x5.json --subject sub-test --ses 1 --run 1 --dummy-trigger
```

RETURN starts the run and CTRL+ESCAPE stops it; its data are in `data/sub-test/ses-001/beh/`. See [Your first run](docs/tutorial/first-run.md).

## The commands

| Command | What it does |
|---|---|
| `nigym play` | play one run: a curriculum on a rig, for one participant |
| `nigym rig` | make, check or change a rig file in a form; `--measure` measures the rig |
| `nigym gamepad` | calibrate the controller plugged in, see what it sends |
| `nigym next-session` | print a participant's next free session number, for a session script |
| `nigym record` | record a session's input devices: `start`, `mark`, `stop` |
| `nigym parse-logs` | write a behavioural BIDS dataset, and each run's timeline, from the runs' logs |

Run them as `uv run nigym <command>` from the repository; each has `--help`.

## Documentation

The documentation is a website built from [`docs/`](docs/index.md), and readable here as Markdown.

- [What it is](docs/overview/what-it-is.md), [Features](docs/overview/features.md), [How it works](docs/overview/how-it-works.md) and [Rules for reliable data](docs/overview/rules.md): read the last before you operate NeuroimaGym, whether you are a person or an AI assistant.
- [The rig](docs/rig/rig-file.md), [Curricula](docs/sessions/curricula.md), [Sessions](docs/sessions/session-scripts.md), [Data](docs/data/output.md), [Backends](docs/backends/index.md), [Playing with a model](docs/agents/models.md).
- [Troubleshooting](docs/troubleshooting.md): each message that stops a run, and its fix.

Preview the site with `uvx --with mkdocs-material --with mkdocs-print-site-plugin mkdocs serve`, and build its HTML and PDF versions with `./build_docs.sh`.

## Contributing

[`AGENTS.md`](AGENTS.md) holds the rules, for human contributors and coding agents alike; [`.claude/skills/`](.claude/skills/) holds the procedures, and [`tests/README.md`](tests/README.md) describes the suite. Before you push, run `uv run pytest --changed`. See [Contributing](docs/contributing/index.md) for the rest.

## Licence and citation

The licence is not chosen yet. A methods paper describing NeuroimaGym is in preparation.
