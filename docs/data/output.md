# Output and data format

Each run writes one folder as it plays, named the way BIDS names runs, and each session's recording sits next to its runs. [From the logs to BIDS](parse-logs.md) turns these folders into a BIDS dataset.

## The layout

```text
<data root>/sub-01/ses-001/beh/
  sub-01_ses-001_task-aleLevelsPong_run-001/            a run
    manifest.json                                      what the run was
    pygame_events.jsonl                                what the run read, showed, sent and printed
    block-02_ale_Pong-v5/                              a block: what its game did
      game_events.jsonl
      frames.h5
      audio.h5
  sub-01_ses-001_task-aleLevelsPong_run-001_02/         the same run, played again
  sub-01_ses-001_task-aleLevelsPong_run-002/            the session's second run of that curriculum
  sub-01_ses-001_session-20261124T101500_events.jsonl   the session recording
```

The data root is the rig file's `data_root`, or `data` when the rig file sets none; a relative path starts from the folder the run is started in, the repository root. The participant's folder is their BIDS label, given with `--subject`: `sub-` followed by letters and digits. The session and run numbers are `--ses` and `--run`, written with three digits. Both are required, because the numbers come from the session's design and never from what is on the disk ([Session scripts](../sessions/session-scripts.md)).

A block's folder is named `block-NN_<backend>_<game>`: the phase's index in the curriculum, the backend, and the last part of the game's id (`ALE/Pong-v5` gives `Pong-v5`, and a `:` becomes `_`). A phase played again in the same run, under `--loop`, writes a folder ending in `_2`, `_3`. A run that carries on an earlier one with `--resume` starts with the block it carries on, under that block's index.

The same tree holds the rig measurements, under `sub-rig` ([Measuring the rig](../rig/measure-the-rig.md)), and the BIDS dataset that `nigym parse-logs` writes, in `bids/`.

## The task label

The **task label** is the curriculum's path after its `curricula/` folder, without `.json`, with its words joined in camelCase (BIDS labels are letters and digits only):

| Curriculum | Task label |
|---|---|
| `configs/curricula/ale/levels/pong.json` | `aleLevelsPong` |
| `configs/curricula/minihack/levels/room5x5.json` | `minihackLevelsRoom5x5` |
| `configs/curricula/vgdl/all.json` | `vgdlAll` |
| `configs/curricula/aigamestore/game7-GMPD3-stick-nav.json` | `aigamestoreGame7GMPD3StickNav` |

A level therefore keeps its task label whichever session plays it. A file outside any `curricula/` folder is labelled by its file name alone, and a team's curriculum by its path after its own `curricula/` folder, so `configs/<team>/curricula/aigamestore/game7.json` and `configs/curricula/aigamestore/game7.json` get the same task label. Moving or renaming a curriculum changes its task label, and with it the seeds of its runs and the earlier runs that `--resume` finds. Leave a recorded curriculum where it is.

## Attempts

A run's **label**, `sub-01_ses-001_task-aleLevelsPong_run-001`, names the run and sets the seeds of every game phase that does not pin its own. A run whose folder already exists plays again in the next free folder beside it, `..._02`, then `_03`: nothing is overwritten, and the attempt that stopped stays where it is. The suffix names the folder only: the manifest's `run` records the same label with the `attempt` number, so every attempt at a run plays the same episodes. Before playing again, the console says that the run already has data and which attempt this is.

