# VGDL curricula

The `vgdl` backend's curricula: one per game, plus `all.json`, which plays every game for 15 s in a row. Each game's phase is written once, in `common/<game>.json` (controls, level 0, `block_size` 25, 15 fps), and both its own curriculum and `all.json` include it ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Installation

The games come from [tomov/language_and_experience @ dbp](https://github.com/tomov/language_and_experience/tree/dbp), a fork whose `dbp` branch ports VGDL to gymnasium. VGDL therefore runs on gymnasium and numpy 2, in the same Python environment as every other backend. The fork is the `external/vgdl` submodule, at its pinned commit on that branch (see [the installation page](https://github.com/hyruuk/neuroimagym/blob/main/docs/setup/install.md)). A game's files are `<repo>/games/<game>_v0/<game>.txt` and `<game>_lvl<level>.txt`, where `<repo>` is that checkout, or the one that the phase's `repo` names.

The `vgdl` extra installs vgdl-gym (`gym/vgdl/`), the standard Gymnasium environment over the fork's `VGDLEnv`. It takes a game name and a level, offers `reset(seed=)` and an offscreen `render()`, and puts the checkout on `sys.path` itself. Install it with `uv sync --extra vgdl`, together with every other extra you use. Without uv, install it with `pip install -e gym/vgdl`. Then play a VGDL curriculum:

```bash
uv run nigym play --subject sub-01 --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/vgdl/all.json
```

A VGDL block logs each frame's symbolic per-cell object grid (`symbolic_state`) and collision `events` as analysis variables. It also logs an exact savestate (the environment's `get_state`/`set_state`), from which the frame is rebuilt without relying on the game being deterministic.

## Keys

Every game uses the same map: UP/DOWN/LEFT/RIGHT are actions 0/1/2/3, SPACE is 5, and no key held is 4.

## Curricula

| file | plays |
|---|---|
| `aliens.json` | aliens |
| `avoidGeorge.json` | avoidGeorge |
| `beesAndBirds.json` | beesAndBirds |
| `jaws.json` | jaws |
| `missile_command.json` | missile_command |
| `plaqueAttack.json` | plaqueAttack |
| `portals.json` | portals |
| `preconditions.json` | preconditions |
| `pushBoulders.json` | pushBoulders |
| `relational.json` | relational |
| `all.json` | all ten, 15 s each |

The single-game curricula play their game for 300 s.
