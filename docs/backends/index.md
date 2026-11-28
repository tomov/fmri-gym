# Backends

A **backend** is NeuroimaGym's integration of one engine that produces environments: an emulator, a game engine, a browser ([Concepts](../overview/concepts.md)). Each game phase of a curriculum names its backend (`"backend": "vizdoom"`), and each backend is installed by its extra ([Installation](../setup/install.md#extras)). A curriculum may mix backends, and only the backends it names need to be installed: an adapter imports its engine only when one of its games is built.

## The backends

The table below lists each backend, the extra that installs it, whether the test suite's CI plays it, and its own documentation: the README beside its curricula, which says what they play, how to set them up, and what the action indices of their `controls` mean.

<!-- generated:backends start -->
| Backend | Extra | Played in CI | Its documentation |
|---|---|---|---|
| `gym` | none: the core | yes | [Gymnasium curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/gym/common/README.md) |
| `ale` | `ale` | yes | [Atari (ALE) curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/ale/common/README.md) |
| `retro` | `retro` | no: game ROMs have to be imported by hand (configs/curricula/retro/README.md) | [stable-retro curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/retro/README.md) |
| `crafter` | `crafter` | yes | [Crafter curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/crafter/common/README.md) |
| `minihack` | `minihack` | yes | [MiniHack curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/minihack/common/README.md) |
| `nethack` | `nethack` | yes | [NetHack curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/nethack/README.md) |
| `vizdoom` | `vizdoom` | yes | [ViZDoom curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/vizdoom/common/README.md) |
| `coom` | `coom` | yes | [COOM curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/coom/common/README.md) |
| `vgdl` | `vgdl` | yes | [VGDL curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/vgdl/common/README.md) |
| `baba` | `baba` | yes | [Baba Is AI curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/baba/README.md) |
| `baba_auto` | `baba_auto` | yes | [Baba Is Auto curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/baba_auto/common/README.md) |
| `rushhour` | `rushhour` | yes | [Rush Hour curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/rushhour/common/README.md) |
| `aigamestore` | `aigamestore` | yes | [AI GameStore curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/aigamestore/common/README.md) |
| `arc3` | `arc3` | yes | [ARC-AGI-3 curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/arc3/common/README.md) |
| `stk` | `stk` | no: the game renders through a real GL display, which a hosted runner lacks | [SuperTuxKart curricula](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/stk/common/README.md) |
<!-- generated:backends end -->

What each plays, and what it needs beyond its extra:

| backend | plays | needs, beyond its extra |
|---|---|---|
| `gym` | any registered Gymnasium environment: classic control and toy text with the core alone, Box2D, MuJoCo and old-`gym` environments with their extras | |
| `ale` | Atari 2600 games (`ALE/Pong-v5`, ...) | |
| `retro` | console games of stable-retro: NES, SNES, Genesis, Game Boy, ... | each game's ROM imported, and an integration of the game in stable-retro (Airstriker ships with both); wheels for Linux x86-64 and Apple-silicon macOS only |
| `crafter` | Crafter, an open-world survival game, in four levels | |
| `minihack` | MiniHack tasks, on the NetHack engine | NLE: Linux and macOS only, compiled at install on macOS |
| `nethack` | NetHack itself, its terminal drawn as pixels | as `minihack` |
| `vgdl` | games of the Video Game Description Language (`aliens`, `jaws`, ...) | the `external/vgdl` checkout |
| `vizdoom` | Doom: ViZDoom's scenarios and every map of Freedoom | for sound, OpenAL (Linux) or OpenAL Soft (macOS) |
| `coom` | COOM's continual-learning Doom scenarios | the `external/coom` checkout; for sound, as `vizdoom` |
| `baba` | Baba Is AI: small generated puzzles in the style of Baba Is You | |
| `baba_auto` | Baba Is You's own levels, on the Baba Is Auto engine | the `external/baba_auto` checkout and a C++17 compiler, at install |
| `rushhour` | Rush Hour sliding-block puzzles, as the Rush-Hour experiment presents them | its engine, downloaded on first use for Linux x86-64, macOS arm64 and Windows x86-64; elsewhere, `RUSHHOUR_ENV_BIN` |
| `aigamestore` | the ten AI GameStore browser games, stepped frame by frame | Google Chrome, or Playwright's Chromium |
| `arc3` | ARC-AGI-3 grid puzzles | Python 3.12 or later; each game's files fetched once, with the network on (`uv run python -m arc3_gym <game>`); a game that needs a click is refused |
| `stk` | SuperTuxKart races | a real OpenGL display; the game, downloaded on first use for Linux x86-64 and macOS; elsewhere, `STK_ENV_BIN` |

`aigamestore` also answers to the name `p5`. The checkouts are described in [External checkouts](../setup/install.md#external-checkouts), the variables in [Outside the repository](../setup/install.md#outside-the-repository).

A game that a backend already plays needs only a curriculum: `ale` takes any Atari ROM, `retro` any game stable-retro integrates, `gym` any registered Gymnasium environment, `vizdoom` any Doom scenario. [Curricula](../sessions/curricula.md) says how to write one, and [Curriculum format](../reference/curriculum.md#adapter-owned-keys) which keys each backend reads.

## Games without a curriculum

These games were tried and do not play here, so nothing in `configs/` names them:

- **MuJoCo** (ant, halfcheetah, hopper, humanoid, walker2d, swimmer, reacher, pusher, the inverted pendulums): their actions are continuous joint torques, which a keyboard cannot drive. The `mujoco` extra installs them for the `gym` backend.
- **stable-retro homebrew** (Tobu Tobu Girl DX, Nomolos, Anguna): stable-retro has no integration for them, and one has to be written before a ROM can run. A game it integrates needs only its ROM and a curriculum.
- **Craftium** (Luanti voxel worlds): it needs its own wheel and the Luanti engine built.
- **Tile Match**: its actions are `Discrete(84)` swaps, which no keyboard plays.
- **2048** (its own `reset()` crashes), **Pathery** and **Wordle** (text or placement actions, no real-time frame), **Mastermind** (it needs Python 3.13 or later).

## How a game reaches a run

A game reaches a run through up to three layers, each a folder of the repository: the game's own repository, checked out under `external/` when its files are read from a checkout; a thin Gymnasium environment under `gym/` when the game ships none, or a rough one; and always an adapter, `humans/adapters/<backend>.py`, which builds the environment and says what to log. The rules of a game stay in the game or its environment, so that a model plays the same game as a participant: [Architecture](../contributing/architecture.md) explains the layers, and [Adding a backend](../contributing/add-a-backend.md) how to add one.
