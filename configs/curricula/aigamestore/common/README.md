# AI GameStore curricula

The `aigamestore` backend's curricula: the ten public [AI GameStore](https://aigamestore.org) games. They are LLM-generated browser games (plain HTML and JavaScript; p5.js, and three.js for game3). There is one file per game, with one game phase per level. `all.json` plays all ten for 15 s each. Every game has `common/<game>.json`, which its phases include (`common/<game>.json`). Each phase states only the level and its title ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Installation

The paper's own agent harness drives a game's page in real time. It pauses the game while the agent thinks. A game played this way can be neither stepped nor replayed. The games therefore ship here with a small Gymnasium environment, aigamestore-gym (`gym/aigamestore/aigamestore_gym/`). The backend wraps it like any other environment:

- The page is still the game. Playwright opens it in Chrome (headless by default) from a small local server. The games need the server because they are ES modules, which need `http://`.
- An init script, `lockstep.js`, takes over the page's clock (`requestAnimationFrame`, `setTimeout`, `performance.now`, `Date`). It also seeds `Math.random`. One `step()` holds a set of keys and advances the game by exactly `frame_skip` of its 60 Hz frames. It then returns the canvas pixels and the game's own `getGameState()`. Nothing happens between steps. An agent that deliberates for a minute and a participant at 10 Hz meet the same game. `reset(seed)` and the actions replay an episode. The game state replays exactly. The pixels replay up to the GPU's rasterisation of gradients. `fps` must therefore equal 60 / `frame_skip` (10 with the default `frame_skip` 6). The run refuses to start otherwise.
- The reward is the change in the game's score. `info["state"]` is the game's own `getGameState()`. The log records each of its top-level fields as `state_<field>`.

```python
import gymnasium as gym, aigamestore_gym
env = gym.make("AIGameStore/game2-level3-v0")  # or AIGameStoreEnv("game2", level=3, frame_skip=6)
obs, info = env.reset(seed=1)                   # obs: the 600x400 canvas, RGB, level 3 just started
obs, r, term, trunc, info = env.step([1, 0, 0, 0, 0, 0])  # hold LEFT (env.keys[0])
```

The `aigamestore` extra (also in `dbp`) installs the environment, editable from `gym/aigamestore`. `gym/aigamestore` also holds the vendored games. Install it with `uv sync --extra aigamestore`, together with every other extra you use (without uv, `pip install -e gym/aigamestore`). It needs a Chromium browser. By default, it uses the Chrome installed on the computer. Run `uv run playwright install chromium` to use Playwright's bundled Chromium instead. Then set the phase's `"browser_channel": null`. The ten games then play one after another with:

```bash
uv run nigym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/aigamestore/all.json
```

A game phase's own fields are `game`, `frame_skip`, `headed`, `browser_channel` and `games_dir`. `game` is `"game1"`…`"game10"`, plus `/level<N>` to name the level, as in `"game2/level3"`. A bare `"game2"` is level 1. Game4 has no levels, so it takes no `/level<N>`. `game` can also be an `http(s)://…/index.html` URL. In that case, `game_keys` lists the keys that game listens for. `frame_skip` defaults to 6. `headed` shows the browser window. `browser_channel` is `"chrome"` by default, or `null` for the bundled Chromium. `games_dir` names a folder of games in place of the vendored one.

## Keys

The environment's action is MultiBinary over the game's keys, in `aigamestore_gym.GAME_KEYS` order. A phase's `controls` values are therefore those indices. The JSON key is what the participant presses. For example, game1's `{"B": 2}` puts the game's SPACE on the B key. Held controls combine. The environment relabels the on-canvas hints to the pressed key. Keep the instructions' Controls text in sync with `controls` by hand. The curricula are keyboard curricula. Game1, game4, game7 and game8 also come in two versions for a Current Designs GMPD3 ([The rig file](https://github.com/hyruuk/neuroimagym/blob/main/docs/rig/rig-file.md)). Each version is a curriculum and its `common/` file. `*-GMPD3-ABXY-nav` moves on the face buttons. `*-GMPD3-stick-nav` moves on the stick and uses the face buttons for the rest. On a controller, game7's weapon keys 1 to 5 have no button. LT gives the next weapon. Take cover is on B in the stick version and has no button in the ABXY version. The controller versions play on a rig whose `"inputs"` list the GMPD3 or an Xbox controller.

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

An episode is one level. It ends on a win, a loss or a level clear, the same way in every game. `reset()` restarts the same level afresh (score 0, full lives). `aigamestore_gym.GAME_LEVELS` has each game's number of levels. Each level is one phase. Drop or reorder the phases as the session needs. The blocks are blocking, as the games are. Each block is its level, played until cleared (mode `episode`, `n_episodes` 1, `advance_on` `["won"]`). A loss restarts the same level. The levels therefore follow one another at the participant's own pace. `duration` is the cap on a level nobody clears. Game1, game7 and game8 set it longer than a run. A level in these games therefore ends only when cleared, forfeited from the menu, or at the run's end. Of the three, game1 and game8 have that menu, and game7 has none. Three games differ:

- **game4** (jetpack runner) has no levels and cannot be won. Each episode is one attempt and ends when it is lost. Its block is in mode `duration`. The block is long enough that attempts follow one another until the run ends.
- **game6** (shadow platformer) is one long level with checkpoints. The block is one attempt that counts only when won. A loss restarts it. `duration` is 300 s.
- **game7** (top-down extract shooter) generates levels without an upper bound. Its curriculum lists the first five.

## Curricula

| file | plays |
|---|---|
| `all.json` | the ten games, 15 s each (`mode` `duration`) |
| `game1.json` | Water Sort, levels 1–9 |
| `game2.json` | Angry-Birds-like, levels 1–9 |
| `game3.json` | twin-stick / top-down shooter (Three.js + canvas HUD), levels 1–7 |
| `game4.json` | jetpack runner, one block of an hour |
| `game5.json` | mouse / cheese platformer, levels 1–6 |
| `game6.json` | shadow platformer, one long level |
| `game7.json` | top-down extract shooter, levels 1–5 |
| `game8.json` | bubble shooter, levels 1–9 |
| `game9.json` | Mega Man-like action platformer, levels 1–7 |
| `game10.json` | haunted mansion escape, levels 1–6 |
| `game<N>-GMPD3-ABXY-nav.json` | game1, game4, game7 or game8 on a controller's face buttons |
| `game<N>-GMPD3-stick-nav.json` | game1, game4, game7 or game8 from `common/game<N>-GMPD3-stick-nav.json`, moving on a controller's left stick |