Tell attempts apart afterwards from their own records (the manifest, and the run log's last line). Never delete or rename a folder to tell them apart. [`nigym parse-logs`](parse-logs.md) refuses a run that has two attempts which reached the trigger, and names them.

## manifest.json

The manifest is written first, as soon as the run's folder is made, and rewritten in full as each part of the run opens and each phase ends. It says what the run was, and what its logs are read with:

| Key | What it holds |
|---|---|
| `log_format` | the `format` (`neuroimagym-log`) and `version` of the logs |
| `subject` | the participant's label |
| `run` | the run's `label` and its `attempt` number |
| `seeds` | the label the seeds are derived from, and for each game phase whether its seed is `pinned` or `derived` |
| `curriculum`, `curriculum_path` | the curriculum as played, every include resolved and every seed filled in, and its file |
| `rig` | the rig file as read, every default written out |
| `dummy_trigger`, `skip_load_games` | the test switches |
| `duration`, `loop` | the run's `--duration` and `--loop` |
| `resumed_from` | for a run with `--resume`, the run it carried on and where; `null` otherwise |
| `versions` | NeuroimaGym's version, its git commit (`-dirty` when files were edited), and the versions of Python, numpy, pygame and SDL |
| `platform` | the operating system, the machine, its host name, and the clock behind `perf_counter` |
| `audio` | the sound output, its measured delay and the delay chosen, or that sound is off |
| `inputs` | the input devices opened, each controller with its calibration file and that file's contents, and any joystick ignored |
| `display` | the window opened: its size, fullscreen or not, the monitor, the measured `vsync`, the `refresh_rate`, the SDL driver |
| `start_epoch`, `trigger_perf` | the trigger's wall time and its `perf_counter` time: the run clock's zero |
| `phases` | one entry per phase played, in order: its `index` (`null` for the rig's fixations, flagged `start_of_run` or `end_of_run`), `type`, `onset` and `offset` in run time, and what its type adds: a message's `text`, a survey's `responses`, a block's summary (as in its `block_end` line), folder (`data_dir`), speed against the engine's own rate, pop-up events and instructions |
| `triggers` | the trigger settings, the ones the rig file left out (`defaulted`), the line opened (`active`), and each start, stop and episode code sent, with its `run_time` |

## The run's log: pygame_events.jsonl

`pygame_events.jsonl` holds what the run read, showed, sent and printed, from its start to its end. Each line is written once, by the part of the run that produced it. Every line has a `type` and a `perf_time`, the `perf_counter` time its source stamped, which becomes run time once the manifest's `trigger_perf` is subtracted. It also has a `block`: the folder of the block open when the line was written (`null` outside one):

| `type` | When | Fields |
|---|---|---|
| `run_start` | the first line, once the manifest holds the run's context, before the trigger line, the sound, the input devices and the window open | `wall_time` |
| `console` | each line the run printed, the experimenter's prompts included | `stream` (`stdout` or `stderr`), `text` |
| `flip` | every flip of the window, at its onset | `kind` (`text`, `fixation`, `game_frame`, or `repeat` for the same picture shown again), `text` for a text screen, `is_photodiode_patch_lit` on a rig with a photodiode patch |
| `pygame_event` | every event the run read off pygame's queue, at the read | `event_name`, and `event`: its `type` and every field as pygame gave it (a key's `key` and `scancode`, a stick's raw `value`) |
| `input_event` | each button press or release of a control, made from those events at the same read | `name`, `down`; the scanner's pulses are the button presses of the key that the rig's `triggers.sync` names |
| `trigger_sent` | each code put on the trigger line, when the rig has one | `name` (`scanner_start`, `task_start`, `episode_start`, `task_stop`, `frame`, `inputs` for the response buttons held, or `clear`), `value` |
| `scanner_trigger` | the trigger: the run clock's zero | `wall_time` |
| `run_end` | the last line | `how`: `finished`, `time_up`, `quit`, or `error: ...` |

## A block's folder

Each block, one game phase as played, has a folder that is written as the block plays.

**`game_events.jsonl`** holds what the block's game did, one JSON object per line, in order:

| `type` | When | Fields |
|---|---|---|
| `block_start` | the first line | `run_time`, `format`, `version`, `subject`, `block_index`, `backend`, `game`, `phase` (the game phase as played), `base_seed`, `latency` (what the run told the block about the rig, in seconds from a frame's flip: `photon` to its light on the screen, `dac` to its sound at the sound card's output, `acoustic` from there to the ear; each `null` where nothing measured it) |
| `episode_start` | each reset, stamped with the flip that shows it | `episode_id`, `seed`, `initial_state` (the savestate of an episode carried on from an earlier run, `null` otherwise), `flip_time` |
| `frame` | each step | `frame` (its index in the block), `episode_id`, `ep_frame` (its index in the episode), `action`, `controls_pressed` (pressed since the previous step, in order), `controls_held` (held at the step), `reward`, `terminated`, `truncated`, `run_time` (after the step), `flip_time` (of the flip that showed the frame), `wall_time`, `variables` (the backend's: `ram` for ale and retro, `obs` for gym...); and when present, `env_action` (the backend's own reading of the controls), `trigger` (the code sent at the flip), `audio_chunk` (the frame's sound in `audio.h5`, -1 for none), `state` (a [savestate](replay.md), every `state_stride` frames) |
| `pacing_reset` | a flip more than a frame late, from which the frame schedule restarted ([Timing](timing.md#pacing)) | `flip_time`, `late` (seconds) |
| `episode_end` | each episode's end | `run_time`, `episode_id`, `outcome`, `terminated`, `truncated`, `score`, `n_pacing_resets` |
| `block_end` | the last line, when the block ends | `run_time`, `n_episodes`, `n_frames`, `outcomes` (episodes per outcome), `n_pacing_resets`, `total_reward`, `block_time_elapsed` and `num_completed_episodes` (an earlier run's included, for a block carried on), `block_did_not_finish` (stopped before its own end by the run's `--duration` or a quit), `extra` (the backend's, such as `state`, the savestate the block ended in) |

An episode's `outcome` is the game's (`won`, `lost`, `terminated`, `truncated`), `playing` when the block's clock ended it, or the participant's (`quit`, `reset`, `forfeit`).

**`frames.h5`** holds the frames the environment rendered, at their own size, without the status strip and before any scaling to the screen. Its `frames` dataset, `(N, H, W, C)`, keeps every `frame_stride`-th frame of the block (every frame by default; `0` keeps none and writes no file). Each frame is a gzip'd chunk of its own, and `frame_index`, `(N,)`, gives each row's `frame`. `humans.save.logging.read_frames(block)` reads them all, and `read_frame(block, frame)` reads one.

**`audio.h5`** exists when the block played sound:

| Dataset or attribute | What it holds |
|---|---|
| `samples`, and the attribute `sample_rate` | every chunk of sound the block queued, one after the other |
| `chunk_len` | each chunk's length: a chunk starts at the sum of the lengths before it, and a frame's `audio_chunk` names its chunk |
| `onset_chunk`, `onset_time` | when each chunk's first sample reached the sound card, in run time |
| `stretched_chunk`, `stretched_len` | the chunks resampled to follow the display's clock, and the length each one played at |
| attributes `delay_ms`, `resyncs`, `trimmed_samples` | the delay of sound after its flip, and the corrections made after stalls ([Timing](timing.md#sound)) |

On a rig with `has_audio` set to false, the sound is still logged, without its onsets. `humans.save.logging.read_audio(block)` returns the samples, their rate and each chunk's first row.

## Crash safety

- The manifest is replaced whole on each write (a temporary file, then a rename), so a crash never leaves a half-written manifest.
- Lines, frames and sound go through a queue to a writer process that owns the files. Every second, the writer hands them to the operating system and forces the run's log onto the disk.
- A run that crashes or is killed loses at most its last second: if the run's process dies, the writer still writes what is queued and closes the files. After a power loss, the run's log has everything up to its last second, and the blocks' files have whatever the operating system had written.
- A partial last line is skipped when the logs are read. A block inside which the run crashed or was killed has no `block_end` line, whereas a block quit with CTRL+ESCAPE has one, with `block_did_not_finish` set.
- A run refused by its start-up checks writes nothing. A run that stops later during start-up, for example on a trigger line that does not open or a controller that is not plugged in, leaves its manifest and its log. The log's `run_end` line holds the error.

## The session recording

A session's recording is one file in the session's `beh/` folder, next to the runs it covers:

```text
<data root>/sub-<label>/ses-<NNN>/beh/sub-<label>_ses-<NNN>_session-<YYYYMMDDTHHMMSS>_events.jsonl
```

It is named after its start time, so a session started twice has two recordings. [The session recording](../sessions/recording.md#its-events-file) describes its lines, and `nigym parse-logs` reads it with each run it covers.
