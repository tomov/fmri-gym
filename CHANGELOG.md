# Changelog

## Unreleased

- A new calibration is also copied to `~/.config/fmri-gym/pads/`, the folder of versions before 0.2.0, so that a program that reads a controller's calibration there (DBP_MEG's tasks) reads the newest one.
- The commands of before 0.2.0 run again, so that a session script written before 0.2.0 still plays. Each runs the subcommand it became, with the same options, and names the new command on the console. A later version will remove them.
- A new backend, `itgmania`: the real game, played in lock step, from the fork [hyruuk/itgmania](https://github.com/hyruuk/itgmania). Its curricula are in `configs/curricula/itgmania/`, on the keyboard and on the HHSC-2x2 button boxes. `uv sync --extra itgmania` installs it; `dbp` and `all` include it.
- A run tells each game block the latencies the rig's last measurement filed. The block's log keeps them as `block_start`'s `latency`.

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
