# Atari (ALE) curricula

The `ale` backend's curricula: ten Atari 2600 games, one file each (300 s of play). `all.json` plays the ten games for 15 s each. A game's curriculum and `all.json` both include `common/<game>.json` (its environment id, mode and fps). Both state their own controls and duration ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Installation

`uv sync --extra ale` installs ale-py. Its ROMs ship with it, so there is nothing to import.

## Keys

A phase's `controls` values are indices into the game's own action set. This set differs per game. Read it with `gym.make("ALE/Pong-v5").unwrapped.get_action_meanings()` ([Controls](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#controls)). For Pong, it is `['NOOP', 'FIRE', 'RIGHT', 'LEFT', 'RIGHTFIRE', 'LEFTFIRE']`. Thus RIGHT=2, LEFT=3, and `""` (no key held) is 0.

## Curricula

| file | plays |
|---|---|
| `all.json` | the ten games below, 15 s each |
| `asterix.json` | Asterix |
| `beamrider.json` | BeamRider |
| `boxing.json` | Boxing |
| `breakout.json` | Breakout |
| `enduro.json` | Enduro |
| `mspacman.json` | MsPacman |
| `pong.json` | Pong |
| `qbert.json` | Qbert |
| `seaquest.json` | Seaquest |
| `spaceinvaders.json` | SpaceInvaders |
| `mspacman-GMPD3-stick-nav.json`, `spaceinvaders-GMPD3-stick-nav.json` (in `ale/`) | MsPacman or SpaceInvaders on a controller's left stick (diagonals are the stick's two axes held together). SpaceInvaders fires on RT. Each has its instructions and controls image. Both play at the console's own 60 frames per second: real speed, and sprites flicker as on the console |

**Speed and flicker.** The adapter steps one console frame at a time. A phase's `fps` is thus its speed. At 60 fps, the game plays at the console's own speed. A lower rate slows the game. The 2600 draws some sprites on alternate frames only. Each Ms. Pac-Man ghost shows on one frame in four. Space Invaders' shots show on every other frame. At 60 fps, these sprites flicker as they did on a TV. At 30 fps, each gap holds for two refreshes, and the sprites blink visibly. The stick curricula play them as the console did.
