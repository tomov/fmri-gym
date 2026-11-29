# Session launchers

A session launcher runs a [session script](session-scripts.md) for you. It starts each run, shows which runs are done, and logs them. This page compares the two launchers and shows how each takes a session script. It also lists where they and NeuroimaGym's scripts do not fit together yet. You do not need a launcher: `sh <script>` plays a whole session on its own.

## What each adds

| | [The scheduler](https://github.com/Shrecki/scheduler) | [session-menu](https://github.com/chrplr/session-menu) |
|---|---|---|
| What it is | a window that designs a session as a timeline of blocks, one block per run, and runs each block as its own process | a menu in the terminal, one entry per run of a script |
| Designing | drag tasks onto the timeline and set each block's options; repeat, shuffle or interleave blocks; start from templates; save and load designs | none: write the script in a text editor |
| Running | start each block from the window, or let the blocks follow each other (Autoplay); skip a block; stop the session; each block shows how much of it has played | type the participant once; start each run from the menu; each run is marked done (✓) or failed (`✗ exit N`) |
| Playing a run again | click its block, even one already played | choose its entry; after a crash, reopening the session puts the cursor on the first run not done |
| Checks | warns when it already has a folder for the session | before anything runs, that the script's head runs and that each run's program exists |
| Records | for each session: the design, each block's console output, and a table of the blocks with their onsets, durations and exit codes | `session-menu-log.csv`, in the folder it is started from: each run's start, end, duration, exit code, participant and command |

session-menu also stops only the running program on Ctrl-C. It ignores the keyboard for a moment after each run. So a double button press does not start the next run.

## How each takes a session script

**session-menu** runs a script written from the examples. Start it from the repository root, where the runs' paths start, and name the script:

```sh
session-menu configs/<team>/subjects/sub-<label>/ses-<NNN>/<name>.sh
```

Each line below the script's `# Runs, one per line` marker becomes an entry. A script without that marker does not open. To play an entry, session-menu runs the script's head (the lines above the marker), then that line. The participant typed into the menu reaches the script as `$SUBJECT`, so the head must read it: `SUBJECT=${SUBJECT:-sub-01}`. Type the participant's whole label (`sub-01`), because `nigym play` accepts nothing else.

**The scheduler** designs the session in its window and runs it from there. It also saves a design as a session script in its own format. It can load such a script back into a design.

## Current limits

- session-menu runs the script's head again before each entry. It also runs the head once when it opens the session, to check it. So a head that computes its session number with `nigym next-session` gives each run a new session. As soon as anything is in the session's folder, the next free number is the following one. Fix the number in the head instead (`SES=1`).
- For the same reason, the head's recording lines start a recording before each entry. They stop it after the entry. Each run gets a recording of its own, and so does the check when the session opens. Nothing records the time between runs.
- session-menu refuses to play an entry from a script that sets the participant plainly (`SUBJECT=sub-01`). Such a line would replace the participant typed into the menu. The committed examples have such a line. The launcher marks the entry `✗ exit 3`. It also marks a run quit with CTRL+ESCAPE `✗ exit 3`. The terminal shows which of the two happened.
- When a script's file name starts with `sub-<ID>`, session-menu fills its participant field with `<ID>` alone (`01` for `sub-01_...`). `nigym play` refuses that, so type the whole label over it.
- The scheduler recognises a script by its own header line, and loads back only such scripts. A script written from NeuroimaGym's examples does not have that line. Neither a session the scheduler runs nor a script it saves starts the [session recording](recording.md). The scheduler writes and runs each NeuroimaGym run with the command of the versions before 0.2.0. Version 0.2.0 does not install that command.

TODO: aligning both launchers with NeuroimaGym's session scripts is planned. Both will then play a script written from the examples as it is, recording included.
