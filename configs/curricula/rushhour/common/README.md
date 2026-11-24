# Rush Hour curricula

The `rushhour` backend's curricula: slide cars to free the red one. [Rush-Hour](https://github.com/chrplr/Rush-Hour) is a sliding-block puzzle written as a psychophysics experiment in Go, with its rules in a small engine binary that an agent and a participant both play through rushhour-gym. The 49 puzzles of `all.json` include `common/rushhour.json` (keys, rules text, settings) and state only their puzzle and title; the 392 of `extended.json` include `common/rushhour-extended.json`, which is `rushhour.json` with the session's own sentences in its text; `easy.json`, a different task, stands alone.

## Setup

The `rushhour` extra (also in `dbp`) is all there is to install: `uv sync --extra rushhour` (rushhour-gym >= 0.8.0), together with every other extra you use. On first use the package downloads the rushhour-env Go engine of the matching Rush-Hour release into `~/.cache/rushhour-gym/` (checksum-verified; Linux x86-64, macOS arm64 and Windows x86-64); on a machine without network, play a curriculum once while online, or copy that folder. `RUSHHOUR_ENV_BIN` or the phase's `env_kwargs.binary` names a binary of your own. The env is `RushHourHuman-v0`: the Rush-Hour program's own interface (car selection, its picture, its results columns in `info`), all in the package; the adapter is a keymap plus the fields to log. The package's [README](https://github.com/chrplr/Rush-Hour/blob/main/python/README.md) documents the env, in "A person at the board". One game phase is one puzzle (`env_kwargs.puzzle`, e.g. `"p07"`), and the program's ready screens, blank intervals and solved feedback are `message` phases the curriculum lists around each puzzle, so every puzzle is its own block in the manifest and its own log folder.

```bash
uv run neuroimagym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/rushhour/levels/easy.json   # 5 min of random easy puzzles
uv run neuroimagym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/rushhour/all.json          # the program's session, then the rest of the library's first block: 49 puzzles, one block each
```

To develop Rush-Hour and neuroimagym together, install the package editable from a Rush-Hour checkout and point at the engine built there, which the adapter then uses. The engine's default Go build is headless (no SDL, no C toolchain), so it needs only the Go compiler:

```bash
RH=/path/to/Rush-Hour
uv pip install -e "$RH/python"
(cd "$RH" && go build -o rushhour-env ./cmd/rushhour-env)
export RUSHHOUR_ENV_BIN="$RH/rushhour-env"
```

Every `uv sync`, and every `uv run` without `--no-sync`, puts the released package back over the editable one (the engine `RUSHHOUR_ENV_BIN` names stays): play with `uv run --no-sync`, and after a sync rerun the `uv pip install` line.

## Keys

The env's action space is Discrete(12), rushinput's meta-actions: 0-3 choose the car up / down / left / right (spatial, what Rush-Hour's gamepad stick does), 4/5 choose the previous / next car, 6/7 slide it back (left / up) / forward (right / down) along its own axis (the four-button box), and 8-11 slide it left / right / up / down. A slide across the car's axis (LEFT on a vertical car) moves nothing and is logged as event `wrong_axis`. The keys are the rig's ten: A/S choose, the arrows slide by direction, Z/X slide back / forward; 3/4 and 1/2 do the same as in `rushinput.DefaultMap` (`rushhour_gym.human.DEFAULT_KEYS`), for a response box that sends digits. Choosing calls no engine step; a slide becomes the engine's Discrete(32) action, logged as `env_action` (-1 for a choose or a wrong-axis press). The instructions' Controls text is kept in sync with `controls` by hand. Reference: https://github.com/chrplr/Rush-Hour/blob/main/python/src/rushhour_gym/human.py

White triangles on the selected car show which of its two slides are legal (from the engine's `action_mask`), because a refused move looks exactly like a dropped keypress. `movable_only` true (Rush-Hour's `-movable-only` default) makes selection skip cars that cannot move at all; false makes noticing which cars are stuck part of the search, a different task, so keep it the same across sessions being compared.

## Curricula

| file | plays |
|---|---|
| `all.json` | the complete session of Rush-Hour's own program: the 49 puzzles of the library's first block |
| `all-GMPD3-ABXY-nav.json` | the same 49 puzzles on a controller, from `common/rushhour-GMPD3-ABXY-nav.json`: LT/RT choose the car, X/B/Y/A slide it, hold LT for the pause menu |
| `all-GMPD3-stick-nav.json` | the same on a controller's left stick, from `common/rushhour-GMPD3-stick-nav.json`: LT/RT choose the car, the stick slides it, hold X for the pause menu |
| `extended.json` | the library's second block: its 392 puzzles, one game phase each, as in `all.json` |
| `extended-GMPD3-ABXY-nav.json` | the same 392 puzzles on a controller, from `common/rushhour-GMPD3-ABXY-nav.json` |
| `extended-GMPD3-stick-nav.json` | the same on a controller's left stick, from `common/rushhour-GMPD3-stick-nav.json` |
| `easy.json` | 5 min of random easy puzzles (`min_moves_range` 0-12), one after another |

## `all.json`

It ports the participant flow of https://github.com/chrplr/Rush-Hour `main.go`: one game phase per puzzle, each blocking (`advance_on` `["won"]`: a puzzle counts once solved, which is also the only way the engine ends one). The first 12 puzzles of the library come in its order (easiest first, what Rush-Hour's `-n` presents), then the other 37 (p13-p49) once each in a fixed shuffled order (`random.Random(20260913).shuffle`); `puzzle` names each.

Each puzzle is preceded by a blank 0.8 s message (the ITI), opens on its instructions (headed "Puzzle i of N", over the rules, until SPACE), and is followed by the block's own result screen ("Final score" and "Puzzle solved", for `show_outcome_duration` seconds, default 2; text on the plain background, not the solved board Rush-Hour holds). Each puzzle is its own block, with its own log and manifest entry; the puzzle number is the phase's place in the list, as the board carries no counter. The board is drawn like rushui (same layout, palette, white outline and arrows on the selected car), and the logged variables carry the columns of Rush-Hour's results file (`event`, `car`, `from_*` / `to_*`, `n_slides`, `solved`, `t_ms`, `trial_ms`).

Rush-Hour stamps keypresses and flips on SDL's monotonic clock; here a key is timestamped when the loop processes it, within 1/`fps`, hence `fps` 60 (a turn-based block steps only on a keydown, so the rate costs nothing). `duration` is the cap on each puzzle; CTRL+ESCAPE is the experimenter's way out.

## `extended.json`

The same flow as `all.json` (the blank, the instructions headed "Puzzle i of N", the result screen, the closing message), over the library's `e` block: its levels in increasing order of minimum moves, and within a level its puzzles in a fixed shuffled order (`random.Random(20261123).shuffle`, level by level), so a run that stops early has played a graded prefix. The order is the same for every participant; `puzzle` names each. The session is hours long: `--resume` carries it on from the puzzle a run stopped in. The controller versions list the same puzzles in the same order, without the blanks and the closing message, like the controller versions of `all.json`.
