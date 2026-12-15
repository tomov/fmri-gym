# Changelog

## Unreleased

- CTRL+RETURN ends a run early and lets the session go on: the run keeps its data as for CTRL+ESCAPE, its log says `run_end` `how: quit_run`, and it exits with status 0, so a session script starts its next line. CTRL+ESCAPE still stops the run and the session, and its `run_end` now says `how: quit_session` instead of `how: quit`.
- A new calibration is also copied to `~/.config/fmri-gym/pads/`, the folder of versions before 0.2.0, so that a program that reads a controller's calibration there (DBP_MEG's tasks) reads the newest one.
- The commands of before 0.2.0 run again, so that a session script written before 0.2.0 still plays. Each runs the subcommand it became, with the same options, and names the new command on the console. A later version will remove them.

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
