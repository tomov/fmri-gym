# The session recording

`nigym record` records a whole session alongside its runs. It reads every input device from the operating system, with the time the OS stamped each event. It also notes which application has the focus, when the machine stalled, and the marks the session adds. This page shows how a session script starts and stops it, and how to run it by hand. It also shows the permissions it needs and what its file holds. At the end, every session you run records itself, and you can read what it recorded.

## What it records

A **session recording** covers a session from its first line to its last, whatever each line runs:

- every event of every input device the OS lists, and of each device plugged in during the session. These devices include keyboards, mice, trackpads, controllers, button boxes, trigger boxes and the machine's own HID devices. Each event has the time the OS stamped on it when the device's report arrived;
- which application has the keyboard's focus (on Linux, under X only);
- the machine's stalls: moments when the recorder did not run at all for longer than a threshold. The recording's first line states the threshold. A run on the same machine most likely shared each stall;
- the marks the session adds;
- the clock: a wall time with its `perf_counter` time, at regular intervals.

The recorder runs as a process of its own, in an operating-system session of its own. No run imports it or waits on it. A terminal's Ctrl+C does not reach it. Its times are on `perf_counter`, the clock that every process on the machine shares until the machine restarts. So they are on the runs' clock too. [Timing](../data/timing.md#input) says what that adds to each button press.

| OS | What it reads | Who stamps each event |
|---|---|---|
| Linux | every `/dev/input/event*` node | the kernel, when the device's report arrives |
| macOS | every IOKit HID device | IOKit, when the device's report arrives |
| Windows | the Raw Input of every device of a kind present at the start, or of the usual kinds (keyboards, mice, joysticks, gamepads, multi-axis controllers, consumer controls) | a thread that does nothing else, when Windows hands the report over, which adds that hand-over's delay |

## In a session script

The head of a [session script](session-scripts.md) holds three recording lines:

```sh
RECORDING=$(uv run nigym record start --subject "$SUBJECT" --ses "$SES" --rig "$RIG" --session-pid $$)
trap 'uv run nigym record stop "$RECORDING"' EXIT
trap 'exit 130' INT TERM HUP
```

- The first line starts the recording before any run and keeps its events file in `$RECORDING`. `--session-pid $$` hands it the script's own process. When that process ends without stopping the recording (killed, crashed, its terminal closed), the recording ends by itself. If `start` cannot read a device, it fails. `set -e` then stops the script there, before it plays anything.
- The second line stops the recording when the script ends. The script ends after its last line, or at a line that fails or is quit.
- The third line makes Ctrl+C, a kill or a closed terminal end the script through its exit. So the second line runs in those cases too.

To note in the recording what another program played, add `uv run nigym record mark "$RECORDING" "<text>"` lines to the script. A run started on its own, outside a script, plays the same way. No session recording covers such a run.

## By hand

```bash
R=$(uv run nigym record start --rig configs/<team>/rigs/<rig>.json --subject sub-01 --ses 1 --session-pid $$)
uv run nigym record mark "$R" "<text>"
uv run nigym record stop "$R"
```

`start` requires `--session-pid`. Typed in a terminal, `$$` is that terminal's shell. So the recording ends when the terminal closes, unless `stop` ends it first. `start` refuses a process that is not running.

- `start` prints the recording's events file once the devices are open.
- `mark` adds a line, stamped when it runs.
- `stop` ends the recording, waits for its last line and counts its lines by type. It also names each device unplugged during the session.
- `mark` and `stop` both say when the recorder had stopped before it was told to.

The options are in [Commands](../reference/cli.md#nigym-record).

## Before the first session on a machine

Give the recorder permission to read every device, once per machine:

- **macOS**: open System Settings > Privacy & Security > Input Monitoring. Switch on the app that you start the session script from (Terminal, iTerm2, an editor's terminal...). If the app is not in the list, add it with **+**. Then quit the app and open it again. The recorder needs this permission to read keyboard-type devices (the Mac's own keyboard, a trigger box that types keys). Without it, `start` stops with `this app lacks the Input Monitoring permission`.
- **Linux**: run `sudo usermod -aG input $USER`, then log out and in again. Until you do, run the session under `sg input -c "..."`. Without the group, `start` stops with `cannot be read by this user`.
- **Windows**: nothing.

Then check that it works. Start a recording, press a control on each input device, and stop it:

```bash
R=$(uv run nigym record start --rig configs/<team>/rigs/<rig>.json --subject sub-test --ses 1 --session-pid $$)
uv run nigym record stop "$R"
```

`start` says how many devices it opened. `stop` says how many lines of each type it recorded. Each button press and each release is a `device_event` line in the file. The line names its device by its index in the first line's `devices`. The recorder files the check under `sub-test`.

## Its events file

The events file sits in the session's `beh/` folder, next to the runs ([Output and data format](../data/output.md#the-session-recording)). `start` never writes over a recording. It stops if a recording of that name is already there. The recorder writes each line as it arrives, and flushes the file to disk every second. Each line has a `type` and a `perf_time`. Lines appear in the order they arrived. That order can differ a little from the order of their times.

| `type` | What it is | Fields |
|---|---|---|
| `recording_start` | the first line, written once the devices are open | a `perf_time` with its `wall_time`, which place the recording on a run's clock; `subject`, `session`; the `reader` and its `clock`; the `devices`, by index; the `sources` (what makes each type of line, and when it is stamped); the `rig`; `recorder_pid`, `session_pid`; the `versions` of the code and the `platform` |
| `device_event` | one event of a device, stamped by the OS | `device`, its index; the OS's own fields: on Linux, evdev's `event_type`, `code`, `value`; on macOS, USB HID's `usage_page`, `usage`, `value`, plus `bytes` (hex) for a value longer than an integer holds; on Windows, a keyboard's `make_code`, `flags`, `vkey` and `value` (1 down, 0 up, 2 repeated while held), a HID device's `usage_page`, `usage`, `value`, and a mouse's report as Raw Input gives it |
| `device_report` | on Windows, a HID report the device's parser refuses, kept whole | `device`, `report` (hex) |
| `device_added` | a device plugged in during the session | its identity, as in `devices`; `device`, its index from then on; `error` when the OS would not let it be read |
| `device_gone` | a device unplugged; nothing more of it is recorded | `device` |
| `window_focus` | another application has taken the focus, stamped when seen | `process`, `pid` |
| `stall` | the recorder was not run for longer than its `sources` says | `perf_time`, when it should have run; `duration_ms` |
| `mark` | a line added by `mark` | `text`, `wall_time` |
| `clock` | the two clocks, at regular intervals | `wall_time` with its `perf_time` |
| `session_ended` | the session's own process found gone; the recording ends | `pid` |
| `recording_end` | the last line | `how` (`stopped`, or `session_ended`); `counts`, the lines by type; `devices_added`, `devices_gone` |

A recording cut short, by a machine that stopped or a recorder that crashed, has no `recording_end` line. It keeps every line up to its last second. While it runs, two more files with the same name sit next to it. `_control.jsonl` holds what the commands ask of the recorder. `_errors.log` holds what the recorder says went wrong. `stop` removes `_control.jsonl` once the recording has ended (the events file holds its lines). It removes `_errors.log` when that file is empty. A recording that `stop` never reached keeps both.

!!! warning "The recording holds everything typed"
    Everything typed on the stimulus computer's keyboards during the session is in the recording, passwords included. Remove the typing before a dataset leaves the lab.

## When it fails

- **An Xbox controller on macOS is listed in `devices` but has no `device_event` line.** Apple's driver sends the controller's reports only to a reader that opened it when it was plugged in. Plug the controller in after `start` to have it recorded. It then has a `device_added` line. The runs keep their own record of its button presses either way.
- **`stop` warns that a device was unplugged at a given time.** The recording holds none of that device's events after that time. Check its cable before the next session.
- **`mark` or `stop` warns that the recording has stopped, or did not end when told to.** The recorder stopped early. Its `_errors.log` says why, and the recording keeps every line up to then.

Every other message and its fix are in [Troubleshooting](../troubleshooting.md).
