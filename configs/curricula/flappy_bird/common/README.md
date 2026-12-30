# Flappy Bird curricula

In the `flappy_bird` backend's curricula, the participant keeps a bird in the air with one button and steers it through the gaps between pipes. The game is that of [flappy-bird-go](https://github.com/chrplr/flappy-bird-go), an experiment program for the MEG, and an agent and a participant both play it through [flappy-bird-go-gym](https://github.com/chrplr/flappy-bird-go/blob/main/python/README.md). Beyond what the `gym` backend does, the adapter plays the game's sound, gives the game the phase's `fps`, and names a crash the outcome `lost`.

## Installation

The `flappy_bird` extra is all there is to install: `uv sync --extra flappy_bird`, together with every other extra you use. The package is pure Python, and comes from its repository at the tag that `pyproject.toml` names.

```bash
uv run nigym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/flappy_bird/levels/flappy_bird.json
```

## Keys

The environment's action space is Discrete(2), the state of the button: 0 is up and 1 is down. The bird flaps when the button goes down, so a button held for several frames is one flap. On the keyboard, SPACE flaps. UP leaves the instructions, because the first flap starts a game: a SPACE that left them would often start it too.

## Settings

| `env_kwargs` | default | |
|---|---|---|
| `gap` | 100 | height of the gaps in pixels of the game's 288 x 512 picture, from 60 to 200; a smaller one is harder |
| `speed` | 120 | scrolling speed in those pixels per second, from 30 to 400 |
| `easy_start` | true | each game starts with gaps 80 pixels taller (200 at most) and pipes 96 pixels further apart; both extras shrink with each pipe, down to none at the 31st |
| `seconds_after_crash` | 0 | least time from the crash to the end of the episode, for the participant to see and hear it |

The phase's `fps` is also the game's, so the bird moves at the same speed at any `fps` from 10 to 1000 that the screen can show. Set it no higher than the screen's refresh rate, and not in `env_kwargs`. The curriculum sets 60. Keep `gap`, `speed` and `easy_start` the same across the sessions you compare.

## What is logged

Every frame has the environment's observation (`flappy_bird_go_gym.OBS_FIELDS`: the bird's height and speed, the button, and the next two pipes) and its `info`: `game_state`, `score`, `bird_y`, `velocity`, and what happened in the frame (`flap`, `game_start`, `pipe`, `point`, and `crash`, which is `pipe` or `ground`). The reward is 1 for each pipe passed. An episode ends with the outcome `lost`. No frame carries a savestate, so `rewind_on` is not available.

A block does not have the same games as a run of flappy-bird-go with the same seed.

## Curricula

| file | plays |
|---|---|
| `flappy_bird.json` | 5 min of games, one after another |
