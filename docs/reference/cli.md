# Command reference

`nigym`, or `neuroimagym` in full, is one command with a subcommand per tool, and its usage lines show whichever name started it. Run a subcommand from the repository as `uv run nigym <subcommand>`; `uv run nigym` alone lists the subcommands, and `uv run nigym --version` prints the version.

A session script written before 0.2.0 still plays: each command of before 0.2.0 runs the subcommand it became ([Changelog](https://github.com/hyruuk/neuroimagym/blob/main/CHANGELOG.md)), with the same options, and says so on the console.

Each section below is a subcommand's `--help`, generated from the command itself by `tools/docs_tables.py`; the test suite fails when it is out of date.

<!-- generated:cli start -->
## nigym play

Play one run: a curriculum on a rig, for one participant.

```text
usage: nigym play [-h] [--subject SUBJECT] --curriculum CURRICULUM --ses SES --run RUN
                  [--duration DURATION] [--resume] [--loop] --rig RIG [--skip-load-games]
                  [--dummy-trigger] [--calibration CALIBRATION]

Play one run: a curriculum on a rig, for one participant.

options:
  -h, --help            show this help message and exit
  --subject SUBJECT     BIDS subject: sub-<letters/digits>
  --curriculum CURRICULUM
                        the run's curriculum file (its format: docs/reference/curriculum.md)
  --ses SES             BIDS session number, from 1: which scanning session this run belongs to. A
                        session script takes it once and passes it to every run (nigym next-
                        session)
  --run RUN             this task's run number in the session, from 1: which run of the design
                        this is, so it stays the same however the session went. A run that already
                        has data is re-acquired beside it, never overwritten
  --duration DURATION   the run's length in seconds from the scanner trigger, the rig's fixations
                        included: the phases stop in time for the rig's end_fixation, whatever is
                        playing. Default: play the curriculum to its end
  --resume              carry on from where this subject's latest run of this curriculum (any
                        session) stopped, mid-block included. Default: start at the beginning
  --loop                when the curriculum ends before --duration, play it again from its first
                        phase, until --duration (which it needs)
  --rig RIG             the rig file it is played on, e.g. configs/examples/rigs/laptop.json: it
                        says the window, input devices, audio and data root
  --skip-load-games     do not build, reset and close each game once before the window. Default:
                        do, so a game that cannot start fails before the participant screen
  --dummy-trigger       a test: start without waiting for the experimenter or the scanner. Said on
                        the console and recorded in the manifest
  --calibration CALIBRATION
                        a controller's calibration file to read it through, once per controller
                        (nigym gamepad writes them). Default: the controller's newest
```

## nigym rig

Make, check or change a rig file in a form; --measure measures the rig.

```text
usage: nigym rig [-h] [--rig RIG] [--measure] [--measurements MEASUREMENTS] [--long]
                 {report,pool} ...

Make, check or change a rig file in a form, or measure the rig (--measure), making its file first
when it is missing or invalid. report and pool re-file and stack the rig measurements already
filed.

positional arguments:
  {report,pool}
    report              re-file rig measurements already run: their reports and the data root's
                        rigmeasurements.tsv, with this version
    pool                stack every rig measurement under the roots into one table

options:
  -h, --help            show this help message and exit
  --rig RIG             the rig file, e.g. configs/<team>/rigs/<rig>.json; made when missing.
                        Without it, a window asks which rig
  --measure             measure the rig rather than open its form (under a minute)
  --measurements MEASUREMENTS
                        with --measure, the measurements to take, comma-separated, from display,
                        frames, triggers, controls, photodiode (default: tick them in a window, or
                        every one when there is no screen)
  --long                with --measure, measure the rig at length (about 25 minutes): once per
                        rig, and after any hardware, driver or OS change
```

### nigym rig report

```text
usage: nigym rig report [-h] [--data-root DATA_ROOT] folders [folders ...]

positional arguments:
  folders               rig measurement folders

options:
  -h, --help            show this help message and exit
  --data-root DATA_ROOT
                        the data root whose rigmeasurements.tsv to write (default: data)
```

### nigym rig pool

```text
usage: nigym rig pool [-h] [--out OUT] roots [roots ...]

positional arguments:
  roots       data roots to look for rig measurements in

options:
  -h, --help  show this help message and exit
  --out OUT   file to write (default: stdout)
```

## nigym gamepad

Calibrate the controller plugged in, see what it sends, tune its sticks.

```text
usage: nigym gamepad [-h] [--rig RIG.json]

Calibrate the controller plugged in, see what it sends and what neuroimagym makes of it, and tune
how its stick axes are read, with the buttons along the top. Calibrations are kept in
$XDG_CONFIG_HOME/neuroimagym/pads

options:
  -h, --help      show this help message and exit
  --rig RIG.json  the rig file whose "inputs" to look for (default: any controller)
```

## nigym next-session

Print a subject's next free session number, for a session script.

```text
usage: nigym next-session [-h] --subject SUBJECT --rig RIG

Print a subject's next free BIDS session number (001, 002, ...).

options:
  -h, --help         show this help message and exit
  --subject SUBJECT  BIDS subject: sub-<letters/digits>
  --rig RIG          the rig file whose data root holds the BIDS tree, <root>/sub-XX/ses-NNN/
```

## nigym record

Record a session's input devices from the OS: start, mark, stop.

```text
usage: nigym record [-h] {start,mark,stop} ...

Record a session: every input device, read from the OS with the OS's own time, the session's marks
and the clock.

positional arguments:
  {start,mark,stop}
    start            open every input device and record until stopped; prints the recording's
                     events file
    mark             add a line to the recording, stamped now
    stop             end the recording and wait for its last line

options:
  -h, --help         show this help message and exit
```

### nigym record start

```text
usage: nigym record start [-h] --rig RIG --subject SUBJECT --ses SES --session-pid SESSION_PID

options:
  -h, --help            show this help message and exit
  --rig RIG             the rig file: its data root
  --subject SUBJECT     sub-<label>
  --ses SES             the session number, from 1
  --session-pid SESSION_PID
                        the session's own process, a script's $$: the recording ends when it ends
```

### nigym record mark

```text
usage: nigym record mark [-h] recording text

positional arguments:
  recording   the recording's events file, as start printed it
  text        what the line says

options:
  -h, --help  show this help message and exit
```

### nigym record stop

```text
usage: nigym record stop [-h] recording

positional arguments:
  recording   the recording's events file, as start printed it

options:
  -h, --help  show this help message and exit
```

## nigym parse-logs

Write a behavioural BIDS dataset, and each run's timeline, from the runs' logs.

```text
usage: nigym parse-logs [-h] --rig RIG [--subject SUBJECT] [--out OUT]

Write a behavioural BIDS dataset, and each run's timeline, from the runs' logs in a rig's data
root.

options:
  -h, --help         show this help message and exit
  --rig RIG          the rig file: its data root holds the runs
  --subject SUBJECT  convert this subject's runs only
  --out OUT          the dataset's folder (default: <data root>/bids)
```
<!-- generated:cli end -->
