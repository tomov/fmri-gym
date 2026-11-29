# MiniHack curricula

The `minihack` backend's curricula: one MiniHack task per file. A task's two views share their game phase in `common/<task>.json` (controls, instructions, settings). The curriculum of each view states only the environment id. The designed levels share no phase.

## Installation

`uv sync --extra minihack` installs MiniHack, NLE and `minihack_levels`. NLE needs `setuptools<81`. Reference: https://github.com/facebookresearch/minihack

## Two views of each task

Each standard task has two curricula on the same level:

- `<task>.json` plays `minihack_levels`' `-Allocentric-v0` twin of the MiniHack id. Its `pixel_crop` is fixed on the level's map. The level holds still and the avatar moves.
- `<task>_egocentric.json` plays MiniHack's own id. Its `pixel_crop` is a 9x9 window centred on the avatar. The avatar holds still and the level slides.

## Keys

Every phase is `is_turn_based`. Action 0 (move N) is also the noop. Thus a real-time loop would walk the avatar north on its own. The arrows map to the cardinal directions. Keep the instructions' Controls text in sync with `controls` by hand.

| shared phase | action space | keys |
|---|---|---|
| `room5x5`, `room15x15`, `mazewalk9x9`, `river` | Discrete(8) compass: 0=N, 1=E, 2=S, 3=W, 4=NE, 5=SE, 6=SW, 7=NW | arrows, and A/S/Z/C for the diagonals NW/NE/SW/SE, laid out as on the keyboard |
| `corridor` | Discrete(11): compass 0-7, 8=OPEN, 9=KICK, 10=SEARCH | arrows, NetHack's Y/U/B/N for the diagonals, and O/K/S for open, kick and search: more than six buttons, so keyboard only |
| `eat` | Discrete(85), the full command set, of which movement and 29=EAT are mapped | arrows, A/S/Z/C, and SPACE to eat |
| designed levels | Discrete(4): 0=N, 1=E, 2=S, 3=W | arrows only |

**Eating** is two NetHack steps. First, SPACE sends the eat command. NetHack then asks "eat it? [ynq]". The participant answers A, the NW diagonal, which sends NetHack's y. NetHack draws the prompt on the tty message line. This line is not part of the pixel observation. The game thus seems to freeze after SPACE. The instructions give the SPACE-then-A recipe. In NetHack, y and n are also the NW and SE movement keys. Thus Y (action 7, 'y') and N (action 5, 'n') also answer yes and no.

## Blocking

Each block is its task, played until completed (`mode` `episode`, `n_episodes` 1, `advance_on` `["won"]`). A death or the environment's own step limit restarts the same level. `duration` caps the block. The cap is 300 s for the standard tasks, and 600 or 900 s for the designed levels. ESC is the experimenter's way out.

## Designed levels

`room_*`, `mazewalk_*` and `river_*` other than the standard tasks are custom MiniHack layouts from `minihack_levels`. They have no monsters or traps, four-direction movement, and a fixed `seed`. Holding X for 1.5 s opens the pause menu (reset, forfeit, resume; UP/DOWN to move, SPACE to pick). In the river levels, the avatar cannot enter unfilled water. Filling the water with boulders keeps the game's native randomness. The seed reproduces a tested route, not every possible action sequence.

## Curricula

| file | plays |
|---|---|
| `corridor.json` | MiniHack-Corridor-R2-Allocentric-v0 |
| `corridor_egocentric.json` | MiniHack-Corridor-R2-v0 |
| `eat.json` | MiniHack-Eat-Allocentric-v0 |
| `eat_egocentric.json` | MiniHack-Eat-v0 |
| `mazewalk9x9.json` | MiniHack-MazeWalk-9x9-Allocentric-v0 |
| `mazewalk9x9_egocentric.json` | MiniHack-MazeWalk-9x9-v0 |
| `mazewalk_branches.json` | MazeWalk: Branches |
| `mazewalk_loops.json` | MazeWalk: Loops |
| `river.json` | MiniHack-River-Allocentric-v0 |
| `river_egocentric.json` | MiniHack-River-v0 |
| `river_commit_to_a_route.json` | River: Commit to a Route |
| `river_four_stone_warehouse.json` | River: Four-Stone Warehouse |
| `river_reposition.json` | River: Reposition |
| `river_three_deliveries.json` | River: Three Deliveries |
| `room5x5.json` | MiniHack-Room-5x5-Allocentric-v0 |
| `room5x5_egocentric.json` | MiniHack-Room-5x5-v0 |
| `room15x15.json` | MiniHack-Room-15x15-Allocentric-v0 |
| `room15x15_egocentric.json` | MiniHack-Room-15x15-v0 |
| `room_beyond_the_next_wall.json` | Room: Beyond the Next Wall |
| `room_find_the_connections.json` | Room: Find the Connections |
| `room_look_before_moving.json` | Room: Look Before Moving |
| `practice-GMPD3-stick-nav.json` (in `minihack/`) | nine levels on a controller's left stick, each capped at 60-240 s. They go from a small room, through monsters, a dark room, a maze and a river, to three designed levels. Each level includes `common/navigate-GMPD3-stick-nav.json`, which maps the four cardinal moves only. A turn-based step is one button press, so a stick diagonal is two moves. Hold X for the pause menu. |
| `all.json` (in `minihack/`) | room5x5, room15x15, mazewalk9x9, corridor, river, eat (allocentric) in a row |
