# Curricula

This page explains how a run is defined, what a curriculum is and where curricula live. It then shows how to write one from an existing one and how to spread one over several runs. At the end you have a curriculum that a run checks at start-up and then plays. [Curriculum format](../reference/curriculum.md) lists every field of every phase.

## How a run is defined

A run plays one curriculum on one rig for one participant ([Session scripts](session-scripts.md)). `nigym play` names them with `--curriculum`, `--rig` and `--subject`, and numbers the run with `--ses` and `--run` ([Commands](../reference/cli.md#nigym-play)).

A curriculum lists the phases that a run plays, in order: fixation, message, survey and game phases. A game phase names its `backend`, its environment (`game`), its `fps` and its `controls`. Its `mode` sets its length: `duration` seconds, or `n_episodes` episodes in `duration` seconds at most ([Curriculum format](../reference/curriculum.md#game)). A game phase played in a run is a block. The run records every frame, button press, flip and trigger of each block ([Output and data format](../data/output.md)). Each game phase has its own base seed, pinned in the curriculum or derived from the run's name.

The [rig file](../rig/rig-file.md#the-settings) adds the fixations that the run plays before and after the curriculum. It also says how the run plays: its window, its input devices and its triggers.

`--duration` limits the run to a number of seconds. `--resume` and `--loop` say where the curriculum starts and whether it repeats ([A curriculum longer than a run](#a-curriculum-longer-than-a-run)).

## What a curriculum is

A **curriculum** is the file a run plays. It is one JSON object whose `curriculum` key lists phases, played in order. A phase is a fixation, a message, a survey or a game phase (`"type": "game"`). A game phase plays an environment of one [backend](../backends/index.md), and becomes a block of the run.

A curriculum says what the run plays, never who plays it or where. The participant, the session and the run number come from the run's command line. The [rig file](../rig/rig-file.md) gives the window, the input devices, the sound, the triggers and the data folder. It also gives the fixations that open and close every run. So a curriculum plays the same for every participant. It plays the same on every rig whose input devices have the controls it maps.

The file holds the `curriculum` key and comments, and nothing else. A key that starts with `##` is a comment, wherever it is. Nothing reads a comment. This is `configs/curricula/ale/levels/pong.json`: a title, a fixation, then five minutes of Pong. Its game phase starts from a shared one:

```json
{
  "curriculum": [
    {"type": "message", "text": "Atari: Pong", "duration": 2.0},
    {"type": "fixation", "duration": 1.0},
    {
      "__include": "../common/pong.json",
      "controls": {"": 0, "SPACE": 1, "RIGHT": 2, "LEFT": 3, "RIGHT+SPACE": 4, "LEFT+SPACE": 5, "UP": 2, "DOWN": 3},
      "duration": 300.0
    }
  ]
}
```

## Where curricula live

| Path | What it holds |
|---|---|
| `configs/curricula/<backend>/levels/<name>.json` | a curriculum of one level |
| `configs/curricula/<backend>/<name>.json` | a curriculum of several levels in a row |
| `configs/curricula/<backend>/common/<name>.json` | a shared phase, which curricula include; never a curriculum |
| `configs/curricula/<backend>/common/README.md`, or `README.md` in the backend's folder | what the backend's curricula play, how to set the backend up, and what the action numbers in their `controls` mean |
| `configs/curricula/demos/` | curricula that span backends |
| `configs/<team>/curricula/<backend>/` | a team's own curricula, laid out the same way |

A curriculum's path after its `curricula/` folder becomes the task label of its runs ([The task label](../data/output.md#the-task-label)). Choose the name before the first recording, and keep it.

## Write one from an existing one

1. Pick the curriculum closest to the one you want: same backend, and one level or a sequence like yours. Read the backend's README. It explains the controls.
2. Copy it to its new place. A curriculum for everyone goes in `configs/curricula/<backend>/`, in `levels/` if it plays one level. A team's own curriculum goes in `configs/<team>/curricula/<backend>/`.
3. Change what differs. A phase that starts from a shared one writes only its differences (next section). A sequence is its phases one after the other. To pause between two blocks, put a fixation between them.
4. Play it on a mock rig, such as the example `laptop.json` below. The run checks the curriculum before its window opens and names anything to fix:

```bash
uv run nigym play --subject sub-test --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/<team>/curricula/<backend>/<name>.json
```

Add `--dummy-trigger` to make the check faster. It skips the waits for the start key and for the trigger. It also skips the waits for a button press on messages and instructions. Leave it out to read the instructions and play at your own pace. CTRL+ESCAPE stops the run.

## Shared phases and overlays

A game's levels repeat most of their game phase: the controls, the instructions, the mode, the frame rate. So a phase can start from a shared one, `"__include": "<file>"`, and write only what differs. This is `configs/curricula/vizdoom/levels/freedoom1_e2m5.json`:

```json
{
  "curriculum": [
    {
      "__include": "../common/freedoom1.json",
      "game": "VizdoomFreedoom1E2M5-S2-v0",
      "instructions": {"title": "Freedoom: Underground Hub"}
    }
  ]
}
```

- The file that `__include` names holds one phase object. Its path is relative to the folder of the file that includes it.
- The phase's own keys are laid over the shared phase. When both have an object under the same key, the two objects merge key by key. So the example changes the title and keeps the text of the instructions. Any other value (a list, a number, a string) replaces the shared value whole.
- A phase cannot remove a key. So a shared phase holds only what every phase that includes it keeps.
- A shared phase may include another one.
- Shared phases live in folders named `common/`. These folders hold no curricula. A curriculum in `levels/` includes `../common/<name>.json`, and one in the backend's folder includes `common/<name>.json`.

NeuroimaGym resolves the includes when it reads the file. From then on, every phase is complete: in the checks, in the run and in the manifest. The manifest keeps the curriculum as the run played it.

## Pop-ups and the status strip

A game phase can offer the participant two pop-ups. Each one opens when the participant holds its control for a few seconds. So neither opens by accident. The control may also do something in the game. Both pause the game, and the block's clock keeps running.

- The **pause menu** (`menu`) is for a participant who is stuck or wants out of a level. One option starts the episode over from the same seed (the same level again). Another forfeits the block and moves to the next phase. A third resumes the game. The menu is unavailable for the first seconds of a block (`after`).
- The **hint** (`hint`) shows a screen of text while the participant holds its control. The screen can show an image of the controls, for example.

The pause menu of a curriculum played with a GMPD3 controller, whose `text` says how to choose with it:

![The pause menu: Paused, then Restart the level, Give up this level, Resume, and how to choose.](../images/screens/pause-menu.png)

The manifest's entry for the phase records every opening and every choice. An episode that the participant starts over or forfeits ends with the outcome `reset` or `forfeit`. A restarted episode does not count towards the block's episodes.

The **status strip** (`hud`) is above the frame and covers none of the game's pixels. On the left, it shows the seconds left in the block. On the right, it shows the episode's score. A phase can hide either one. With both hidden, the strip is gone and the frame gets the whole screen. Some backends add their own fields between the two corners: Crafter names the task at hand.

![A Crafter block: the status strip above the game shows 12 s left, the task "collect wood", and the score.](../images/screens/game.png)

## A curriculum longer than a run

A curriculum belongs to the participant, who works through its levels at their own pace. A run belongs to the acquisition: it says how much of the curriculum fits into one recording. Three options of `nigym play` connect the two:

| Option | What it does |
|---|---|
| `--duration <s>` | The run lasts at most this many seconds from the trigger, the rig's fixations included. Whatever is on screen stops in time for the rig's end fixation, even in the middle of an episode. A run whose curriculum ends sooner ends sooner. |
| `--resume` | The run starts where the participant's latest run of the same curriculum stopped, in any session. A block that was cut off continues with the time and episodes it has left, and the episode it was in is restored from its savestate. The phases marked `include_on_resume` (only the fixations, messages and surveys a curriculum opens with) are played first. |
| `--loop` | When the curriculum ends before `--duration`, it plays again from its first phase, with the same seeds, until the duration is reached. It needs `--duration`. A block played again writes a folder ending in `_2`, `_3`. |

Two runs of one long curriculum in a session look like this:

```bash
uv run nigym play --subject sub-01 --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --duration 600 --resume --curriculum configs/curricula/rushhour/all.json
uv run nigym play --subject sub-01 --ses 1 --run 2 --rig configs/examples/rigs/laptop.json --duration 600 --resume --curriculum configs/curricula/rushhour/all.json
```

A run stopped with CTRL+ESCAPE keeps its place in the same way. The curriculum may change between runs, as long as each game phase still plays the same game. A block's length, its episodes, its instructions, its controls and its pop-ups may change. Any other change to the last game phase played stops the run. The run names the fields that changed. If there is no earlier run, `--resume` starts at the beginning. The run refuses a curriculum already played to its end, unless `--loop` starts it again. [Replay and savestates](../data/replay.md) lists the backends that keep savestates. On a backend that keeps none, the run cannot carry on a stopped episode. The run says so before its window opens.

## How it is checked at start-up

Every check runs at the desk, before the participant's window opens. Each one names what is wrong and how to fix it.

1. The file: one `curriculum` list, phases of known types, no other key but comments, and every include found.
2. Each phase against its type: the fields it requires, values in range, control names and images. A game phase requires `game`, `controls` and `fps`. Every control name must exist and must not be an experimenter's key. Every image must be readable.
3. The curriculum against the rig: every control it names is on one of the rig's input devices. On a rig that waits for the scanner's key, no game phase maps that key. The scanner types it at every volume. A `--duration` must also be longer than the rig's fixations together.
4. The run builds, resets and closes each distinct environment once. The console prints a `games:` line for each, with the seconds it took. An environment that cannot start stops the run here, and not in its first block. The cause can be a backend that is not installed or a missing game file. It can also be controls that do not fit the environment's actions.

`--skip-load-games` skips the fourth check. It is a test switch: the console announces it and the manifest records it. Never pass it for an acquisition. Each message and its fix are in [Troubleshooting](../troubleshooting.md).
