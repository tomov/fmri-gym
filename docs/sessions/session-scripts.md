# Session scripts

A session script plays one participant's session with one command. It starts the session's recording, then plays its runs in order. This page shows the format of the committed examples and where the session and run numbers come from. It also shows how to run, stop and resume a session. At the end you have a script that plays a whole session and records it.

## What a session script is

A **session script** is a shell script with one line per run of a session, in order. Its other name is the master script. It names the participant, the session, the rig and the curricula. Any shell can play it. Each line starts its own process, so each run gets a fresh interpreter, window and trigger line.

The file itself is the record of what the session ran. To change a session, change its script, and keep the script committed as it was run. Write it by hand, from an example in `configs/examples/sessions/`. The examples are `pilot.sh` and its variants for other rigs and controls.

## The format

This is the start of `configs/examples/sessions/pilot.sh`, which goes on with four more runs:

```sh
#!/bin/sh
# neuroimagym session: one line per run, in order.

set -e  # Exit on error

# Session parameters
SUBJECT=sub-01
RIG=configs/examples/rigs/fmri.json
SES=1
RUN_DURATION=600

# The session's recording (nigym record): started first, stopped when the script ends.
RECORDING=$(uv run nigym record start --subject "$SUBJECT" --ses "$SES" --rig "$RIG" --session-pid $$)
trap 'uv run nigym record stop "$RECORDING"' EXIT
trap 'exit 130' INT TERM HUP

# Runs, one per line

uv run nigym play --subject $SUBJECT --ses $SES --run 1 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game1-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 2 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game4-GMPD3-stick-nav.json
```

| Part | What it does |
|---|---|
| `#!/bin/sh` and the `# neuroimagym session:` comment | the shell that plays the script, and what the file is |
| `set -e` | stops the script at the first command that fails: a run that crashes, or one quit with CTRL+ESCAPE, which exits with status 3 |
| `SUBJECT=`, `RIG=`, `SES=` | who plays, on which rig, in which session; set once in the script's head and used by every line |
| other variables, such as `RUN_DURATION=` | settings that several runs share |
| the recording lines | start the [session recording](recording.md) before the first run and stop it when the script ends, however it ends; keep them as they are |
| `# Runs, one per line` | the line between the head and the runs, which [session launchers](launchers.md) look for |
| `uv run nigym play ...` | one run: its curriculum, its run number and its options ([the command's options](../reference/cli.md#nigym-play)) |
| a run line commented out with `#` | a run that is skipped |
| any other line | a command of your own, run as typed |

A command of your own can play another program between two runs. To note in the recording what it played, add a `uv run nigym record mark "$RECORDING" "<text>"` line next to it.

## Who, where, and which numbers

`SUBJECT=` is the participant's BIDS label (`sub-` followed by letters and digits). `RIG=` is the rig file that every run plays on. It is the acquisition rig for a recording, and the mock rig for a rehearsal. It is the switch between the two, so look at it before every acquisition.

Each of them is either fixed in the script (`SUBJECT=sub-01`) or left to whoever starts it. `SUBJECT=${SUBJECT:-sub-01}` takes the participant from the environment variable `SUBJECT`, or else uses `sub-01`. `RIG=${RIG:?give a rig}` stops the script at once unless you start it with a rig: `RIG=configs/<team>/rigs/<rig>.json sh <script>`.

The numbers come from the script, never from what is on the disk. So every run lands where the design says, whatever happened before it. `nigym play` requires `--ses` and `--run`, and never picks either itself.

The `SES=` line sets the session once for all the runs:

| Head line | The session it plays into |
|---|---|
| `SES=1` | always session 1, as in the committed examples |
| `SES=${1:-1}` | the number given after the script (`sh <script> 2`), otherwise 1 |
| `SES=${1:-$(uv run nigym next-session --subject "$SUBJECT" --rig "$RIG")}` | the number given after the script, otherwise the participant's next free session |

`nigym next-session` prints the participant's first session number with no folder in the rig's data root (`001`, `002`, ...). It is the only command that reads a number from the disk. A session counts as taken as soon as its recording starts, because the recording goes into its folder.

Each run states its own `--run`, from 1. The run number goes into the run's name together with its task. So two runs of the same curriculum in one session take different numbers. The same number again means a second attempt at the same run. The committed examples number the session's runs in order. Whatever the scheme, the number is the design's. Skipping a line renumbers nothing after it.

The runs write into the rig's data root, `<data root>/sub-<label>/ses-<NNN>/beh/`, next to the session's recording ([Output and data format](../data/output.md)).

## Where scripts live

A session's script goes under its team and its participant. Its path follows the BIDS layout of the data it records:

```text
configs/<team>/subjects/sub-<label>/ses-<NNN>/<name>.sh
```

Copy an example there, then change the values in its head and its runs. Keep the structure of the head and the recording lines as the examples write them.

## Run a session

Run the script from the repository root. Every path in it is relative to that folder. On Windows, run it in Git Bash.

```sh
sh configs/<team>/subjects/sub-<label>/ses-<NNN>/<name>.sh
```

The recording starts first and prints its file. Then each run waits for the experimenter's RETURN, and in fMRI also for the scanner's trigger. [Running a session](run-a-session.md) walks through a session at the scanner.

## A run done again

A run whose folder already holds data plays again in a new folder next to it. The new folder ends in `_02` (then `_03`), and the run overwrites nothing. The suffix names the folder only. The run keeps its label, and the manifest records the label with the attempt number. The label sets the run's seeds. So a run played again replays the same episodes ([Attempts](../data/output.md#attempts)).

## Resume a stopped session

When a run stops, by CTRL+ESCAPE or a crash, `set -e` stops the script. The script's traps then stop the recording. To go on with the session:

1. Decide what to do with the run that stopped. You can play it again from its start, carry it on where it stopped, or skip it. To carry it on, its line needs `--resume`. Write down what you decided and why.
2. Comment out (`#`) the lines of the runs already done, and of any run you skip.
3. Start the script again in the same session. A fixed `SES=` line does this on its own. With `SES=${1:-...}`, give the session's number: `sh <script> 3`.

The script starts a new recording next to the first one. A run played again writes next to its first attempt. Commit the script as it was run, commented lines included. It then says what the session played.

## When it fails

- **The script stops at its recording line, before any run.** The recorder's message says why. Most often, the recorder does not have the permission to read an input device yet. Grant the permission once per machine ([The session recording](recording.md#before-the-first-session-on-a-machine)).
- **`no such rig file`, or `No such file or directory`**: you started the script from a folder other than the repository root. Every path in the script is relative to the repository root.
- **`the following arguments are required: --run`** (or `--ses`): a `nigym play` line is missing a number. Every run line states both.

Every other message and its fix are in [Troubleshooting](../troubleshooting.md).
