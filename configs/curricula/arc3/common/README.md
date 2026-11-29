# ARC-AGI-3 curricula

The `arc3` backend's curricula: six [ARC-AGI-3](https://arcprize.org/arc-agi/3) games, turn-based puzzles in several levels, one file each. Every game phase includes `common/arc3.json` (the menu, the blocking mode, the turn-based pace). It states its game, controls and instructions ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Installation

The `arc3` extra installs arc3-gym (`gym/arc3/`). This package runs the `arc-agi` toolkit offline. Install it with `uv sync --extra arc3`, together with every other extra you use. The arc3-gym package needs Python 3.12 or later. On an older interpreter, the extra skips it. Run `uv run python -m arc3_gym <game>` (e.g. `ls20`) once per game, with the network on. It fetches the game's files into `external/arc3` (gitignored). Playing then makes no network call and needs no API key.

## Keys

A game's `controls` index its simple actions in ascending order (`humans/adapters/arc3.py`). The indices are 0=ACTION1 (up), 1=ACTION2 (down), 2=ACTION3 (left) and 3=ACTION4 (right). In a game that offers ACTION5 (the game's interact action), its index is 4. The games g50t, re86 and wa30 offer ACTION1-5. The games ls20, tr87 and tu93 offer ACTION1-4. At start-up, the run refuses a game that offers a click (ACTION6), because the scanner has no pointer. Keep the instructions' Controls text in sync with `controls` by hand.

## Blocking and the menu

The block is the whole game, played until won (mode `episode`, `n_episodes` 1, `advance_on` `["won"]`, `duration` 600 s). A GAME_OVER restarts it from level 1. A level can be a dead end. The game can end before the level is complete. In ls20, this happens when the energy runs out. For this reason, holding X for 5 s pauses the game. The menu offers Restart / Give up / Resume (UP/DOWN to choose, SPACE to select; `humans/popup.py`).

## Curricula

| file | plays |
|---|---|
| `g50t.json` | g50t: a grid puzzle |
| `ls20.json` | ls20: a grid puzzle |
| `re86.json` | re86: a shape-moving puzzle |
| `tr87.json` | tr87: a symbol-matching puzzle |
| `tu93.json` | tu93: a maze puzzle |
| `wa30.json` | wa30: a block-moving puzzle |
