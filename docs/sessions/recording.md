# The session recording

`neuroimagym record` records a whole session alongside its runs. It reads every input device from the operating system, with the time the OS stamped each event, and notes which application has the focus, when the machine stalled, and the marks the session adds. This page shows how a session script starts and stops it, how to run it by hand, the permissions it needs, and what its file holds. At the end, every session you run records itself, and you can read what it recorded.

## What it records

A **session recording** covers a session from its first line to its last, whatever each line runs:

- every event of every input device the OS lists (keyboards, mice, trackpads, gamepads, button boxes, trigger boxes, the machine's own HID devices), and of each device plugged in during the session, each at the time the OS stamped it when the device's report arrived;
- which application has the keyboard's focus (on Linux, under X only);
- the machine's stalls: moments when the recorder was not run at all for longer than the threshold its first line states, which a run on the same machine most likely shared;
- the marks the session adds;
- the clock: a wall time with its `perf_counter` time, at regular intervals.

The recorder runs as a process of its own, in a session of its own. No run imports it or waits on it, and a terminal's Ctrl+C does not reach it. Its times are on `perf_counter`, the clock that every process on the machine shares until the machine restarts, so they are on the runs' clock too. [Timing](../data/timing.md#input) says what that adds to each press.

| OS | What it reads | Who stamps each event |
|---|---|---|
| Linux | every `/dev/input/event*` node | the kernel, when the device's report arrives |
| macOS | every IOKit HID device | IOKit, when the device's report arrives |
| Windows | the Raw Input of every device of a kind present at the start, or of the usual kinds (keyboards, mice, joysticks, gamepads, multi-axis controllers, consumer controls) | a thread that does nothing else, when Windows hands the report over, which adds that hand-over's delay |

## In a session script

The head of a [session script](session-scripts.md) holds three recording lines:

```sh
RECORDING=$(uv run neuroimagym record start --subject "$SUBJECT" --ses "$SES" --rig "$RIG" --session-pid $$)
trap 'uv run neuroimagym record stop "$RECORDING"' EXIT
trap 'exit 130' INT TERM HUP
```

- The first line starts the recording before any run and keeps its events file in `$RECORDING`. `--session-pid $$` hands it the script's own process: when that process ends without stopping the recording (killed, crashed, its terminal closed), the recording ends by itself. If a device cannot be read, `start` fails and `set -e` stops the script there, before anything is played.
- The second line stops the recording when the script ends: after its last line, or at a line that fails or is quit.
- The third line makes Ctrl+C, a kill or a closed terminal end the script through its exit, so the second line runs in those cases too.

To note in the recording what another program played, add `uv run neuroimagym record mark "$RECORDING" "<text>"` lines to the script. A run started on its own, outside a script, plays the same way but is not recorded.

## By hand

```bash
R=$(uv run neuroimagym record start --rig configs/<team>/rigs/<rig>.json --subject sub-01 --ses 1 --session-pid $$)
uv run neuroimagym record mark "$R" "<text>"
uv run neuroimagym record stop "$R"
```

`start` requires `--session-pid`. Typed in a terminal, `$$` is that terminal's shell, so the recording ends when the terminal closes, unless `stop` ends it first. `start` refuses a process that is not running.

- `start` prints the recording's events file once the devices are open.
- `mark` adds a line, stamped when it runs.
- `stop` ends the recording, waits for its last line, counts its lines by type, and names each device unplugged during the session.
- `mark` and `stop` both say when the recorder had stopped before it was told to.

The options are in [Commands](../reference/cli.md#neuroimagym-record).

## Before the first session on a machine

Give the recorder permission to read every device, once per machine:

- **macOS**: in System Settings > Privacy & Security > Input Monitoring, switch on the app the session script is started from (Terminal, iTerm2, an editor's terminal...). If the app is not listed, add it with **+**. Then quit the app and open it again. Keyboard-type devices (the Mac's own keyboard, a trigger box that types keys) can be read only with this permission. Without it, `start` stops with `this app lacks the Input Monitoring permission`.
- **Linux**: run `sudo usermod -aG input $USER`, then log out and in again; until you do, run the session under `sg input -c "..."`. Without the group, `start` stops with `cannot be read by this user`.
- **Windows**: nothing.

Then check that it works. Start a recording, press a key and a button of each response device, and stop it:

```bash
R=$(uv run neuroimagym record start --rig configs/<team>/rigs/<rig>.json --subject sub-test --ses 1 --session-pid $$)
uv run neuroimagym record stop "$R"
```

`start` says how many devices it opened, and `stop` how many lines of each type it recorded. Each press and release is a `device_event` line in the file, naming its device by its index in the first line's `devices`. The check is filed under `sub-test`.

## Its events file

The events file sits in the session's `beh/` folder, next to the runs ([Output and data format](../data/output.md#the-session-recording)). A recording is never written over: `start` stops if a recording of that name is already there. Lines are written as they arrive and flushed to disk every second. Each line has a `type` and a `perf_time`, and lines appear in the order they arrived, which is not quite the order of their times.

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

A recording cut short, by a machine that stopped or a recorder that crashed, has no `recording_end` line, and keeps every line up to its last second. While it runs, two more files with the same name sit next to it: `_control.jsonl`, what the commands ask of the recorder, and `_errors.log`, what the recorder says went wrong. `stop` removes the first once the recording has ended (the events file holds its lines) and the second when it is empty. A recording that `stop` never reached keeps both.

!!! warning "The recording holds everything typed"
    Everything typed on the stimulus computer's keyboards during the session is in the recording, passwords included. Remove the typing before a dataset leaves the lab.

## When it fails

- **An Xbox controller on macOS is listed in `devices` but has no `device_event` line.** Apple's driver sends the controller's reports only to a reader that opened it when it was plugged in. Plug the controller in after `start` to have it recorded; it then has a `device_added` line. The runs keep their own record of its presses either way.
- **`stop` warns that a device was unplugged at a given time.** The recording holds none of that device's events after that time. Check its cable before the next session.
- **`mark` or `stop` warns that the recording has stopped, or did not end when told to.** The recorder stopped early. Its `_errors.log` says why, and the recording keeps every line up to then.

Every other message and its fix are in [Troubleshooting](../troubleshooting.md).
