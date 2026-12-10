# Troubleshooting

A run checks everything it can before the participant's screen opens, and stops at the first stage where something is wrong, with a message for the experimenter ([What happens in a run](sessions/what-happens-in-a-run.md#before-the-window)). The message says what is wrong in the terms of the part that found it. Find a message by its beginning: `<...>` stands for what changes from one message to the next. A curriculum's problems come together after its path, joined by `;`, and those of a curriculum on a rig after `<curriculum> on <rig>:`.

Fix the cause, never the message. Find out why the message came before you edit a rig file or a curriculum. An edit that only makes the message go away lets a session run with an invisible problem ([Rules for reliable data](overview/rules.md#never-run-with-an-invisible-problem)).

## Installing

- **`OSError: PortAudio library not found`** (Linux): install PortAudio, `sudo apt install libportaudio2`, and the other [system libraries](setup/install.md#system-libraries).
- **`pip install -e .` cannot find `replay-state-gym`** or another package of `gym/`: those come from the repository's folders, which only uv reads. Install with uv ([Installation](setup/install.md)).
- **`phase <N>: <backend> game '<game>' cannot start (ModuleNotFoundError: ...). Sync its extra together with every other game's, ...`**: the backend's extra is not installed. Add it to the machine's one `uv sync` line, with every other extra the machine uses. `uv sync` removes the extras it does not name. On Python older than 3.12, the `arc3` extra is never installed: let uv use the `.python-version` it pins.
- **`no language_and_experience checkout at <path>; git submodule update --init external/vgdl ...`**, **`no COOM scenario '<scenario>' at <path>; git submodule update --init external/coom ...`**: the game repository is not checked out. Run `git submodule update --init`.
- **`no baba-is-auto checkout at <path>; git submodule update --init external/baba_auto ...`** (during `uv sync`): the same, for the engine `baba_auto` compiles at install. Check it out, then run your `uv sync` line again.
- **`no ARC-AGI-3 game '<game>' in <folder>; download it once, with the network on: ...`**: fetch the game's files, `uv run python -m arc3_gym <game>`.
- **`ARC-AGI-3 game '<game>' needs ACTION6 (a click); ...`**: the game needs a pointer, which a button box has not. Play a game whose actions are ACTION1 to ACTION5.
- **`arc3 needs offline mode but the toolkit is in ...; unset the OPERATION_MODE environment variable`**: unset it.
- **An AI GameStore game cannot start, on an error of Playwright's about the browser**: the games play in the Google Chrome installed on the computer. Install Chrome (`uv run playwright install chrome` installs it too), or install Playwright's Chromium, `uv run playwright install chromium`, and set `"browser_channel": null` in the phase.
- **`ViZDoom audio on macOS requires OpenAL Soft: brew install openal-soft`**, **`COOM audio on macOS requires OpenAL Soft: ...`**: `brew install openal-soft`. Without it, ViZDoom's sound would be silence.
- **`COOM audio requires OpenAL: install libopenal1 (Ubuntu: sudo apt install libopenal1)`** (Linux): install it.
- **`this window needs PySide6: ...`** (`nigym rig`): add `--extra gui` to your `uv sync` line.
- **`this crafter's Env has no ..., which the adapter reads for cue prediction and the semantic legend. ...`**: crafter was installed from PyPI rather than the build its curricula expect. Sync the `crafter` extra, which pins that build.
- **SuperTuxKart cannot start, on a machine its package brings no game for**: the package has a game for Linux x86-64 and macOS only. Build the game, and name its binary in `STK_ENV_BIN`.
- **A `*-GMPD3-stick-nav-analog` SuperTuxKart curriculum stops on its `controls`**: its `""` action is not one of the environment's, because these curricula need `supertuxkart-gym` 0.1.6 or later and the environment has an older one. Run `uv sync --extra stk` again (with every other extra you use).

## The rig file

- **`<path>: no such rig file`**: `--rig` names a file that is not there. Make it in the rig form, `uv run nigym rig --rig <path>`. Or copy an example rig from `configs/examples/rigs/` into `configs/<team>/rigs/` ([Making a rig file](rig/make-a-rig.md)).
- **`<path>: not JSON (...)`**, **`<path>: unknown key '<key>'`**, **`'<field>' must be ...`**, **`"site" is <value>, but the file is <path>: ...`**: the file does not have the shape of a rig file ([The rig file](rig/rig-file.md)). Fix it by hand, or open it in `uv run nigym rig --rig <path>`, which writes only valid files. `site` and `rig`, when written, must be the team's folder and the file's name.
- **`"inputs": expected a list of distinct names from [...]`**: a device in the rig's `inputs` is misspelt or listed twice; the names are in the message.
- **`"inputs": every rig has the 'keyboard'`**: the experimenter starts and stops runs on the keyboard, so every rig lists it. Add `"keyboard"` to `inputs`, or open and save the rig in `nigym rig`, which always ticks it.
- **`rig: WARNING: <path> has no measured latencies beside it: ...`**: nothing was ever measured on this rig, so the time at which a frame's light and sound reach the participant is unknown. Measure it ([Measuring the rig](rig/measure-the-rig.md)); on a mock rig, the warning is expected.
- **`rig: WARNING: the rig's modality is <modality>, but it has no <fixation> ...`**: a neuroimaging rig's runs have no fixation baseline at that end. Set the rig's `start_fixation` and `end_fixation` (10 s each is usual in fMRI).

## The curriculum

- **`<path>: expected a JSON object with a "curriculum" list`**, **`unknown top-level key(s) [...]`**, **`phase <N> must be an object whose "type" is one of (...)`**, **`phase <N> has [...]; a comment starts with "##", ...`**: the file does not have the curriculum's shape ([Curriculum format](reference/curriculum.md)).
- **`"__include" must name a file next to it, got ...`**, **`<file> includes itself, through [...]`**, **`a shared phase is one JSON object`**: an include's path is relative to the file that names it, and the included file holds one phase object.
- **`phase <N>: fps: missing; ...`**: every game phase states its steps per second; the engine's own rate is never assumed.
- **`phase <N>: controls: missing; ...`**: every game phase maps its controls; there is no default map.
- **`phase <N>: controls: [...] are not control names; ...`**, **`... is no control name a curriculum may use (...)`**: a name no device has. The names are in `humans/inputs/control_names.py`.
- **`phase <N>: controls: [...] are the experimenter's keys, which no game may bind; ...`**, or the same for a menu's, hint's, message's or survey's control: RETURN, ESCAPE, the function keys and the modifiers are the experimenter's. Bind the action to another control, and change the instructions' text and the controls image to match.
- **`phase <N>: instructions: give a duration, controls_to_dismiss, or both`**, **`instructions: title: missing ...`**, **`instructions: unknown field(s) [...]`**: see [Instructions](reference/curriculum.md#instructions).
- **`... text: ![<alt text>](<image path>): cannot read <file> (...); an image's path is from <configs folder>`**: an image line names a file that is not there, or not a PNG or JPEG; its path starts from `configs/`.
- **`phase <N>: include_on_resume: only for the non-game phases the curriculum opens with, ...`**: only the phases before the curriculum's first game phase can open a resumed run.
- **`phase <N>: advance_on: only in mode 'episode' ...`**, **`phase <N>: rewind_on: [...] cannot be rewound; ...`**: see [Game](reference/curriculum.md#game).
- **`subject '<subject>': BIDS needs sub-<letters or digits>, ...`**: give `--subject` as `sub-` followed by letters and digits only.
- **`<curriculum>: no letter or digit in its name to make a BIDS task label from`**: rename the file; its path after `curricula/` is the task label.
- **`the following arguments are required: --ses, --run`**: a run must say which session and which run it is. A session script passes its session to every run and gives each run its own number; at the desk, `uv run nigym next-session --subject <subject> --rig <rig>` prints the next free session.

## The curriculum on the rig

- **`phase <N>: needs [...], which none of <rig>'s inputs has (...)`**: the curriculum maps a controller's button or stick direction that no input device of the rig has. Add the device to the rig's `inputs`, or play the curriculum on a rig that has it. A keyboard curriculum plays on every rig.
- **`phase <N>: controls: <combo> uses '<key>', the key <rig>'s scanner types at every volume (its triggers.sync.key)`**: the game would act at every volume. Bind it to another control.
- **`--duration <s>: <rig>'s fixations take <s> s ...`**: the run would be all fixation. Give a longer `--duration`, or shorten the rig's fixations.

Before the window opens, the run builds each environment and checks the curriculum's `controls` against its action space; a problem found there comes inside `phase <N>: <backend> game '<game>' cannot start (...)`:

- **`controls: "" missing: the env's action space is ...`**: a real-time phase steps every frame, so it needs the action of no control held. Add `""` with the environment's no-op, or set `"is_turn_based": true` to step only on button presses.
- **`controls: "": ...: the env's action is MultiBinary(...)`**: in a `MultiBinary` environment, no control held is every button up already. Remove the `""` entry.
- **`controls: '<combo>': <value> is not an action of the env's <space>`**, **`... a whole stick axis is never held, ...`**: see [Controls](reference/curriculum.md#controls); the backend's README says what its indices mean.
- **`fps=<n> but the game steps at <n> Hz (...); set frame_skip so they match`** (AI GameStore, SuperTuxKart): the phase's `fps` must be the game's rate over its `frame_skip`.
- **`COOM audio needs fps=35 and is_turn_based=false (one Doom tic per step)`**: a COOM phase with sound plays one Doom tic per step.

## Controllers and calibration

- **`no "<kind>" is plugged in (joysticks SDL sees: ...)`**: the rig lists a controller in `inputs` and none of that kind is connected. Plug it in (a Current Designs GMPD3 on its 932 interface, in joystick mode). Or remove it from the rig's `inputs` if the rig plays without it.
- **`no calibration of '<controller>' in <folder>, and its stick controls are required`**: the curriculum maps a stick, and this computer never calibrated the controller. Run `uv run nigym gamepad` with it plugged in ([Controllers and calibration](rig/controllers.md)).
- **`<file>: calibrates the axes [...], but '<controller>' has [...]`**: the newest calibration was made on another kind of controller of the same name. Calibrate again.
- **`<file>: format: expected <n>, got ... (a calibration of another layout)`**: the calibration was written by another version of NeuroimaGym. Calibrate again. The old files can stay, because a run reads only the newest file of each controller, or the one given with `--calibration`.
- **`<file>: axes.<axis>: its centre drifts <d>, as far as its stop on its <side> side (...)`**: the stick came back from a push as far from centre as its stop. Calibrate again, and keep your hands off the stick while the tool measures the centre. If the tool refuses the calibration again, the stick is worn or the pad needs zeroing.
- **`<file>: a calibration of '<device>', which is not a controller opened (...)`**, **`<file>: a second calibration of '<device>', ...`**: a `--calibration` file names a device that is not plugged in, or two name the same one. Pass one file per controller plugged in.
- **`<file>: not JSON (...)`**, **`<file>: ... expected ...`**: the calibration file is damaged. Calibrate again, or pass a good file with `--calibration`.
- **`calibration: '<device>' is read through <file>, in the folder of versions before 0.2.0; copy its files to <folder>`**: the calibrations made before 0.2.0 are in `~/.config/fmri-gym/pads/`; copy them into the folder named. Keep the old folder: other programs read it, and each new calibration is copied to it.

## Triggers

- **`triggers: backend '<backend>' needs a port (e.g. ...)`**: set `triggers.port` in the rig file (`nigym rig` lists the ports it finds). Or set `triggers.backend` to `"null"` to run without codes.
- **`triggers: the <backend> backend needs the <package> package (pip install <package>)`**: add `--extra triggers` to your `uv sync` line, or set the backend to `"null"`.
- **`triggers: cannot open <backend> triggers on <port>: ...`**: the device is unplugged, the port is wrong, or this account may not open it (on Linux, `/dev/ttyUSB*`, `/dev/parport*` and `/dev/hidraw*` need a group or a udev rule). Check them, or set the backend to `"null"`.
- **`triggers: sync.mode "send" sends scanner_start on the trigger line, so triggers.backend must not be "null"`**: a `send` start needs a trigger line. Choose its backend, or use the sync mode `wait` or `none`.
- **`triggers: code ...`**, **`frame_bits ...`**, **`unknown ...`**, **`triggers: input code ...`**: the codes must not share a bit with each other or with the frame bits. An input code is one bit of a control of the rig's inputs ([Triggers and sync](rig/triggers.md)).
- **`NOT SET: sync.mode, backend`** on the console's `triggers:` line: the rig file sets neither field, so it says neither how the run starts nor where its codes go, and the run waits for `=` and sends nothing. On an acquisition rig, stop and complete the rig file.

## Sound

- **`audio: no usable output device (...)`**, **`audio: this output reports no DAC timestamps, so sound cannot be placed against the flips`**: make another output the operating system's default (`uv run python -m sounddevice` lists them). Or set `"has_audio": false` in the rig file for a silent run, which still logs the game's sound.

## During a run

- **`audio: the game makes <x> ms of sound per step but steps every <y> ms (...)`**: a game with sound must play at its engine's own rate, or its sound cannot follow the picture. That rate is 35 steps per second over `frame_skip` for ViZDoom and 59.92 for the Genesis cores; in general, it is 1000 divided by the first number of the message. Set the phase's `fps` to it, or set `"has_audio": false` on the phase.
- **`rewind_on: the <backend> adapter's capture returns no savestate to go back to`**: only a backend whose savestate is taken every frame can rewind. Remove `rewind_on` from the phase.
- **`phase <N> (<game>): fps <n> against the engine's own <n> -- the game plays at <x>x its real speed`**: not an error. The block plays slower or faster than the game was made for, and the manifest records the speed.
- **The run stopped and the session script with it**: the run was either quit (CTRL+ESCAPE, the window closed, Ctrl+C), exiting with status 3, or stopped on an error, which the console shows. Decide whether to play it again, skip it or resume it ([Running a session](sessions/run-a-session.md)).
- **Frames come late** (`pacing_reset` lines in a block's log, or missed refreshes in its timeline): run `uv run python -m humans.outputs.display --fullscreen` to check that the display locks to its refresh. Run nothing else on the stimulus computer ([Timing](data/timing.md)).

## Resuming and looping

- **`resume: <run> played this curriculum to its end`**: there is nothing to carry on. Start over without `--resume`, or add `--loop` to start the curriculum again.
- **`resume: phase <N>, the last game <run> played, is not the same game in this curriculum (... changed)`**: the curriculum changed since that run, in a field that makes it another game ([Resuming a changed curriculum](reference/curriculum.md#resuming-a-changed-curriculum)). Put the named fields back, or start over without `--resume`.
- **`<run> stopped phase <N> mid-episode, and the <backend> backend keeps no savestate to carry it on`**: that backend cannot restore an episode. Start over without `--resume`, or start at a later phase.
- **`loop: plays the curriculum until the run's duration, and it has none`**: give `--loop` a `--duration`.

## The session recording

Before a machine's first session, give the recorder the right to read every input device ([The session recording](sessions/recording.md)). On macOS, give the Input Monitoring permission to the app that starts the session. On Linux, the account that runs the session must be in the `input` group. On Windows, the recorder needs no permission.

- **`neuroimagym record: /dev/input/eventN (<name>) cannot be read by this user`** (Linux): `sudo usermod -aG input $USER`, then log out and in again, or start it under `sg input -c "..."` until then.
- **`neuroimagym record: this app lacks the Input Monitoring permission, ...`** (macOS): open System Settings > Privacy & Security > Input Monitoring. Switch on the app that starts the session: the terminal, or the editor whose terminal runs it. If the app is not listed, add it with **+**. Then quit and reopen that app.
- **`neuroimagym record: perf_counter reads ...`**, **`neuroimagym record: perf_counter is ... off mach absolute time, ...`**: this Python's clock is not the one the operating system stamps its events with. Use the Python the project pins, through `uv run`.
- **`neuroimagym record: Windows would not send this process the devices' raw input (error N)`**: start the session from the desktop of the account logged in at the rig. Do not start it through a remote service.
- **`neuroimagym record: no device reader for <platform>`**: a session cannot be recorded on this operating system.
- **`neuroimagym record: a recording named <name> is already in <folder>, and a recording is never written over`**: two recordings of the session started within the same second. Start it again.
- **`neuroimagym record: the session's process N is not running, so its recording would end at once`**: `--session-pid` names no running process. A session script passes its own, `$$`.
- **`the following arguments are required: --session-pid`**: add `--session-pid $$` at the end of the script's `nigym record start` line.
- **`neuroimagym record: the recorder wrote nothing in ... s; its errors: ...`**: the recorder did not open the devices in time; its errors say where it stopped.
- **An Xbox controller on macOS is in the recording's `devices` but has no `device_event` line**: Apple's driver sends its reports only to a reader that opened it when it was plugged in. Plug it in after `start`. The runs keep their own record of its button presses either way.
- **`... (plugged in during the recording, as device N)`** in the recording's `_errors.log`: the recorder could not read a device plugged in mid-session, for one of the reasons above. The recording has its `device_added` line, with the error, but none of its events.
- **`neuroimagym record: WARNING: '<name>' (device N) was unplugged at HH:MM:SS: ...`** (`stop`): the recording holds none of its events after that time, though the runs still have their own times for its button presses. Check its cable before the next session.
- **`neuroimagym record: WARNING: the recording <events file> has stopped, so this mark is not in it: ...`** (`mark`), **`... did not end when told to: ...`** (`stop`): the recorder stopped before the session ended. The message says when its last line was written and names its `_errors.log`, which says why.

## From the logs to BIDS

`nigym parse-logs` checks every run before it writes anything, and lists each run it cannot convert under *nothing was written* ([From the logs to BIDS](data/parse-logs.md)).

- **`<run label>: N attempts reached the trigger, and BIDS keeps one run`**: the run was played again (its folders end in `_02`, `_03`...), and more than one attempt reached the scanner. Move the attempts the session does not use out of the data root, then convert again.
- **`<run folder>: log format 1, recorded before runs kept a log of their own`**: the run never logged its screens and button presses outside its blocks. Convert another participant (`--subject`), or move the run out of the data root.
- **`skipped, never reached its trigger: <run folder>`** is no error: that attempt stopped before the scanner started, and has nothing to convert.
