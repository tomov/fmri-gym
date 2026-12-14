# Changelog

## Unreleased

- A new calibration is also copied to `~/.config/fmri-gym/pads/`, the folder of versions before 0.2.0, so that a program that reads a controller's calibration there (DBP_MEG's tasks) reads the newest one.
- The commands of before 0.2.0 run again, so that a session script written before 0.2.0 still plays. Each runs the subcommand it became, with the same options, and names the new command on the console. A later version will remove them.
- A new backend, `soccar`: Rocket League's soccar, 1v1, 2v2 or 3v3 against bots (Kilobyte at a skill, Beast from the East, or a scripted one), from [soccar-gym](https://github.com/hyruuk/soccar-gym). Its curricula are in `configs/curricula/soccar/`, on the keyboard and on a controller: a practice of 17 lessons with text, three sets of drills (basics, mechanics, aerial shots), 1v1 and 3v3 matches at four difficulties, and a staircase, one 5:00 match of 1v1 a run in which Kilobyte's skill goes a step up at each goal for the participant and a step down at each goal against, and which `--resume` carries on at its level. `uv sync --extra soccar` installs it (Python 3.11 or later); `all` includes it.
- A game phase can end each run after a number of its episodes (`episodes_per_run`): the block is not over, and the next run started with `--resume` carries it on at its next episode.
- A backend whose game carries something from one episode to the next says what the next episode starts from besides its seed (`EnvAdapter.state_for_next_episode`). The run restores it over the episode's reset and logs it as the episode's `initial_state`, and `--resume` restores it for a block that stopped between two episodes.

## 0.2.0 (2026-11-28)

**The project is NeuroimaGym.** The package, the command and the repository are `neuroimagym`. The command also answers to `nigym`.

One command replaces the seven commands of the versions before 0.2.0:

| before 0.2.0 | 0.2.0 |
|---|---|
| `fmri-play` | `nigym play` |
| `rig-setup` | `nigym rig` |
| `gamepad-calibration` | `nigym gamepad` |
| `fmri-ses` | `nigym next-session` |
| `session-logger` | `nigym record` |
| `bids-from-logs` | `nigym parse-logs` |
| `# fmri-gym session:` at the top of a session script | `# neuroimagym session:` |
| calibrations in `~/.config/fmri-gym/pads/` | `~/.config/neuroimagym/pads/` (a run still reads the old folder, and says so) |

- The session editor is gone. Write a session script by hand, from the examples in `configs/examples/sessions/`. [Session launchers](docs/sessions/launchers.md) lists the compatible launchers.
- The documentation is a website, built from `docs/` with mkdocs. `./build_docs.sh` builds the HTML and PDF versions.
- A record names its version `neuroimagym`. A record of a version before 0.2.0 still reads.
- After `git pull`, run `uv sync` with your extras.
