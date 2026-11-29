# Rush Hour curricula

The `rushhour` backend's curricula: slide cars to free the red one. [Rush-Hour](https://github.com/chrplr/Rush-Hour) is a sliding-block puzzle written as a psychophysics experiment in Go. Its rules are in a small engine binary. An agent and a participant both play it through rushhour-gym. The 49 puzzles of `all.json` include `common/rushhour.json` (controls, rules text, settings). They state only their puzzle and title. The 392 puzzles of `extended.json` include `common/rushhour-extended.json`. That file is `rushhour.json` with the session's own sentences in its text. `easy.json`, a different task, stands alone.

## Installation

The `rushhour` extra (also in `dbp`) is all there is to install. Install it with `uv sync --extra rushhour` (rushhour-gym >= 0.8.0), together with every other extra you use. On first use, the package downloads the rushhour-env Go engine of the matching Rush-Hour release. The download goes into `~/.cache/rushhour-gym/` (checksum-verified; Linux x86-64, macOS arm64 and Windows x86-64). On a machine without network, play a curriculum once while online, or copy that folder. `RUSHHOUR_ENV_BIN` or the phase's `env_kwargs.binary` names a binary of your own. The environment is `RushHourHuman-v0`. It is the Rush-Hour program's own interface (car selection, its picture, its results columns in `info`). It is all in the package. The adapter is a keymap plus the fields to log. The package's [README](https://github.com/chrplr/Rush-Hour/blob/main/python/README.md) documents the environment, in "A person at the board". One game phase is one puzzle (`env_kwargs.puzzle`, e.g. `"p07"`). The program's ready screens, blank intervals and solved feedback are `message` phases. The curriculum lists them around each puzzle. Every puzzle is therefore its own block in the manifest and its own log folder.

```bash
uv run nigym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/rushhour/levels/easy.json   # 5 min of random easy puzzles
uv run nigym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/rushhour/all.json          # the program's session, then the rest of the library's first block: 49 puzzles, one block each
```

Install the package editable from a Rush-Hour checkout to develop Rush-Hour and NeuroimaGym together. Then point `RUSHHOUR_ENV_BIN` at the engine built there. The adapter uses that engine. The engine's default Go build is headless (no SDL, no C toolchain). It therefore needs only the Go compiler:

```bash
RH=/path/to/Rush-Hour
uv pip install -e "$RH/python"
(cd "$RH" && go build -o rushhour-env ./cmd/rushhour-env)
export RUSHHOUR_ENV_BIN="$RH/rushhour-env"
```

Every `uv sync`, and every `uv run` without `--no-sync`, puts the released package back over the editable one. The engine that `RUSHHOUR_ENV_BIN` names stays. Play with `uv run --no-sync`. Rerun the `uv pip install` line after a sync.

## Keys

The environment's action space is Discrete(12), rushinput's meta-actions. Actions 0-3 choose the car up / down / left / right (spatial, what Rush-Hour's controller stick does). Actions 4/5 choose the previous / next car. Actions 6/7 slide it back (left / up) / forward (right / down) along its own axis. The four-button box uses actions 4-7. Actions 8-11 slide it left / right / up / down. A slide across the car's axis (LEFT on a vertical car) moves nothing. The log records it as event `wrong_axis`. The keys are the rig's ten. A/S choose, the arrows slide by direction, and Z/X slide back / forward. Keys 3/4 and 1/2 do the same as A/S and Z/X, as in `rushinput.DefaultMap` (`rushhour_gym.human.DEFAULT_KEYS`). They are for a button box that sends digits. Choosing calls no engine step. A slide becomes the engine's Discrete(32) action, logged as `env_action`. `env_action` is -1 for a choose or a wrong-axis button press. Keep the instructions' Controls text in sync with `controls` by hand. Reference: https://github.com/chrplr/Rush-Hour/blob/main/python/src/rushhour_gym/human.py

White triangles on the selected car show which of its two slides are legal (from the engine's `action_mask`). They exist because a refused move looks exactly like a dropped button press. `movable_only` true (Rush-Hour's `-movable-only` default) makes selection skip cars that cannot move at all. With false, noticing which cars are stuck becomes part of the search. That is a different task. Keep `movable_only` the same across the sessions you compare.

## Curricula

| file | plays |
|---|---|
| `all.json` | the complete session of Rush-Hour's own program: the 49 puzzles of the library's first block |
| `all-GMPD3-ABXY-nav.json` | the same 49 puzzles on a controller, from `common/rushhour-GMPD3-ABXY-nav.json`. LT/RT choose the car, and X/B/Y/A slide it. Hold LT for the pause menu. |
| `all-GMPD3-stick-nav.json` | the same on a controller's left stick, from `common/rushhour-GMPD3-stick-nav.json`. LT/RT choose the car, and the stick slides it. Hold X for the pause menu. |
| `extended.json` | the library's second block: its 392 puzzles, one game phase each, as in `all.json` |
| `extended-GMPD3-ABXY-nav.json` | the same 392 puzzles on a controller, from `common/rushhour-GMPD3-ABXY-nav.json` |
| `extended-GMPD3-stick-nav.json` | the same on a controller's left stick, from `common/rushhour-GMPD3-stick-nav.json` |
| `easy.json` | 5 min of random easy puzzles (`min_moves_range` 0-12), one after another |

## `all.json`

It ports the participant flow of https://github.com/chrplr/Rush-Hour `main.go`. It has one game phase per puzzle, each blocking (`advance_on` `["won"]`). A puzzle counts once it is solved. Solving is also the only way the engine ends a puzzle. The first 12 puzzles of the library come in its order (easiest first, what Rush-Hour's `-n` presents). The other 37 (p13-p49) then come once each, in a fixed shuffled order (`random.Random(20260913).shuffle`). `puzzle` names each.

A blank 0.8 s message (the ITI) comes before each puzzle. Each puzzle opens on its instructions (headed "Puzzle i of N", over the rules, until SPACE). The block's own result screen follows ("Final score" and "Puzzle solved", for `show_outcome_duration` seconds, default 2). It is text on the plain background, not the solved board Rush-Hour holds. Each puzzle is its own block, with its own log and manifest entry. The puzzle number is the phase's place in the list, because the board carries no counter. The board is drawn like rushui (same layout, palette, white outline and arrows on the selected car). The logged variables carry the columns of Rush-Hour's results file (`event`, `car`, `from_*` / `to_*`, `n_slides`, `solved`, `t_ms`, `trial_ms`).

Rush-Hour stamps button presses and flips on SDL's monotonic clock. Here, a button press gets its timestamp when the loop processes it, within 1/`fps`. These curricula therefore set `fps` 60. A turn-based block steps only on a button press, so the rate costs nothing. `duration` is the cap on each puzzle. CTRL+ESCAPE lets the experimenter quit the run.

## `extended.json`

It has the same flow as `all.json`. It keeps the blank, the instructions headed "Puzzle i of N", the result screen and the closing message. It plays the library's `e` block. Its levels come in increasing order of minimum moves. Within a level, its puzzles come in a fixed shuffled order (`random.Random(20261123).shuffle`, level by level). A run that stops early has therefore played a graded prefix. The order is the same for every participant. `puzzle` names each. The session is hours long. `--resume` continues it from the puzzle where a run stopped. The controller versions list the same puzzles in the same order, without the blanks and the closing message. The controller versions of `all.json` do the same.
