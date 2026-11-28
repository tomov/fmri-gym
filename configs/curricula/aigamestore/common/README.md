# AI GameStore curricula

The `aigamestore` backend's curricula: the ten public [AI GameStore](https://aigamestore.org) games, LLM-generated browser games (plain HTML and JavaScript; p5.js, and three.js for game3), one file per game with one game phase per level, plus `all.json`, all ten for 15 s each. Every game has `common/<game>.json`, which its phases include (`common/<game>.json`), stating only the level and its title ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Setup

The paper's own model harness drives a game's page in real time and pauses the game while the model thinks, which can be neither stepped nor replayed. So the games ship here with a small Gymnasium env, aigamestore-gym (`gym/aigamestore/aigamestore_gym/`), which the backend wraps like any other env:

- the page is still the game: Playwright opens it in Chrome (headless by default) from a small local server, since the games are ES modules, which need `http://`;
- an init script, `lockstep.js`, takes over the page's clock (`requestAnimationFrame`, `setTimeout`, `performance.now`, `Date`) and seeds `Math.random`, so one `step()` holds a set of keys and advances the game by exactly `frame_skip` of its 60 Hz frames, then returns the canvas pixels and the game's own `getGameState()`. Nothing happens between steps: a model that deliberates for a minute and a participant at 10 Hz meet the same game, and `reset(seed)` and the actions replay an episode (the game state exactly; the pixels up to the GPU's rasterisation of gradients). So `fps` must equal 60 / `frame_skip` (10 with the default `frame_skip` 6), and the run refuses to start otherwise;
- the reward is the change in the game's score, and `info["state"]` is the game's own `getGameState()`, each of whose top-level fields is logged as `state_<field>`.

```python
import gymnasium as gym, aigamestore_gym
env = gym.make("AIGameStore/game2-level3-v0")  # or AIGameStoreEnv("game2", level=3, frame_skip=6)
obs, info = env.reset(seed=1)                   # obs: the 600x400 canvas, RGB, level 3 just started
obs, r, term, trunc, info = env.step([1, 0, 0, 0, 0, 0])  # hold LEFT (env.keys[0])
```

The `aigamestore` extra (also in `dbp`) installs the env, editable from `gym/aigamestore`, where the games are vendored: `uv sync --extra aigamestore`, together with every other extra you use (without uv, `pip install -e gym/aigamestore`). It needs a Chromium browser, the system Chrome by default; for Playwright's bundled Chromium instead, run `uv run playwright install chromium` and set the phase's `"browser_channel": null`. The ten games then play in a row with:

```bash
uv run neuroimagym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/aigamestore/all.json
```

A game phase's own fields are `game` (`"game1"`…`"game10"`, plus `/level<N>` to name the level, as in `"game2/level3"`, where a bare `"game2"` is level 1 and game4, which has no levels, takes none; or an `http(s)://…/index.html` URL, and then `game_keys` lists the keys that game listens for), `frame_skip` (default 6), `headed` (show the browser window), `browser_channel` (`"chrome"` by default, or `null` for the bundled Chromium) and `games_dir` (a folder of games in place of the vendored one).

## Keys

The env's action is MultiBinary over the game's keys, in `aigamestore_gym.GAME_KEYS` order, so a phase's `controls` values are those indices (the JSON key is what the participant presses: game1's `{"B": 2}` puts the game's SPACE on the B key), and held keys combine. The env relabels the on-canvas hints to the pressed key; the instructions' Controls text is kept in sync with `controls` by hand. The curricula are keyboard curricula. Game1, game4, game7 and game8 also come in two for a Current Designs GMPD3 ([The rig file](https://github.com/hyruuk/neuroimagym/blob/main/docs/rig/rig-file.md)), each a curriculum and its `common/` file: `*-GMPD3-ABXY-nav` moves on the face buttons, and `*-GMPD3-stick-nav` on the stick, with the face buttons for the rest (game7's take cover and weapon keys have no button there). They play on a rig whose `"inputs"` list the GMPD3 or an Xbox controller.

| game | `GAME_KEYS` order | reference |
|---|---|---|
| game1 | 0=LEFT, 1=RIGHT, 2=SPACE, 3=Z | [input.js](https://github.com/hyruuk/neuroimagym/blob/main/gym/aigamestore/game1/input.js) |
| game2 | 0=LEFT, 1=RIGHT, 2=UP, 3=DOWN, 4=SPACE, 5=Z | [input.js](https://github.com/hyruuk/neuroimagym/blob/main/gym/aigamestore/game2/input.js) |
| game3 | 0=W, 1=A, 2=S, 3=D, 4=LEFT, 5=RIGHT, 6=UP, 7=DOWN, 8=SPACE, 9=Z, 10=LSHIFT | [input.js](https://github.com/hyruuk/neuroimagym/blob/main/gym/aigamestore/game3/input.js) |
| game4 | 0=SPACE, 1=UP | [input.js](https://github.com/hyruuk/neuroimagym/blob/main/gym/aigamestore/game4/input.js) |
| game5 | 0=LEFT, 1=RIGHT, 2=UP | [controls.js](https://github.com/hyruuk/neuroimagym/blob/main/gym/aigamestore/game5/controls.js) |
| game6 | 0=LEFT, 1=RIGHT, 2=UP, 3=SPACE, 4=Z | [input.js](https://github.com/hyruuk/neuroimagym/blob/main/gym/aigamestore/game6/input.js) |
| game7 | 0=LEFT, 1=RIGHT, 2=UP, 3=DOWN, 4=Z, 5=SPACE, 6=LSHIFT, 7=1, 8=2, 9=3, 10=4, 11=5, 12=X (next weapon) | [input.js](https://github.com/hyruuk/neuroimagym/blob/main/gym/aigamestore/game7/input.js) |
| game8 | 0=LEFT, 1=RIGHT, 2=SPACE, 3=Z | [input.js](https://github.com/hyruuk/neuroimagym/blob/main/gym/aigamestore/game8/input.js) |
| game9 | 0=LEFT, 1=RIGHT, 2=UP, 3=DOWN, 4=Z, 5=SPACE, 6=LSHIFT | [input.js](https://github.com/hyruuk/neuroimagym/blob/main/gym/aigamestore/game9/input.js) |
| game10 | 0=LEFT, 1=RIGHT, 2=UP, 3=DOWN, 4=LSHIFT, 5=SPACE, 6=Z | [game.js](https://github.com/hyruuk/neuroimagym/blob/main/gym/aigamestore/game10/game.js) |

## Levels

An episode is one level: it ends on a win, a loss or a level clear, the same way in every game, and `reset()` restarts the same level afresh (score 0, full lives); `aigamestore_gym.GAME_LEVELS` has each game's count. Each level is one phase; drop or reorder them as the session needs. The blocks are blocking, as the games are: each is its level played until cleared (mode `episode`, `n_episodes` 1, `advance_on` `["won"]`); a loss restarts the same level, so the levels run back to back at the participant's own pace, and `duration` is the cap on a level nobody clears (game1, game7 and game8 set it longer than a run, so a level ends only when cleared, forfeited from the menu (game1 and game8; game7 has none), or at the end of the run). Three games differ:

- **game4** (jetpack runner) has no levels and cannot be won: each episode is one run and ends when it is lost. Its block is in mode `duration`, long enough that runs follow one another until the run ends.
- **game6** (shadow platformer) is one long level with checkpoints: the block is one attempt that counts only when won, a loss restarts it, and `duration` is 300 s.
- **game7** (top-down extract shooter) generates levels without an upper bound; the first five are listed.

## Curricula

| file | plays |
|---|---|
| `all.json` | the ten games, 15 s each (`mode` `duration`) |
| `game1.json` | Water Sort, levels 1–9 |
| `game2.json` | Angry-Birds-like, levels 1–9 |
| `game3.json` | twin-stick / top-down shooter (Three.js + canvas HUD), levels 1–7 |
| `game4.json` | jetpack runner, 10 runs |
| `game5.json` | mouse / cheese platformer, levels 1–6 |
| `game6.json` | shadow platformer, one long level |
| `game7.json` | top-down extract shooter, levels 1–5 |
| `game8.json` | bubble shooter, levels 1–9 |
| `game9.json` | Mega Man-like action platformer, levels 1–7 |
| `game10.json` | haunted mansion escape, levels 1–6 |
| `game<N>-GMPD3-ABXY-nav.json` | game1, game4, game7 or game8 on a controller's face buttons |
| `game<N>-GMPD3-stick-nav.json` | game1, game4, game7 or game8 from `common/game<N>-GMPD3-stick-nav.json`, moving on a controller's left stick |
