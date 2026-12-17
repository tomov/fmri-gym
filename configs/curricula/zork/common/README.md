# Zork curricula

The `zork` backend plays Zork I through `dfrotz`, using the `Zork-v0` environment in `zork-gym`. **A keyboard is required; controllers and button boxes are not supported.** The participant types commands and reads the game's responses.

## Installation

Initialize the pinned game checkout with `git submodule update --init external/zork1`. Install the Python package with `uv sync --extra zork`, together with every other extra you use. Frotz is installed separately: `sudo apt install frotz` on Ubuntu, or `brew install frotz` on macOS.

A phase's `game` is `Zork-v0`; `env_kwargs.game` selects the story file, normally `external/zork1/COMPILED/zork1.z3`. Other Zork versions may be added in the future.

Each step logs commands, responses, the transcript, unfinished input, score and moves. Rewards are changes in game score. `--resume` restores progress and input by replaying saved commands; the new run's rewards total will consist only of points earned in that run, not points from the previous runs. The score displayed is the cumulative score across all runs. 

## Keys

Letters, numbers and SPACE type; BACKSPACE deletes; DELETE clears; TAB submits. UP/DOWN recalls commands, restoring unfinished input after the newest. RETURN is reserved by the runner; CTRL+ESCAPE stops the run.

The phase is turn-based, and only submission advances the game. Rapid typing can currently drop presses in the runner. 

## Curricula

| file | plays |
|---|---|
| `zork1-keyboard.json` | Zork I, keyboard only, 36000 s; a shorter run can continue with `--resume` |

# Playing

```
uv run --extra zork nigym play \
  --subject sub-test --ses 1 --run 1 \
  --rig configs/examples/rigs/laptop.json \
  --curriculum configs/curricula/zork/zork1-keyboard.json \
  --duration 600 --dummy-trigger
```
