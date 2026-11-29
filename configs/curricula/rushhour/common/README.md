# Rush Hour curricula

In the `rushhour` backend's curricula, the participant slides cars to free the red one. [Rush-Hour](https://github.com/chrplr/Rush-Hour) is a sliding-block puzzle written as a psychophysics experiment in Go, with its rules in a small engine binary that an agent and a participant both play through rushhour-gym. The 49 puzzles of `all.json` include `common/rushhour.json` (controls, rules text, settings) and state only their puzzle and title. The 392 puzzles of `extended.json` include `common/rushhour-extended.json`, which is `rushhour.json` with the session's own sentences in its text. `easy.json`, a different task, stands alone.

## Installation

The `rushhour` extra (also in `dbp`) is all there is to install. Install it with `uv sync --extra rushhour` (rushhour-gym >= 0.8.0), together with every other extra you use. On first use, the package downloads the rushhour-env Go engine of the matching Rush-Hour release into `~/.cache/rushhour-gym/` (checksum-verified; Linux x86-64, macOS arm64 and Windows x86-64). On a machine without network, play a curriculum once while online, or copy that folder. `RUSHHOUR_ENV_BIN` or the phase's `env_kwargs.binary` names a binary of your own.

The environment, `RushHourHuman-v0`, is the Rush-Hour program's own interface (car selection, its picture, its results columns in `info`), all in the package, so the adapter is a keymap plus the fields to log. The package's [README](https://github.com/chrplr/Rush-Hour/blob/main/python/README.md) documents the environment, in "A person at the board". One game phase is one puzzle (`env_kwargs.puzzle`, e.g. `"p07"`), so every puzzle is its own block in the manifest and its own log folder. The program's ready screens, blank intervals and solved feedback are `message` phases that the curriculum lists around each puzzle.

```bash
uv run nigym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/rushhour/levels/easy.json   # 5 min of random easy puzzles
uv run nigym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/rushhour/all.json          # the program's session, then the rest of the library's first block: 49 puzzles, one block each
```

To develop Rush-Hour and NeuroimaGym together, install the package editable from a Rush-Hour checkout. Then point `RUSHHOUR_ENV_BIN` at the engine built there for the adapter to use. The engine's default Go build is headless (no SDL, no C toolchain), so it needs only the Go compiler:

```bash
RH=/path/to/Rush-Hour
uv pip install -e "$RH/python"
(cd "$RH" && go build -o rushhour-env ./cmd/rushhour-env)
export RUSHHOUR_ENV_BIN="$RH/rushhour-env"
```

Every `uv sync`, and every `uv run` without `--no-sync`, puts the released package back over the editable one, though the engine that `RUSHHOUR_ENV_BIN` names stays. Play with `uv run --no-sync`. Rerun the `uv pip install` line after a sync.

## Keys

The environment's action space is Discrete(12), rushinput's meta-actions. Actions 0-3 choose the car up / down / left / right, spatially, as Rush-Hour's controller stick does, and 4/5 choose the previous / next car. Actions 6/7 slide it back (left / up) / forward (right / down) along its own axis, and 8-11 slide it left / right / up / down. The four-button box uses actions 4-7. A slide across the car's axis (LEFT on a vertical car) moves nothing and is logged as event `wrong_axis`.

On the keyboard, A/S choose, the arrows slide by direction, and Z/X slide back / forward. Keys 3/4 and 1/2 do the same as A/S and Z/X, as in `rushinput.DefaultMap` (`rushhour_gym.human.DEFAULT_KEYS`), for a button box that sends digits. Choosing calls no engine step; a slide becomes the engine's Discrete(32) action, logged as `env_action`, which is -1 for a choose or a wrong-axis button press. Keep the instructions' Controls text in sync with `controls` by hand. Reference: https://github.com/chrplr/Rush-Hour/blob/main/python/src/rushhour_gym/human.py

White triangles on the selected car show which of its two slides are legal (from the engine's `action_mask`), because a refused move looks exactly like a dropped button press. `movable_only` true (Rush-Hour's `-movable-only` default) makes selection skip cars that cannot move at all. With `movable_only` false, noticing which cars are stuck becomes part of the search: a different task. Keep `movable_only` the same across the sessions you compare.

## Curricula

| file | plays |
|---|---|
| `all.json` | the complete session of Rush-Hour's own program: the 49 puzzles of the library's first block |
| `all-GMPD3-ABXY-nav.json` | the same 49 puzzles on a controller, from `common/rushhour-GMPD3-ABXY-nav.json`: LT/RT choose the car and X/B/Y/A slide it. Hold LT for the pause menu. |
| `all-GMPD3-stick-nav.json` | the same on a controller's left stick, from `common/rushhour-GMPD3-stick-nav.json`: LT/RT choose the car and the stick slides it. Hold X for the pause menu. |
| `extended.json` | the library's second block: its 392 puzzles, one game phase each, as in `all.json` |
| `extended-GMPD3-ABXY-nav.json` | the same 392 puzzles on a controller, from `common/rushhour-GMPD3-ABXY-nav.json` |
| `extended-GMPD3-stick-nav.json` | the same on a controller's left stick, from `common/rushhour-GMPD3-stick-nav.json` |
| `easy.json` | 5 min of random easy puzzles (`min_moves_range` 0-12), one after another |

## `all.json`

It ports the participant flow of https://github.com/chrplr/Rush-Hour `main.go`, with one game phase per puzzle, each blocking (`advance_on` `["won"]`). A puzzle counts once it is solved, which is also the only way the engine ends one. The first 12 puzzles of the library come in its order (easiest first, what Rush-Hour's `-n` presents), then the other 37 (p13-p49) once each in a fixed shuffled order (`random.Random(20260913).shuffle`). `puzzle` names each.

A blank 0.8 s message (the ITI) precedes each puzzle, which opens on its instructions (headed "Puzzle i of N", over the rules, until SPACE). After it comes the block's own result screen ("Final score" and "Puzzle solved", for `show_outcome_duration` seconds, default 2): text on the plain background, not the solved board Rush-Hour holds. Each puzzle is its own block, with its own log and manifest entry, and its number is the phase's place in the list, since the board carries no counter. The board is drawn like rushui (same layout, palette, white outline and arrows on the selected car). The logged variables carry the columns of Rush-Hour's results file (`event`, `car`, `from_*` / `to_*`, `n_slides`, `solved`, `t_ms`, `trial_ms`).

Rush-Hour stamps button presses and flips on SDL's monotonic clock, whereas here a button press gets its timestamp when the loop processes it, within 1/`fps`. These curricula therefore set `fps` 60; the rate costs nothing, because a turn-based block steps only on a button press. `duration` is the cap on each puzzle, and CTRL+ESCAPE lets the experimenter quit the run.

## `extended.json`

It plays the library's `e` block with the same flow as `all.json`: the blank, the instructions headed "Puzzle i of N", the result screen and the closing message. Its levels come in increasing order of minimum moves, so a run that stops early has played a graded prefix. Within a level, the puzzles come in a fixed shuffled order (`random.Random(20261123).shuffle`, level by level), the same for every participant, and `puzzle` names each. The session is hours long, and `--resume` continues it from the puzzle where a run stopped. The controller versions list the same puzzles in the same order, without the blanks and the closing message, as the controller versions of `all.json` do.
