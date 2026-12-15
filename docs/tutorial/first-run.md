# Your first run

In this tutorial you make a mock rig, play a MiniHack level on it, play the level again the way a session plays it, and then read the data the two runs wrote. It takes about ten minutes on any computer with NeuroimaGym [installed](../setup/install.md); MiniHack comes with the `dbp` extra.

## 1. Make a mock rig

A **rig file** says how a rig plays every run: its screen, its input devices, its sound, its trigger line and its data folder. A **mock rig** is one for trying things out, with a window and the keyboard but no scanner. Copy the example laptop rig into a folder of your team:

```bash
mkdir -p configs/<team>/rigs
cp configs/examples/rigs/laptop.json configs/<team>/rigs/<name>-mock.json
```

`<team>` names your team's folder (its PI's initials, for example), and `<name>` names the rig (letters, digits, `_` and `-`). The copy describes a 1024x768 window with the keyboard and the computer's speakers, no trigger line, and `data/` for the data. Its notes still describe the example; you can change them later in the rig form ([Making a rig file](../rig/make-a-rig.md)).

## 2. Play a test run

```bash
uv run nigym play --rig configs/<team>/rigs/<name>-mock.json --curriculum configs/curricula/minihack/levels/room5x5.json --subject sub-test --ses 1 --run 1 --dummy-trigger
```

| option | says |
|---|---|
| `--rig` | the rig file the run is played on |
| `--curriculum` | what the run plays: here, one MiniHack level |
| `--subject` | the participant's BIDS label |
| `--ses`, `--run` | which session, and which run of this task in it |
| `--dummy-trigger` | a test: skip the waits for the experimenter, for the scanner, and for a button press that ends a screen; said on the console and recorded in the manifest |

Before the window opens, the console says what the run will do. It names the rig file the run read and warns that nothing was measured on this rig yet, which is expected for a new rig. Next come the seconds it took to build the game once, the run's folder and its seed, the trigger line, the sound output and the input devices. A problem stops the run here, before the window, with a message that says what is wrong ([Troubleshooting](../troubleshooting.md)).

Then the window opens:

1. The ready screen and the instructions show for a moment only: `--dummy-trigger` skips their waits.
2. The level appears: a small room, your avatar and a staircase down. A strip above it shows the seconds left in the block and the score.
3. Move with the arrow keys, and diagonally with A, S, Z and C, as the instructions said. MiniHack is turn-based: one button press is one step. Nothing moves between two button presses.
4. Step onto the staircase. The final score and *Task complete* stay for two seconds. An episode that ends any other way starts the same level again. This repeats until you win the level, or until five minutes have passed.
5. *Done. Thank you!* shows, and the window closes. The console prints the run's folder (`Saved run to:`) and its manifest (`Manifest:`).

## 3. Play it as a session does

Play the same run again, without `--dummy-trigger`:

```bash
uv run nigym play --rig configs/<team>/rigs/<name>-mock.json --curriculum configs/curricula/minihack/levels/room5x5.json --subject sub-test --ses 1 --run 1
```

1. The participant's screen asks them to keep their head still. The console prints a line that starts with `>>> READY: press RETURN to start the run`, and names the keys that end it. Press **RETURN**, the experimenter's start key. This rig has no scanner, so the run starts at once. An acquisition rig waits here for the scanner's trigger, or sends the recording its start code ([Triggers and sync](../rig/triggers.md)).
2. The instructions stay until you press SPACE, the control they name.
3. In the middle of the level, hold **CTRL** and press **ESCAPE**. The run stops and keeps what it recorded. It exits with status 3, which stops a session script at that line. ESCAPE alone does nothing.

This run writes a second folder beside the first, ending in `_02`, because a run played again never overwrites one. Its seed is the first one's, so it plays the same level.

## 4. Read the data

Each run writes one folder, named as BIDS names a run:

```text
data/sub-test/ses-001/beh/sub-test_ses-001_task-minihackLevelsRoom5x5_run-001/
    manifest.json            the run: what it played, on what, with which code, and how it went
    pygame_events.jsonl      the run's log: every event read, every screen shown, every line printed
    block-00_minihack_minihack_levels_MiniHack-Room-5x5-Allocentric-v0/
        game_events.jsonl    the block's log: one line per step, with its action and its flip
        frames.h5            the frames shown, without the strip above them
```

The task label, `minihackLevelsRoom5x5`, is the curriculum's path after `curricula/`, in camelCase. Open the first run's manifest:

```bash
uv run python -m json.tool data/sub-test/ses-001/beh/sub-test_ses-001_task-minihackLevelsRoom5x5_run-001/manifest.json
```

| key | holds |
|---|---|
| `run` | the run's label, and which attempt at it this folder is (`1`; the folder ending in `_02` is attempt `2`) |
| `seeds` | for each game phase, whether the curriculum pinned its seed or the run's label derived it |
| `curriculum` | the phases as played, each with its seed, and the shared phase each includes written out |
| `rig` | the rig file as the run read it, every default written out |
| `dummy_trigger` | `true`: a test run |
| `versions` | NeuroimaGym's version and commit (`-dirty` when the code was edited), Python, numpy, pygame, SDL |
| `phases` | each phase played: its onset and offset in seconds from the trigger, the block's outcomes, its folder |

How a run ended is the last line of its log: `tail -n 1` on `pygame_events.jsonl` shows a `run_end` line whose `how` is `finished` for the first run and `quit_session` for the second. [Output and data format](../data/output.md) describes every field.

## Next

`configs/curricula/demos/mixed.json` plays environments from seven backends: Atari, a Genesis game, Crafter, MiniHack, a VGDL game, three Gymnasium games and an AI GameStore game. Besides `dbp`, it needs the `ale`, `retro`, `vgdl` and `box2d` extras, the `external/vgdl` checkout and Google Chrome. It ends on a two-question survey, answered with the keys 1 to 7:

```bash
uv sync --extra dbp --extra gui --extra triggers --extra ale --extra retro --extra vgdl --extra box2d
uv run nigym play --rig configs/<team>/rigs/<name>-mock.json --curriculum configs/curricula/demos/mixed.json --subject sub-test --ses 1 --run 1 --dummy-trigger
```

Then:

- make your rig files: [The rig file](../rig/rig-file.md), [Making a rig file](../rig/make-a-rig.md);
- choose or write what the runs play: [Curricula](../sessions/curricula.md), [Backends](../backends/index.md);
- write a session: [Session scripts](../sessions/session-scripts.md);
- turn the runs into a BIDS dataset: [From the logs to BIDS](../data/parse-logs.md).

The runs of `sub-test` are tests, not data: delete `data/sub-test` when you are done with them.
