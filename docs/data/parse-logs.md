# From the logs to BIDS

`uv run nigym parse-logs` reads the runs in a rig's data root. It writes a behavioural BIDS dataset from their logs. It also writes a timeline of each run in words. At the end you have a dataset in `<data root>/bids/`, which needs only its `dataset_description.json`.

## Convert

```bash
uv run nigym parse-logs --rig configs/<team>/rigs/<rig>.json
```

Add `--subject sub-01` to convert one participant's runs, and `--out <folder>` to write the dataset somewhere else ([Commands](../reference/cli.md#nigym-parse-logs)).

The command reads each run that reached its trigger as one record. A record holds the run's manifest, its log and each block's log. It also holds the [session recording](../sessions/recording.md) that covers the run, if there is one. The command only reads the logs and never changes them. A run that never reached its trigger has nothing to convert. The command lists it (`skipped, never reached its trigger`) and leaves it out.

| It writes | What it holds |
|---|---|
| `sub-*/ses-*/beh/<run>_events.tsv`, `<run>_events.json` | the run's events table, and the sidecar that describes its columns |
| `derivatives/timelines/sub-*/ses-*/beh/<run>_timeline.txt` | the run in words, for a person checking it |
| `participants.tsv` | the participants converted |
| `README` | what the dataset is |

BIDS requires `dataset_description.json`, with the dataset's name and authors. You must add it yourself.

## The events table

The table has one row per screen, block, episode and button press, from the trigger on. Its rows are in order of onset. A column that does not apply holds `n/a`:

| Column | What it holds |
|---|---|
| `onset` | seconds from the trigger to the start of the event; for a button press, when its device sent it, if the session recording saw it, otherwise when the run read it |
| `duration` | seconds the event lasted: a screen lasts until the next new picture, a button press until its release |
| `trial_type` | `fixation`, `text` (instructions, a controls image, loading, an outcome, a pop-up), `block`, `episode` or `press` |
| `block` | the block the event belongs to: its folder |
| `episode` | the episode of that block, from 0 |
| `frame` | for a button press, the step it was given to; `n/a` when it went to none, such as a button press in a pop-up |
| `control` | for a button press, the control pressed |
| `read_onset` | for a button press, when the run read it |
| `outcome`, `score` | for an episode, how it ended and its score |
| `text` | a text screen's text, each line break written as `\n` |

A button press on a keyboard gets its device's time when the session recording saw it. The same is true for a box that types keys. A button press on a controller keeps the time the run read it ([Timing](timing.md#input)). The scanner's pulses, each frame and each code sent stay out of the table. They are in the logs and in the timeline.

## The timeline

`<run>_timeline.txt` is the run in words, in three parts:

- **The head** says what the run was. It gives the run's label and attempt, and the code's version and commit. It names the machine and the rig, and says how the run started. It flags a dummy trigger. It names the display, the logs and the session recording. It also says how and when the run ended.
- **The checks** give the numbers to look at. They show the scanner's pulses and their intervals, with any gap that misses a pulse. They show the flips, with the gaps that missed a refresh (on a vsync-locked display). They show the button presses given to a step and the ones given to none. They show the recording's focus changes and stalls. From the device recording, they show how much later the run read each button press. They also show the events the reader lost.
- **The timeline** lists every event in order, in seconds from the trigger (negative before it). It lists screens, blocks, episodes, and button presses with the step each went to. It lists pulses, codes sent, printed lines and missed refreshes. It lists the device events that no button press accounts for. It lists the recording's focus changes, stalls and marks. It does not list the game's frames one by one.

The command writes the table and the timeline from one join of the run's logs, `humans.standalone.run_timeline.build_timeline`. An analysis of your own can call it too.

## When it fails

If the conversion would have to choose between runs, it writes nothing. It does the same if it meets a run it cannot read. In both cases, it names each run and the reason:

- **Two attempts at one run reached the trigger.** BIDS keeps one run. Keep the attempt the session uses in the data root. Move the others out of it, into a folder of set-aside attempts. Then convert again.
- **A run in log format 1** cannot be read. Such a run comes from a version that kept no log of the run itself. Convert the other participants with `--subject`, or move that run out of the data root.

On a data root that holds rig measurements (`sub-rig/`), a conversion without `--subject` stops with `KeyError: 'start_epoch'`. Convert one participant at a time with `--subject`.

TODO: `nigym parse-logs` reads the rig measurements' folders as runs. Until it skips `sub-rig`, a conversion of the whole data root stops on them.
