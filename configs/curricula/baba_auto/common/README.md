# Baba Is Auto curricula

The `baba_auto` backend's curricula: twelve Baba Is You levels on the baba-is-auto engine (language / rule-manipulation puzzles: push word blocks to rewrite the rules), one file each. [utilForever/baba-is-auto](https://github.com/utilForever/baba-is-auto) is a C++ simulator of Baba Is You with the game's real ruleset and the original levels' maps; the separate `baba` backend plays baba-is-ai's small generated puzzles. Every game phase includes `common/baba_auto.json` (instructions, keys, menu, blocking mode) and states its level and the instructions' title ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Setup

The engine, the maps and the GUI's sprites come from utilForever/baba-is-auto, the `external/baba_auto` submodule, at its pinned commit (see [the installation page](https://github.com/hyruuk/neuroimagym/blob/main/docs/setup/install.md)). Its Python module exposes only the `Game`, so the Gymnasium env is baba-auto-gym (`gym/baba_auto/`), which the `baba_auto` extra installs, as does `dbp`: `uv sync --extra baba_auto` (or `--extra dbp`), together with every other extra you use. Installing it compiles the C++ engine from that checkout, in about 30 s, which needs a C++17 compiler and python3-dev; the env then reads the maps and sprites from the same checkout. A phase's `game` is a map name under the checkout's `Resources/Maps` (baba_is_you, out_of_reach, volcano, off_limits, grass_yard, pillar_yard, brick_wall, icy_waters, novice_locksmith, lock, affection, turns) or a map file path.

```bash
uv run neuroimagym play --subject sub-01 --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/baba_auto/levels/baba_is_you.json
```

Each turn logs `play_state` (0 playing, 1 won, 2 lost) and the engine's `(16, H, W)` state tensor. The savestate is the seed and the moves since (`ReplayState`), restored by replay at a few ms a move.

## Keys

`baba_auto_gym` is Discrete(5): 0=wait, 1=up, 2=down, 3=left, 4=right (`gym/baba_auto/baba_auto_gym/env.py`). The shared phase is turn-based (one press, one move), and maps SPACE to wait and the arrows to the moves. The instructions' Controls text is kept in sync with `controls` by hand.

## Blocking and the menu

Blocking, as Baba Is You is: the block is the level played until won (mode `episode`, `n_episodes` 1, `advance_on` `["won"]`); a loss (YOU destroyed, or no YOU left) restarts the same level, as the game itself does, and `duration` is the cap. A puzzle can be pushed into a dead end, so once the menu's `after` has passed, holding X for 3 s pauses the game and offers Restart / Give up / Resume (UP/DOWN to choose, SPACE to select; `humans/popup.py`); Give up is the way out of a level the participant cannot solve.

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
