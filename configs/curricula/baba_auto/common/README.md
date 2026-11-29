# Baba Is Auto curricula

The `baba_auto` backend's curricula: twelve Baba Is You levels on the baba-is-auto engine, one file each. These are language / rule-manipulation puzzles: pushing word blocks rewrites the rules. [utilForever/baba-is-auto](https://github.com/utilForever/baba-is-auto) is a C++ simulator of Baba Is You. It has the game's real ruleset and the original levels' maps. The separate `baba` backend plays baba-is-ai's small generated puzzles. Every game phase includes `common/baba_auto.json` (instructions, controls, menu, blocking mode). It states its level and the instructions' title ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Installation

The engine, the maps and the GUI's sprites come from utilForever/baba-is-auto. This is the `external/baba_auto` submodule, at its pinned commit (see [the installation page](https://github.com/hyruuk/neuroimagym/blob/main/docs/setup/install.md)). Its Python module exposes only the `Game`. The Gymnasium environment is thus baba-auto-gym (`gym/baba_auto/`). The `baba_auto` extra installs it, and so does the `dbp` extra. Install it with `uv sync --extra baba_auto` (or `--extra dbp`), together with every other extra you use. The installation compiles the C++ engine from that checkout, in about 30 s. This needs a C++17 compiler and python3-dev. The environment then reads the maps and sprites from the same checkout. A phase's `game` is a map name under the checkout's `Resources/Maps`, or a map file path. The map names are baba_is_you, out_of_reach, volcano, off_limits, grass_yard, pillar_yard, brick_wall, icy_waters, novice_locksmith, lock, affection and turns.

```bash
uv run nigym play --subject sub-01 --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/baba_auto/levels/baba_is_you.json
```

At each turn, the block logs `play_state` (0 playing, 1 won, 2 lost). It also logs the engine's `(16, H, W)` state tensor. The savestate is the seed and the moves since (`ReplayState`). The run restores it by replay, at a few ms a move.

## Keys

`baba_auto_gym` is Discrete(5): 0=wait, 1=up, 2=down, 3=left, 4=right (`gym/baba_auto/baba_auto_gym/env.py`). The shared phase is turn-based: one button press, one move. It maps SPACE to wait and the arrows to the moves. Keep the instructions' Controls text in sync with `controls` by hand.

## Blocking and the menu

The blocking follows Baba Is You itself. The block is the level, played until won (mode `episode`, `n_episodes` 1, `advance_on` `["won"]`). A loss (YOU destroyed, or no YOU left) restarts the same level, as the game itself does. The phase's `duration` caps the block. The moves can push a puzzle into a dead end. For this reason, holding X for 3 s pauses the game. This works once the menu's `after` has passed. The menu offers Restart / Give up / Resume (UP/DOWN to choose, SPACE to select; `humans/popup.py`). Give up is the way out of a level that the participant cannot solve.

## Curricula

| file | plays |
|---|---|
| `affection.json` | Affection |
| `baba_is_you.json` | Baba Is You, the game's first level |
| `brick_wall.json` | Brick Wall |
| `grass_yard.json` | Grass Yard |
| `icy_waters.json` | Icy Waters |
| `lock.json` | Lock |
| `novice_locksmith.json` | Novice Locksmith |
| `off_limits.json` | Off Limits |
| `out_of_reach.json` | Out of Reach |
| `pillar_yard.json` | Pillar Yard |
| `turns.json` | Turns |
| `volcano.json` | Volcano |
| `all.json` (in `baba_auto/`) | the twelve in a row |
