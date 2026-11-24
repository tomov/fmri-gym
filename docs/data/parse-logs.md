# From the logs to BIDS

`uv run neuroimagym parse-logs` reads the runs in a rig's data root and writes a behavioural BIDS dataset from their logs, together with a timeline of each run in words. At the end you have a dataset in `<data root>/bids/`, which needs only its `dataset_description.json`.

## Convert

```bash
uv run neuroimagym parse-logs --rig configs/<team>/rigs/<rig>.json
```

Add `--subject sub-01` to convert one participant's runs, and `--out <folder>` to write the dataset somewhere else ([Commands](../reference/cli.md#neuroimagym-parse-logs)).

The command reads each run that reached its trigger as one record: its manifest, its log, each block's log, and the [session recording](../sessions/recording.md) that covers it, if there is one. The logs are only read, never changed. A run that never reached its trigger has nothing to convert, so it is listed (`skipped, never reached its trigger`) and left out.

| It writes | What it holds |
|---|---|
| `sub-*/ses-*/beh/<run>_events.tsv`, `<run>_events.json` | the run's events table, and the sidecar that describes its columns |
| `derivatives/timelines/sub-*/ses-*/beh/<run>_timeline.txt` | the run in words, for a person checking it |
| `participants.tsv` | the participants converted |
| `README` | what the dataset is |

`dataset_description.json`, with the dataset's name and authors, is required by BIDS and is yours to add.

## The events table

The table has one row per screen, block, episode and press of a control from the trigger on, in order of onset, with `n/a` where a column does not apply:

| Column | What it holds |
|---|---|
| `onset` | seconds from the trigger to the start of the event; for a press, when its device sent it, if the session recording saw it, otherwise when the run read it |
| `duration` | seconds the event lasted: a screen lasts until the next new picture, a press until it is let go |
| `trial_type` | `fixation`, `text` (instructions, a controls image, loading, an outcome, a pop-up), `block`, `episode` or `press` |
| `block` | the block the event belongs to: its folder |
| `episode` | the episode of that block, from 0 |
| `frame` | for a press, the step it was given to; `n/a` when it went to none, such as a press in a pop-up |
| `control` | for a press, the control pressed |
| `read_onset` | for a press, when the run read it |
| `outcome`, `score` | for an episode, how it ended and its score |
| `text` | a text screen's text, each line break written as `\n` |

A key press, from a keyboard or a box that types keys, gets its device's time when the session recording saw it. A controller's press keeps the time the run read it ([Timing](timing.md#input)). The scanner's pulses, each frame and each code sent stay out of the table: they are in the logs and in the timeline.

## The timeline

`<run>_timeline.txt` is the run in words, in three parts:

- **The head** says what the run was: its label and attempt, the code's version and commit, the machine, the rig and how the run started (a dummy trigger is flagged), the display, the logs, the session recording, and how and when the run ended.
- **The checks** give the numbers to look at: the scanner's pulses and their intervals, with any gap that misses a pulse; the flips, with the gaps that missed a refresh (on a vsync-locked display); the presses given to a step and the ones given to none; the recording's focus changes and stalls; and from the device recording, how much later the run read each press, and the events the reader lost.
- **The timeline** lists every event in order, in seconds from the trigger (negative before it): screens, blocks, episodes, presses with the step each went to, pulses, codes sent, printed lines, missed refreshes, device events no press accounts for, and the recording's focus changes, stalls and marks. It does not list the game's frames one by one.

The table and the timeline are both written from one join of the run's logs, `humans.standalone.run_timeline.build_timeline`, which an analysis of your own can call too.

## When it fails

When the conversion would have to choose between runs, or meets a run it cannot read, it writes nothing, and names each run and the reason:

- **Two attempts at one run reached the trigger.** BIDS keeps one run. Keep the attempt the session uses in the data root, move the others out of it into a folder of set-aside attempts, and convert again.
- **A run in log format 1**, recorded by a version that kept no log of the run itself, cannot be read. Convert the other participants with `--subject`, or move that run out of the data root.

On a data root that holds rig measurements (`sub-rig/`), a conversion without `--subject` stops with `KeyError: 'start_epoch'`. Convert one participant at a time with `--subject`.

TODO: `neuroimagym parse-logs` reads the rig measurements' folders as runs; until it skips `sub-rig`, a conversion of the whole data root stops on them.
