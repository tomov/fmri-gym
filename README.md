# NeuroimaGym

**Any Gymnasium-compatible game as a neuroimaging task.** A participant plays it in an fMRI, MEG, EEG or behavioural session; every frame, press, flip and trigger is recorded, every run replays bit for bit, and artificial agents play the same curricula with the same seeds and records.

> **Renamed from fmri-gym in 0.2.0.** One command replaces seven: `neuroimagym play` (was `fmri-play`), `neuroimagym rig` (`rig-setup`), `neuroimagym gamepad` (`gamepad-calibration`), `neuroimagym next-session` (`fmri-ses`), `neuroimagym record` (`session-logger`) and `neuroimagym parse-logs` (`bids-from-logs`); `neuroimagym` alone lists them, and `nigym` is the same command under a shorter name. After `git pull`, run `uv sync` with your extras. A session script of your own is updated with `sed -i.bak -e 's/uv run fmri-play/uv run neuroimagym play/g' -e 's/uv run fmri-ses/uv run neuroimagym next-session/g' -e 's/uv run session-logger/uv run neuroimagym record/g' -e 's/^# fmri-gym session:/# neuroimagym session:/' <script>`. Calibrations move to `~/.config/neuroimagym/pads/`; until they do, a run reads them where versions before 0.2.0 kept them, and says so.

## What it does

- **Plays an environment to a person**: fullscreen at a known size and distance, the participant's controllers mapped explicitly to the game's actions, the game's own sound, instructions, fixations and pauses.
- **Synchronises with the acquisition**: a run starts on the scanner's trigger, or sends start and frame codes to a MEG or EEG recording; a photodiode patch follows every frame.
- **Records everything**: each frame and the moment it reached the screen, each press, each code, with the configuration, the software versions and the machine. Any block replays bit for bit; nothing is ever overwritten.
- **Describes each setup once**: a rig file per acquisition setup, made in a form, measured (display, frames, triggers, controls, photodiode, sound), with its controllers calibrated.
- **Plays sessions as plain scripts**: one shell line per run, and a recording of every input device for the whole session.
- **Plays the same curricula to models**: random and vision-language-model policies, same seeds, same records.

The games come from 15 backends: Atari (`ale`), consoles (`retro`), any Gymnasium id (`gym`), VGDL, Crafter, MiniHack, NetHack, the AI GameStore browser games, ARC-AGI-3, ViZDoom, COOM, Baba Is AI, Baba Is You on baba-is-auto, Rush Hour and SuperTuxKart. See [Backends](docs/backends/index.md).

## Install

```bash
git clone --recursive https://github.com/hyruuk/neuroimagym
cd neuroimagym
uv sync --extra dbp --extra gui --extra triggers
```

It needs [uv](https://docs.astral.sh/uv/) and a few system libraries; each backend is an extra, and `uv sync` installs exactly the extras it names. See [Installation](docs/setup/install.md).

## First run

```bash
mkdir -p configs/<team>/rigs
cp configs/examples/rigs/laptop.json configs/<team>/rigs/<name>-mock.json
uv run neuroimagym play --rig configs/<team>/rigs/<name>-mock.json --curriculum configs/curricula/minihack/levels/room5x5.json --subject sub-test --ses 1 --run 1 --dummy-trigger
```

RETURN starts the run and CTRL+ESCAPE stops it; its data are in `data/sub-test/ses-001/beh/`. See [Your first run](docs/tutorial/first-run.md).

## The commands

| Command | What it does |
|---|---|
| `neuroimagym play` | play one run: a curriculum on a rig, for one participant |
| `neuroimagym rig` | make, check or change a rig file in a form; `--measure` measures the rig |
| `neuroimagym gamepad` | calibrate the controller plugged in, see what it sends |
| `neuroimagym next-session` | print a participant's next free session number, for a session script |
| `neuroimagym record` | record a session's input devices: `start`, `mark`, `stop` |
| `neuroimagym parse-logs` | write a behavioural BIDS dataset, and each run's timeline, from the runs' logs |

Run them as `uv run neuroimagym <command>` from the repository; each has `--help`.

## Documentation

The documentation is a website built from [`docs/`](docs/index.md), and readable here as Markdown.

- [What it is](docs/overview/what-it-is.md), [Features](docs/overview/features.md), [Concepts](docs/overview/concepts.md), and [Principles and recommendations](docs/overview/principles.md): read the last before operating it, person or AI assistant.
- [The rig](docs/rig/rig-file.md), [Sessions](docs/sessions/session-scripts.md), [Data](docs/data/output.md), [Backends](docs/backends/index.md), [Playing with a model](docs/agents/models.md).
- [Troubleshooting](docs/troubleshooting.md): each message that stops a run, and its fix.

To preview the site: `uvx --with mkdocs-material --with mkdocs-print-site-plugin mkdocs serve`. To build its HTML and PDF versions: `./build_docs.sh`.

## Contributing

[`AGENTS.md`](AGENTS.md) holds the rules, for people and coding agents alike; [`.claude/skills/`](.claude/skills/) holds the procedures; [`tests/README.md`](tests/README.md) describes the suite. Before pushing: `uv run pytest --changed`. See [Contributing](docs/contributing/index.md).

## Licence and citation

The licence is not chosen yet. A methods paper describing NeuroimaGym is in preparation.
