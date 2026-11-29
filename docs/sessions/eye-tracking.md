# Eye tracking

NeuroimaGym does not drive an eye tracker itself. A session records the participant's eyes with an SR Research EyeLink through [eyelink-track](https://github.com/fcbg-platforms/eyelink-track), a separate program, from its `photodiode_cli` branch. The session script calibrates the EyeLink before the first run, then wraps each run in a recording of the eyes, an EyeLink data file (EDF), that starts before the run and stops when it ends. The run and the recording wait for the same trigger from the scanner, which is t=0 for both.

## What it takes

- **An EyeLink** whose Host PC the stimulus computer reaches over Ethernet, at `100.1.1.1` unless its address was changed. The rig file records the address as `eyelink.host_ip`.
- **eyelink-track**, from its `photodiode_cli` branch, in an environment of its own: `eyetrack_calibration` calibrates, and `eyetrack_record` records one run. Its [README](https://github.com/fcbg-platforms/eyelink-track/tree/photodiode_cli#readme) describes both commands.
- **On macOS, two pull requests that `photodiode_cli` does not have yet**: [#91](https://github.com/fcbg-platforms/eyelink-track/pull/91) reads the trigger key on macOS, and [#92](https://github.com/fcbg-platforms/eyelink-track/pull/92) lets the calibration save its file and exit. On Linux, the branch works as it is once your account is in the `input` group (`sudo usermod -aG input $USER`, then log in again). On Windows, `eyetrack_record` cannot read the trigger key yet.

Install eyelink-track beside the NeuroimaGym checkout, in the Python 3.11 it requires:

```sh
git clone -b photodiode_cli https://github.com/fcbg-platforms/eyelink-track
cd eyelink-track
git pull --no-rebase --no-edit origin pull/91/head pull/92/head   # macOS only, until both are merged
uv venv --python 3.11
uv pip install .
```

Its commands are then in `eyelink-track/.venv/bin/`.

## eyelink-track's rig file

eyelink-track does not read NeuroimaGym's rig file. It takes its own with `--rig`: a JSON object of the [`config.py`](https://github.com/fcbg-platforms/eyelink-track/blob/photodiode_cli/eyelink_track/config.py) settings that the rig changes. Four of them repeat what the rig file says, and must agree with it:

| eyelink-track | The rig file | What it is |
|---|---|---|
| `START_KEY` | `triggers.sync.key` | the key the scanner's trigger box types, as PsychoPy names it (`5`, `equal`) |
| `SCREEN_WIDTH_MM`, `SCREEN_HEIGHT_MM` | `screen.geometry`'s `width_cm` and `height_cm` | the image as a ruler measures it, here in millimetres |
| `SCREEN_DISTANCE_MM` | `screen.geometry`'s `distance_cm` | from the eye to the image's centre, in millimetres, or `[top, bottom]`, the distances to its top and bottom edges as measured |
| `HOST_IP` | `eyelink.host_ip` | the Host PC's address, when it is not `100.1.1.1` |

`RECORD_KEYBOARD` has no counterpart in the rig file. It names the trigger box by part of its device name, so that only the trigger box can start a recording, never the experimenter's keyboard; `eyetrack_record --list-keyboards` lists the names. For a 3T whose trigger box, a Current Designs 932, types `5`, and whose projector shows an image 44.5 by 25 cm at 122 cm from the eyes:

```json
{
  "_comment": "3T: projector image 44.5 x 25 cm at 122 cm; the 932 trigger box types 5",
  "START_KEY": "5",
  "RECORD_KEYBOARD": "932",
  "SCREEN_WIDTH_MM": 445,
  "SCREEN_HEIGHT_MM": 250,
  "SCREEN_DISTANCE_MM": 1220
}
```

Keep it under version control with the team's configs, for example as `configs/<team>/eyelink/<rig>.json`.

## In a session script

The functions below go in the head of a [session script](session-scripts.md), after its parameters. `calibrate` then calibrates, as the first line below `# Runs, one per line`. `eyes <task> <run line>` records the eyes during a run: it starts a recorder, waits until the recorder waits for the trigger, plays the run, then stops the recorder, which saves its file, however the run ends. When the eye tracker fails, the script asks whether to retry (`r`), go on without it (`c`) or quit (`q`). The exit trap stops a recorder before it stops the session recording, so that a script stopped during a run still saves that run's eyes.

```sh
#!/bin/sh
# neuroimagym session: one line per run, in order.

set -e  # Exit on error

# Session parameters
SUBJECT=sub-01
RIG=configs/<team>/rigs/<rig>.json
SES=1
RUN_DURATION=600

# The eye tracker: eyelink-track's commands, its rig file and the participant's monitor; the EDFs
# go into the session's folder, beside the runs (the rig's data_root, data by default)
EYE=<eyelink-track>/.venv/bin
EYE_RIG=configs/<team>/eyelink/<rig>.json
EYE_SCREEN=1
EYE_SES=$(printf %03d "$SES")
BEH=data/$SUBJECT/ses-$EYE_SES/beh
EDF=$BEH/${SUBJECT}_ses-$EYE_SES   # the EDFs: ${EDF}_task-<task>_run-<NNN>_eyetrack.edf
REC=   # the recorder of the current run, while it records

# edf_run TASK: TASK's next free EDF run number (eyelink-track never overwrites a file)
edf_run() {
    n=1
    while [ -e "${EDF}_task-$1_run-$(printf %03d "$n")_eyetrack.edf" ]; do n=$((n + 1)); done
    printf %03d "$n"
}

# ask WHAT: after a failure of the eye tracker, retry (r), go on without it (c) or quit (q)
ask() {
    while :; do
        printf '%s r: retry, c: go on without the eye tracker, q: quit. ' "$1"
        read -r answer || exit 1
        case $answer in r) return 0 ;; c) return 1 ;; q) exit 1 ;; esac
    done
}

# calibrate: the calibration, on the participant's monitor; ESCAPE before the start key skips it
calibrate() {
    until "$EYE/eyetrack_calibration" --rig "$EYE_RIG" --screen "$EYE_SCREEN" --no-lpt --subject "$SUBJECT" \
            --session "$EYE_SES" --task calib --run "$(edf_run calib)" --directory "$BEH"; do
        ask "The calibration failed." || return 0
    done
}

# start_recorder TASK: starts eyetrack_record for TASK's next EDF, its output in a .log beside the
# EDF, and waits until it waits for the trigger
start_recorder() {
    mkdir -p "$BEH"
    run=$(edf_run "$1")
    log=${EDF}_task-$1_run-${run}_eyetrack.log
    lines=0
    [ ! -e "$log" ] || lines=$(wc -l < "$log")
    "$EYE/eyetrack_record" --run-simultaneous --rig "$EYE_RIG" --screen "$EYE_SCREEN" --subject "$SUBJECT" \
        --session "$EYE_SES" --task "$1" --run "$run" --directory "$BEH" >> "$log" 2>&1 &
    REC=$!
    until tail -n "+$((lines + 1))" "$log" | grep -q "Waiting for the trigger"; do
        if ! kill -0 "$REC" 2>/dev/null; then
            wait "$REC" || true
            REC=
            tail -n 3 "$log"
            return 1
        fi
        sleep 0.2
    done
    echo "Eye tracker: recording $(basename "$log" .log).edf, waiting for the trigger"
}

# stop_recorder: stops the recorder, if one records: it saves the EDF, and says whether the
# trigger reached it
stop_recorder() {
    [ -n "$REC" ] || return 0
    kill "$REC" 2>/dev/null || true
    wait "$REC" || echo "WARNING: the eye recorder ended with an error: see $log"
    REC=
    tail -n "+$((lines + 1))" "$log" | grep -E "^(Saved|WARNING)" || true
}

# eyes TASK COMMAND...: one run, its eyes recorded from the run's trigger to its end
eyes() {
    task=$1
    shift
    until start_recorder "$task"; do
        ask "The eye recorder did not start (see $log)." || break
    done
    status=0
    "$@" || status=$?
    stop_recorder
    return $status
}

# The session's recording (nigym record): started first, stopped when the script ends, after the
# eye recorder when the script ends during a run.
RECORDING=$(uv run nigym record start --subject "$SUBJECT" --ses "$SES" --rig "$RIG" --session-pid $$)
trap 'stop_recorder; uv run nigym record stop "$RECORDING"' EXIT
trap 'exit 130' INT TERM HUP

# Runs, one per line

calibrate

eyes aigamestoreGame1GMPD3StickNav uv run nigym play --subject $SUBJECT --ses $SES --run 1 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game1-GMPD3-stick-nav.json

eyes aigamestoreGame4GMPD3StickNav uv run nigym play --subject $SUBJECT --ses $SES --run 2 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game4-GMPD3-stick-nav.json
```

`<task>` is the run's [task label](../data/output.md#the-task-label), so that each EDF sits beside its run's folder, under the same name: `sub-01_ses-001_task-aigamestoreGame1GMPD3StickNav_run-001_eyetrack.edf` beside `sub-01_ses-001_task-aigamestoreGame1GMPD3StickNav_run-001/`. Its run number is the next free one for its task, because eyelink-track never overwrites a file. A run played again therefore gets a new EDF number where its folder gets `_02`, and the EDFs that follow no longer share their runs' numbers: match them by time instead (below). `EYE_SCREEN` is the participant's monitor as PsychoPy numbers it, usually the rig file's `screen.monitor`: the calibration's targets show whether it is right.

With [session-menu](launchers.md), which runs the head before each entry, `calibrate` is an entry of its own.

## Calibrating

`calibrate` shows the EyeLink's camera image and menu on the participant's screen, and the experimenter drives it from the stimulus computer's keyboard:

1. Type the start key (`START_KEY`). The camera image and the menu open on the participant's screen.
2. Press C to calibrate. Press ENTER to accept the first target.
3. Press V to validate.
4. Press O to leave the menu. A short recording of the eyes starts.
5. Press ENTER in the terminal, not on the EyeLink's screen. The file is saved, and the script goes on to the first run.

ESCAPE before the start key skips the calibration, and the EyeLink keeps the last one it made, as when a script starts again after a stop. `--no-lpt` is for a stimulus computer without a parallel port: without it, the calibration sends a code on the port at `LPT_ADDRESS` for each target, as a MEG recording takes them.

## During each run

The recorder that `eyes` starts, `eyetrack_record --run-simultaneous`, opens no window. It starts recording with the calibration the EyeLink holds, prints `Recording. Waiting for the trigger key '<key>'` once ready, and reads the trigger key from the keyboard devices themselves, so the run keeps the focus and receives the key as well. The first trigger is t=0: the EDF records it as `START_TRIGGER KEY T_REL_MS=0.000 WALLCLOCK=<ISO date> DETECT_DELAY_MS=<ms>`, and later triggers are ignored. Stopped by `eyes`, the recorder downloads the file from the Host, renames it, and prints `Saved <path>`, followed by `WARNING: no trigger was received during this recording.` when no trigger came.

The EyeLink takes one connection at a time. This is why the recorder starts before the run, so as to be ready for the run's trigger, and is stopped before anything else connects, such as the next run's recorder.

## Synchronisation with the run

The run's zero and the EDF's t=0 are the same pulse, each stamped on the stimulus computer's clock by the program that read it. The run's manifest keeps the trigger's wall time as `start_epoch`, and the EDF as `START_TRIGGER`'s `WALLCLOCK`. In a test at a 3T, the two were 7 ms apart; matching these two times also pairs an EDF with its run when their numbers differ. Gaze is in the pixels of the monitor given with `--screen`: these are the canvas's own when the monitor runs at the rig's `screen.size`, as a projector at 1024x768 does for the default canvas. `nigym parse-logs` does not read the EDFs.

## When it fails

- **The calibration's file is downloaded but keeps its numeric name, the program never ends, and the participant's screen stays black** (macOS): eyelink-track lacks pull request #92. Stop the calibration from a second terminal with `pkill -f eyetrack_calibration`, then answer `c`: the EyeLink keeps the calibration it made. Install eyelink-track again, with #92, before the next session.
- **`Reading the trigger key requires the 'evdev' package`**, on macOS: eyelink-track lacks pull request #91. Install it again, with #91.
- **On macOS, the recorder does not start, and its log asks for Input Monitoring**: allow the terminal in System Settings > Privacy & Security > Input Monitoring. Then quit and reopen the terminal.
- **`WARNING: no trigger was received during this recording.`** after a run that did start on its trigger: `START_KEY` is not the key the trigger box types, or `RECORD_KEYBOARD` names another device. Compare `START_KEY` with the rig file's `triggers.sync.key`, and list the devices with `eyetrack_record --list-keyboards`.
- **The calibration or the recorder cannot reach the Host**: a VPN on the stimulus computer can route the Host's address away from the Ethernet adapter. Disconnect the VPN, and check that the adapter has an address on the Host's network, such as `100.1.1.2`.
