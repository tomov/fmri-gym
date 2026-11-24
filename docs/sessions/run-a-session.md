# Running a session

This page walks through a session at the scanner or the MEG, from the day before to the copy of the data, as checklists to tick. At the end, the session's runs and its recording are in your storage, and you have a note of how each run went. It covers what the tool needs. Your site's own procedures (consent, safety screening, positioning the participant) fit around it.

## Before the day

- [ ] The [session script](session-scripts.md) is ready for this participant and this session: their label, the session number, and the acquisition rig on the `RIG=` line.
- [ ] The stimulus computer runs a clean checkout at a known commit, the same as for the participant's earlier sessions unless you updated it on purpose. `git describe --always --dirty` shows the commit; `-dirty` means files were edited, and every manifest records it.
- [ ] Each curriculum of the session starts on the stimulus computer. A run on the mock rig builds every game before its window opens:

```bash
uv run neuroimagym play --subject sub-test --ses 1 --run 1 --rig configs/<team>/rigs/<mock-rig>.json --dummy-trigger --curriculum <curriculum>
```

- [ ] After any update of the stimulus computer, a demo session plays and the short rig measurement passes before the next participant.
- [ ] On a machine's first session, the session recording has the operating system's permission to read the input devices ([The session recording](recording.md#before-the-first-session-on-a-machine)).

## The room

- [ ] The stimulus computer is on. The screen or projector is on, at the resolution and refresh rate the rig was measured at.
- [ ] The response devices are plugged in, and every button answers. The short rig measurement asks for each one, and `uv run neuroimagym gamepad` shows what a controller sends ([Controllers and calibration](../rig/controllers.md)).
- [ ] The trigger line is connected and works ([Triggers and sync](../rig/triggers.md)):
    - in fMRI, the scanner's trigger box types the key in the rig file's `triggers.sync.key`;
    - in MEG or EEG, a test code reaches the recording: in `uv run neuroimagym rig --rig <rig>`, the Triggers step's **Test: send the run start code** sends one, and the recording should show it.
- [ ] The photodiode is taped over its corner of the screen, if the rig has one.
- [ ] The short rig measurement passes. If a test fails, note it and go on: a fault serious enough to spoil the data stops the run by itself ([Measuring the rig](../rig/measure-the-rig.md)).

```bash
uv run neuroimagym rig --rig configs/<team>/rigs/<rig>.json --measure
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
| `games:` | each game, built, reset and closed, with the seconds that took |
| `output:` | the run's folder; a line before it says when the run already has data and this is another attempt |
| `seeds:` | each environment phase's seed, `pinned` or `derived` |
| `triggers:` | how the run starts and which codes go out over which line; `NOT SET:` names what the rig file leaves out |
| `audio:` | the sound output and how long after each flip its sound starts, or that sound is off |
| `inputs:` | the input devices opened, and any controller ignored |
| `>>> READY:` | the key that starts the run and the keys that stop it, with the trigger and audio settings again |

- [ ] On an acquisition rig, a `NOT SET` trigger setting means the rig file is incomplete: stop and fix it. A console that announces a dummy trigger means a test run: stop, and remove `--dummy-trigger` from the script.

## Each run

From the participant's side, a run is: a screen asking them to keep still, until the trigger; a fixation cross; each game's instructions, then the game; a closing fixation.

![The participant's screens in a run: before the trigger, fixation, instructions, the game, fixation.](../images/screens/run.png)

- [ ] The participant's screen asks them to keep their head still. When they are ready, press RETURN.
- [ ] The run then starts the way the rig says:
    - in fMRI, the console says `>>> WAITING for the scanner's trigger key`: start the scanner's sequence, and the run starts at its first trigger;
    - with a start code, the run sends it (`>>> STARTING the recording`) and starts;
    - with no sync, the run starts at RETURN.
- [ ] During the run, watch:
    - the participant: awake, still, answering;
    - both screens: the participant's, and the scanner's or the MEG's console;
    - the run's console, for warnings.
- [ ] When the run ends, the console prints `Saved run to:` and its folder. Note when it started, how it ended (played to its end, stopped, crashed), and anything unusual.
- [ ] The next run waits for RETURN again.

## When a run stops

A run stops early when the experimenter presses CTRL+ESCAPE (hold CTRL, then press ESCAPE), when its window is closed, when Ctrl+C is pressed in its terminal, or when it crashes. ESCAPE alone does nothing. The run keeps everything it recorded up to that point. A run that was quit exits with status 3. A crash exits with another status and prints its error on the console. Either way, `set -e` stops the script there, and the session recording stops with it.

- [ ] Decide whether to play the run again, carry it on where it stopped, or skip it. The decision is yours.
- [ ] Note which run stopped, when, why, and what you decided.
- [ ] Go on with the session as [Resume a stopped session](session-scripts.md#resume-a-stopped-session) describes: comment out the lines already played, then start the script again in the same session. A run played again writes its data next to the first attempt (`_02`), and nothing is overwritten.

## After the session

- [ ] The data are in the rig's data root, `<data root>/sub-<label>/ses-<NNN>/beh/`: one folder per run, a second folder for a run played again, and the session's recording ([Output and data format](../data/output.md)). Leave them as they are: never delete, rename or edit anything there by hand.
- [ ] Each run's log, `pygame_events.jsonl`, ends with a `run_end` line that says how the run ended: `finished`, `time_up`, `quit`, or the error. Check these against your notes.
- [ ] Copy the session's folder off the stimulus computer to your storage.
- [ ] Check the copy before anything is deleted from the stimulus computer: the same number of files and the same total size.
- [ ] Commit the session script as it was run, commented lines included.

`uv run neuroimagym parse-logs` later turns the runs into a BIDS dataset, with a timeline of each run for a person to check ([From the logs to BIDS](../data/parse-logs.md)).

## When it fails

- **RETURN does nothing.** The participant's window does not have the keyboard focus, and the console says so. Click the window, then press RETURN.
- **The run waits for the trigger and none comes.** The console names the key the run waits for. Check that the trigger box is on, connected, and in the mode that types that key. CTRL+ESCAPE stops the run and the script.
- **`display: flips do not lock to the refresh here`.** Frame onsets are then whatever the flip reported, not the vertical blank. Note it in the session's notes, and fix the display before the next session ([Timing](../data/timing.md#flips-and-vsync)).

Every other message and its fix are in [Troubleshooting](../troubleshooting.md).
