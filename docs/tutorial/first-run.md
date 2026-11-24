# Your first run

In this tutorial you make a mock rig, play a MiniHack level on it, play it again the way a session plays it, and read the data the runs wrote. It takes about ten minutes on any computer with neuroimagym [installed](../setup/install.md); MiniHack comes with the `dbp` extra.

## 1. Make a mock rig

A **rig file** says how a setup plays every run: its screen, its input devices, its sound, its trigger line, its data folder. A **mock rig** is one for trying things out: a window and the keyboard, no scanner. Copy the example laptop rig into a folder of your team:

```bash
mkdir -p configs/<team>/rigs
cp configs/examples/rigs/laptop.json configs/<team>/rigs/<name>-mock.json
```

`<team>` names your team's folder (its PI's initials, say), and `<name>` the setup (letters, digits, `_` and `-`). The copy is a 1024x768 window with the keyboard, the computer's speakers, no trigger line, and the data in `data/`. Its notes still describe the example; change them later in the rig form ([Making a rig file](../rig/make-a-rig.md)).

## 2. Play a test run

```bash
uv run neuroimagym play --rig configs/<team>/rigs/<name>-mock.json --curriculum configs/curricula/minihack/levels/room5x5.json --subject sub-test --ses 1 --run 1 --dummy-trigger
```

| option | says |
|---|---|
| `--rig` | the rig file the run is played on |
| `--curriculum` | what the run plays: here, one MiniHack level |
| `--subject` | the participant's BIDS label |
| `--ses`, `--run` | which session, and which run of this task in it |
| `--dummy-trigger` | a test: skip the waits for the experimenter, for the scanner, and for a key that ends a screen; said on the console and recorded in the manifest |

Before the window opens, the console says what the run will do: the rig file it read, a warning that nothing was measured on this rig yet (expected for a new rig), the game built once with the seconds it took, the run's folder and its seed, then the trigger line, the sound output and the input devices. A problem stops the run here, before the window, with a message that says what is wrong ([Troubleshooting](../troubleshooting.md)).

Then the window opens:

1. The ready screen and the instructions flash past: `--dummy-trigger` skips their waits.
2. The level appears: a small room, your character and a staircase down. A strip above it shows the seconds left in the block and the score.
3. Move with the arrow keys, and diagonally with A, S, Z and C, as the instructions said. MiniHack is turn-based: one press is one step, and nothing moves between presses.
4. Step onto the staircase. The final score and *Task complete* stay two seconds. An episode that ends any other way starts the same level again, until it is won or five minutes have passed.
5. *Done. Thank you!*, the window closes, and the console prints the run's folder (`Saved run to:`) and its manifest (`Manifest:`).

## 3. Play it as a session does

Play the same run again, without `--dummy-trigger`:

```bash
uv run neuroimagym play --rig configs/<team>/rigs/<name>-mock.json --curriculum configs/curricula/minihack/levels/room5x5.json --subject sub-test --ses 1 --run 1
```

1. The participant's screen asks them to keep their head still, and the console prints `>>> READY: press RETURN to start the run (CTRL+ESCAPE stops it)`. Press **RETURN**, the experimenter's start key. This rig has no scanner, so the run starts at once; an acquisition rig waits here for the scanner's trigger, or sends the recording its start code ([Triggers and sync](../rig/triggers.md)).
2. The instructions stay until you press SPACE, the control they name.
3. In the middle of the level, hold **CTRL** and press **ESCAPE**. The run stops, keeps what it recorded, and exits with status 3, which stops a session script at that line. ESCAPE alone does nothing.

This run writes a second folder beside the first, ending in `_02`: a run played again never overwrites one. Its seed is the first one's, so it plays the same level.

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
| `versions` | neuroimagym's version and commit (`-dirty` when the code was edited), Python, numpy, pygame, SDL |
| `phases` | each phase played: its onset and offset in seconds from the trigger, the block's outcomes, its folder |

How a run ended is the last line of its log: `tail -n 1` on `pygame_events.jsonl` shows a `run_end` line whose `how` is `finished` for the first run and `quit` for the second. Every field is described in [Output and data format](../data/output.md).

## Next

`configs/curricula/demos/mixed.json` is a run across seven backends: Atari, a Genesis game, Crafter, MiniHack, a VGDL game, three Gymnasium games and an AI GameStore game. Besides `dbp` it needs the `ale`, `retro`, `vgdl` and `box2d` extras, the `external/vgdl` checkout and Google Chrome, and it ends on a two-question survey answered with the keys 1 to 7:

```bash
uv sync --extra dbp --extra gui --extra triggers --extra ale --extra retro --extra vgdl --extra box2d
uv run neuroimagym play --rig configs/<team>/rigs/<name>-mock.json --curriculum configs/curricula/demos/mixed.json --subject sub-test --ses 1 --run 1 --dummy-trigger
```

Then:

- make the rig files of your setup: [The rig file](../rig/rig-file.md), [Making a rig file](../rig/make-a-rig.md);
- choose or write what the runs play: [Curricula](../sessions/curricula.md), [Backends](../backends/index.md);
- write a session: [Session scripts](../sessions/session-scripts.md);
- turn the runs into a BIDS dataset: [From the logs to BIDS](../data/parse-logs.md).

The runs of `sub-test` are tests, not data: delete `data/sub-test` when you are done with them.
