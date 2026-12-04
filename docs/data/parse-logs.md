# From the logs to BIDS

`uv run nigym parse-logs` reads the runs in a rig's data root and writes a behavioural BIDS dataset from their logs, in `<data root>/bids/`, together with a timeline of each run in words.

## Convert

```bash
uv run nigym parse-logs --rig configs/<team>/rigs/<rig>.json
```

Add `--subject sub-01` to convert one participant's runs, and `--out <folder>` to write the dataset somewhere else ([Commands](../reference/cli.md#nigym-parse-logs)).

The command reads each run that reached its trigger as one record: its manifest, its log, each block's log, and the [session recording](../sessions/recording.md) that covers it, if there is one. It only reads the logs and never changes them. A run that never reached its trigger has nothing to convert, so the command lists it (`skipped, never reached its trigger`) and leaves it out.

| It writes | What it holds |
|---|---|
| `sub-*/ses-*/beh/<run>_events.tsv`, `<run>_events.json` | the run's events table, and the sidecar that describes its columns |
| `derivatives/timelines/sub-*/ses-*/beh/<run>_timeline.txt` | the run in words, for a person checking it |
| `participants.tsv` | the participants converted |
| `README` | what the dataset is |

The one file left for you to add is `dataset_description.json`, with the dataset's name and authors, which BIDS requires.

## The events table

The table has one row per screen, block, episode and button press from the trigger on, in order of onset, with `n/a` where a column does not apply:

| Column | What it holds |
|---|---|
| `onset` | seconds from the trigger to the start of the event; for a button press, when its device sent it, if the session recording saw it, otherwise when the run read it |
| `duration` | seconds the event lasted: a screen lasts until the next new picture, a button press until its release |
| `trial_type` | `fixation`, `text` (instructions, a controls image, loading, an outcome, a pop-up), `block`, `episode` or `press` |
| `block` | the block the event belongs to: its folder |
| `frames_file` | the block's recorded frames, relative to the run's own folder, not to BIDS's `/stimuli`; `n/a` when the phase kept none |
| `audio_file` | the block's recorded sound, relative to the run's own folder, not to BIDS's `/stimuli`; `n/a` when the block played none |
| `episode` | the episode of that block, from 0 |
| `frame` | for a button press, the step it was given to; `n/a` when it went to none, such as a button press in a pop-up |
| `control` | for a button press, the control pressed |
| `read_onset` | for a button press, when the run read it |
| `outcome`, `score` | for an episode, how it ended and its score |
| `text` | a text screen's text, each line break written as `\n` |

A button press on a keyboard, or on a box that types keys, gets its device's time when the session recording saw it. A button press on a controller keeps the time the run read it ([Timing](timing.md#input)). The scanner's pulses, each frame and each code sent stay out of the table: they are in the logs and in the timeline.

## The timeline

`<run>_timeline.txt` is the run in words, in three parts:

- **The head** says what the run was: its label and attempt, the code's version and commit, the machine, the rig, and how the run started, with a dummy trigger flagged. It then names the display, the logs and the session recording, and says how and when the run ended.
- **The checks** give the numbers to look at. They count the scanner's pulses, with their intervals and any gap that misses a pulse, and the flips, with the gaps that missed a refresh (on a vsync-locked display). They also count the button presses given to a step and those given to none, and the recording's focus changes and stalls. From the device recording, they give how much later the run read each button press, and the events the reader lost.
- **The timeline** lists every event in order, in seconds from the trigger (negative before it): screens, blocks, episodes, button presses with the step each went to, pulses, codes sent, printed lines and missed refreshes. It also lists the device events that no button press accounts for, and the recording's focus changes, stalls and marks, but not the game's frames one by one.

The table and the timeline both come from one join of the run's logs, `humans.standalone.run_timeline.build_timeline`, which an analysis of your own can call too.

## When it fails

When the conversion would have to choose between runs, or meets a run it cannot read, it writes nothing and names each run and the reason:

- **Two attempts at one run reached the trigger.** BIDS keeps one run. Keep the attempt the session uses in the data root. Move the others out of it, into a folder of set-aside attempts. Then convert again.
- **A run in log format 1**, recorded by a version that kept no log of the run itself, cannot be read. Convert the other participants with `--subject`, or move that run out of the data root.

On a data root that holds rig measurements (`sub-rig/`), a conversion without `--subject` stops with `KeyError: 'start_epoch'`. Convert one participant at a time with `--subject`.

TODO: `nigym parse-logs` reads the rig measurements' folders as runs; until it skips `sub-rig`, a conversion of the whole data root stops on them.
