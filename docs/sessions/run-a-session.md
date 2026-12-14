# Running a session

NeuroimaGym's part of a session at the scanner or the MEG starts the day before and ends with the copy of the data. Your site's own procedures (consent, safety screening, positioning the participant) fit around it.

## Before the day

- [ ] The [session script](session-scripts.md) is ready for this participant and this session. It holds their label and the session number. Its `RIG=` line names the acquisition rig.
- [ ] The stimulus computer runs a clean checkout at a known commit. It is the same commit as for the participant's earlier sessions, unless you updated it on purpose. `git describe --always --dirty` shows the commit, with `-dirty` when files were edited. Every manifest records it.
- [ ] Each curriculum of the session starts on the stimulus computer. A run on the mock rig builds every environment before its window opens:

```bash
uv run nigym play --subject sub-test --ses 1 --run 1 --rig configs/<team>/rigs/<mock-rig>.json --dummy-trigger --curriculum <curriculum>
```

- [ ] After any update of the stimulus computer, a demo session plays before the next participant. The short rig measurement also passes before then.
- [ ] On a machine's first session, the operating system lets the session recording read the input devices ([The session recording](recording.md#before-the-first-session-on-a-machine)).

## The room

- [ ] The stimulus computer is on. The screen or projector is on, at the resolution and refresh rate that the rig measurement used.
- [ ] The input devices are plugged in, and every button answers. The short rig measurement asks for each one. `uv run nigym gamepad` shows what a controller sends ([Controllers and calibration](../rig/controllers.md)).
- [ ] The trigger line is connected and works ([Triggers and sync](../rig/triggers.md)):
    - in fMRI, the scanner's trigger box types the key in the rig file's `triggers.sync.key`;
    - in MEG or EEG, a test code reaches the recording. In `uv run nigym rig --rig <rig>`, the Triggers step's **Test: send the run start code** sends one. The recording should show it.
- [ ] The photodiode is taped over its corner of the screen, if the rig has one.
- [ ] The short rig measurement passes. If a test fails, note it and go on. A fault serious enough to spoil the data stops the run by itself ([Measuring the rig](../rig/measure-the-rig.md)).

```bash
uv run nigym rig --rig configs/<team>/rigs/<rig>.json --measure
```

## Starting the session

- [ ] The script's `RIG=` line names the acquisition rig. It is the switch between a rehearsal and a recording.
- [ ] Start the script from the repository root. The session recording starts first and says how many devices it opened.

```sh
sh configs/<team>/subjects/sub-<label>/ses-<NNN>/<name>.sh
```

- [ ] Read the console as the first run starts, before you press anything:

| Line | What it says |
|---|---|
| `rig:` | the rig file, its window and monitor, its input devices, whether sound is on, the data folder, the fixations, and how a run starts; `rig: WARNING:` lines flag a rig without fixations at both ends, or without measured latencies |
| `games:` | each environment, built, reset and closed, with the seconds that took |
| `output:` | the run's folder; a line before it says when the run already has data and this is another attempt |
| `seeds:` | each game phase's seed, `pinned` or `derived` |
| `triggers:` | how the run starts and which codes go out over which line; `NOT SET:` names what the rig file leaves out |
| `audio:` | the sound output and how long after each flip its sound starts, or that sound is off |
| `inputs:` | the input devices opened, and any controller ignored |
| `>>> READY:` | the key that starts the run and the keys that stop it, with the trigger and audio settings again |

- [ ] On an acquisition rig, a `NOT SET` trigger setting means the rig file is incomplete. Stop and fix it. A console that announces a dummy trigger means a test run. Stop, and remove `--dummy-trigger` from the script.

## Each run

From the participant's side, a run is a series of screens: a request to keep still until the trigger, a fixation cross, each game's instructions and then the game, and a closing fixation.

![The participant's screens in a run: before the trigger, fixation, instructions, the game, fixation.](../images/screens/run.png)

- [ ] The participant's screen asks them to keep their head still. When they are ready, press RETURN.
- [ ] The run then starts the way the rig says:
    - in fMRI, the participant's screen says the run waits for the scanner, and the console says `>>> WAITING for the scanner's trigger key`: start the scanner's sequence, and the run starts at its first trigger;
    - with a start code, the run sends it (`>>> STARTING the recording`) and starts;
    - with no sync, the run starts at RETURN.
- [ ] During the run, watch:
    - the participant: awake, still, answering;
    - both screens: the participant's, and the scanner's or the MEG's console;
    - the run's console, for warnings.
- [ ] When the run ends, the console prints `Saved run to:` and its folder. Note when it started, how it ended (played to its end, stopped, crashed), and anything unusual.
- [ ] The next run waits for RETURN again.

## When a run stops

A run stops early when the experimenter presses CTRL+ESCAPE (hold CTRL, then press ESCAPE), when its window closes, on Ctrl+C in its terminal, or when it crashes; ESCAPE alone does nothing. The run keeps everything it recorded up to that point. A run that was quit exits with status 3, while a crash exits with another status and prints its error on the console. Either way, `set -e` stops the script there, and the session recording stops with it.

CTRL+RETURN (hold CTRL, then press RETURN) ends the run early in the same way and keeps the same data, but the run exits with status 0. The script then goes on to its next line. Use it for a run to cut short when the session must continue.

- [ ] Decide whether to play the run again, carry it on where it stopped, or skip it. The decision is yours.
- [ ] Note which run stopped, when, why, and what you decided.
- [ ] Go on with the session as [Resume a stopped session](session-scripts.md#resume-a-stopped-session) describes. Comment out the lines already played, then start the script again in the same session. A run played again writes its data next to the first attempt (`_02`) and overwrites nothing.

## After the session

- [ ] The data are in the rig's data root, `<data root>/sub-<label>/ses-<NNN>/beh/`. There is one folder per run, and a second folder for a run played again. The session's recording is there too ([Output and data format](../data/output.md)). Leave them as they are. Never delete, rename or edit anything there by hand.
- [ ] Each run's log, `pygame_events.jsonl`, ends with a `run_end` line. That line says how the run ended: `finished`, `time_up`, `quit_run`, `quit_session`, or the error. Check these against your notes.
- [ ] Copy the session's folder off the stimulus computer to your storage.
- [ ] Check the copy before you delete anything from the stimulus computer. It must have the same number of files and the same total size.
- [ ] Commit the session script as it was run, commented lines included.

`uv run nigym parse-logs` later turns the runs into a BIDS dataset, with a timeline of each run for a person to check ([From the logs to BIDS](../data/parse-logs.md)).

## When it fails

- **RETURN does nothing.** The participant's window does not have the keyboard focus, and the console says so. Click the window, then press RETURN.
- **The run waits for the trigger and none comes.** The console names the key the run waits for. Check that the trigger box is on, connected, and in the mode that types that key. CTRL+ESCAPE stops the run and the script.
- **`display: flips do not lock to the refresh here`.** Frame onsets are then whatever the flip reported, not the vertical blank. Note it in the session's notes, and fix the display before the next session ([Timing](../data/timing.md#flips-and-vsync)).

Every other message and its fix are in [Troubleshooting](../troubleshooting.md).
