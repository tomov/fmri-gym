# Atari (ALE) curricula

The `ale` backend's curricula: ten Atari 2600 games, one file each (300 s of play), and `all.json`, which plays the ten for 15 s each. A game's curriculum and `all.json` both include `common/<game>.json` (its environment id, mode and fps) and state their own controls and duration ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Installation

`uv sync --extra ale` installs ale-py, whose ROMs ship with it: there is nothing to import.

## Keys

A phase's `controls` values are indices into the game's own action set, which differs per game. Read it with `gym.make("ALE/Pong-v5").unwrapped.get_action_meanings()` ([Controls](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#controls)). For Pong it is `['NOOP', 'FIRE', 'RIGHT', 'LEFT', 'RIGHTFIRE', 'LEFTFIRE']`, so RIGHT=2, LEFT=3, and `""` (no key held) is 0.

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
| `mspacman-GMPD3-stick-nav.json`, `spaceinvaders-GMPD3-stick-nav.json` (in `ale/`) | MsPacman or SpaceInvaders on a controller's left stick (diagonals are the stick's two axes held together); SpaceInvaders fires on RT, and each has its instructions and controls image. Both play at the console's own 60 frames per second: real speed, and sprites flicker as on the console |

**Speed and flicker.** The adapter steps one console frame at a time, so a phase's `fps` is its speed: 60 is the console's own, and a lower rate slows the game. The 2600 draws some sprites on alternate frames only, each Ms. Pac-Man ghost on one frame in four and Space Invaders' shots on every other frame. At 60 fps these sprites flicker as they did on a TV, whereas at 30 fps each gap holds for two refreshes and the sprites blink visibly. The stick curricula play them as the console did.
