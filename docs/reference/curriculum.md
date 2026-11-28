# Curriculum format

Every field of a curriculum file, with its default. How to write one, from the examples, is [Curricula](../sessions/curricula.md); the words are defined in [Concepts](../overview/concepts.md).

## The file

A curriculum is one JSON object with one section, `"curriculum"`, the list of its phases in order:

```json
{
  "## why": "a comment: any key that starts with ## is read by nothing",
  "curriculum": [
    {"type": "fixation", "duration": 2.0},
    {"type": "game", "backend": "ale", "game": "ALE/Pong-v5", "fps": 60,
     "mode": "duration", "duration": 30.0,
     "controls": {"": 0, "UP": 2, "DOWN": 3, "SPACE": 1, "UP+SPACE": 4, "DOWN+SPACE": 5}}
  ]
}
```

A phase's `"type"` is `fixation`, `message`, `survey` or `game`. The run stops at start-up, naming the reason, on a bare list, an unknown top-level key, a curriculum with no phase, an unknown phase type, or a phase key that starts with `_` (but `__include`, below). A key that starts with `##` is a comment, at the top or in a phase. A key that no part of the code reads is ignored without a word, so check a key's spelling against the tables below.

Every phase may set **`include_on_resume`** (default `false`): a run started with `--resume` plays it first, before carrying on. Only the non-game phases a curriculum opens with may set it, in an unbroken row from the first phase.

The curriculum's path names the run's BIDS task ([The configs folder](configs-layout.md#task-labels)).

## Fixation

A fixation cross.

| field | default | |
|---|---|---|
| `duration` | `2.0` | seconds, more than 0 |

## Message

Text on the screen, until its duration ends, a press, or whichever comes first.

| field | default | |
|---|---|---|
| `text` | `""` | a string, or a list of lines |
| `duration` | none | seconds, more than 0 |
| `controls_to_dismiss` | none | a list of controls: a press of one ends the message (with a `duration`, whichever comes first) |
| `control` | `"SPACE"` | the control that ends a message with neither `duration` nor `controls_to_dismiss`; `"any"`: any control |
| `align` | `"center"` | `"center"` or `"left"` |

A line of text that is only an image, `![<alt text>](<path from configs/>)`, shows that image instead, fitted to the window: a PNG or JPEG, its path from the repository's `configs/` folder (`images/controllers/xbox-controller.png`, say). An image that cannot be read stops the run at start-up. The same holds for the text of instructions, of a hint and of a menu.

## Survey

Questions on a scale, one screen each, each answered by one press.

| field | default | |
|---|---|---|
| `questions` | `[]` | a list of questions |
| `controls` | `["1", "2", "3", "4", "5", "6", "7"]` | one control per point of the scale, from the lowest: two or more, all different |

Each answer is recorded in the manifest's entry for the phase: the question, the point (from 1), the control and its time. A curriculum played on a controller names its buttons (`["CONTROLLER_BUTTON_Y", ...]`).

## Game

A block of one or more episodes of one environment.

| field | default | |
|---|---|---|
| `backend` | `"gym"` | the [backend](../backends/index.md) that plays it |
| `game` | required | the environment's id, as the backend reads it |
| `controls` | required | the controls and the actions they send, the whole map ([Controls](#controls)) |
| `fps` | required | steps per second, more than 0. The engine's own rate plays the game at its real speed and fits its sound (console cores and Atari about 60, Doom 35 divided by its `frame_skip`); another rate plays it slower or faster, and the console and the manifest say the speed |
| `mode` | `"duration"` | `"duration"`: the block lasts `duration`; `"episode"`: it lasts `n_episodes` episodes, at most `duration` |
| `duration` | `30` (duration mode), `300` (episode mode) | seconds |
| `n_episodes` | `1` | the episodes of an episode-mode block |
| `advance_on` | every outcome | episode mode only: the [outcomes](#outcomes) that count towards `n_episodes`. An episode that ends otherwise plays the same episode again, so a level is repeated until it is cleared |
| `rewind_on` | none | outcomes among `won`, `lost`, `terminated`: an episode ending so sends the world back `rewind_frames` frames, and play goes on from there as a new episode, which does not count towards `n_episodes`. Only backends whose savestate is taken every frame can rewind (ale, retro, vgdl, crafter); another stops at the block's first frame |
| `rewind_frames` | none | how many frames back, 1 or more; given with `rewind_on` |
| `show_outcome_duration` | `2.0` | seconds the score and the outcome stay after each episode, 0 or more |
| `seed` | derived | the block's base seed: its episodes play `seed`, `seed + 1`, ... Pinned, every participant and every run meets the same episodes; left out, it is derived from the run's name and the phase's place, so no two runs meet each other's. The manifest records every seed played |
| `is_turn_based` | `false` | step once per press of a control the phase maps, and never between presses (grid worlds, puzzles); the standing frame is redrawn meanwhile for the status strip, which steps, logs and sends nothing |
| `has_audio` | `true` | `false` mutes the block; its sound is still logged. A block plays sound when both this and the rig's `has_audio` are true |
| `state_stride` | `1` | a savestate every this many frames, and always at an episode's first frame |
| `frame_stride` | `1` | keep every this-th frame in `frames.h5`; `0` keeps none |
| `text` | none | the game's name on the loading screen, which otherwise says only *Loading* |
| `instructions` | none | the screen before the block ([Instructions](#instructions)) |
| `menu` | none | the pause menu ([Menu](#menu)) |
| `hint` | none | the hint ([Hint](#hint)) |
| `hud` | both lines shown | the status strip ([Status strip](#status-strip)) |

A game phase's other keys are its backend's ([Adapter-owned keys](#adapter-owned-keys)).

### Outcomes

How an episode ended, in its `episode_end` line and in the block's summary:

| outcome | the episode |
|---|---|
| `won`, `lost` | ended, and the game said how (where its adapter can tell) |
| `terminated` | was ended by the environment, which did not say how |
| `truncated` | reached the environment's own step limit |
| `playing` | was cut off by the block's clock |
| `reset`, `forfeit` | was started over, or given up, from the pause menu |
| `quit` | was stopped by the run being quit |

### Instructions

The screen before a game block, headed *Starting:* and its title (*Resuming:* when the run carries on a block an earlier run stopped). It is outside the block's clock, inside the run's.

| field | default | |
|---|---|---|
| `title` | required | the game's name, in the heading |
| `text` | `""` | as a message's |
| `align` | `"center"` | `"center"` or `"left"` |
| `duration` | none | seconds |
| `controls_to_dismiss` | none | a press of one ends the screen |

At least one of `duration` and `controls_to_dismiss` is given. No other field is accepted.

The instructions of a team's curriculum, whose `text` holds a line that is only an image, the controls of the game on the participant's controller:

![Starting: Basic, two lines about the game, an image of the controller with what each control does, and Press A to start.](../images/screens/instructions-controller.png)

### Menu

The pause menu: holding `control` for `hold` seconds, even a control that acts in the game, pauses the game and shows the options; `move` steps through them and `confirm` picks one. `reset` starts the episode over, with the same seed; `forfeit` ends the block and goes on to the next phase; `resume` goes back to the game. The block's clock runs on meanwhile.

| field | default | |
|---|---|---|
| `control` | required | the control held to open it |
| `hold` | `5.0` | seconds it is held |
| `after` | `15.0` | seconds into the block before it opens; `0`: from the start |
| `options` | `["reset", "forfeit", "resume"]` | any of them, in the order shown |
| `move` | `["UP", "DOWN"]` | the controls to the previous and the next option |
| `confirm` | `"SPACE"` | the control that picks |
| `text` | none | lines under the options, which say in the participant's words how to choose; without it, a line names `move` and `confirm` |

An episode started over does not count towards `n_episodes`. The manifest's entry for the phase records the settings and every time the menu opened, with what was chosen.

### Hint

Holding `control` for `hold` seconds pauses the game and shows `text` until the control is let go: the controls, say, for a participant who forgot them. The block's clock runs on meanwhile.

| field | default | |
|---|---|---|
| `control` | required | the control held to show it |
| `text` | required | as a message's |
| `hold` | `3.0` | seconds it is held |
| `after` | `0.0` | seconds into the block before it opens |

The manifest's entry for the phase records every time it was shown.

### Status strip

A strip above the frame shows the seconds left in the block in its left corner and the episode's score in its right, without covering the game. A game may add its own fields between them (Crafter's task).

| field | default | |
|---|---|---|
| `show_time_remaining` | `true` | the seconds left |
| `show_score` | `true` | the score |

A hidden line leaves its corner empty; with both hidden, the strip is gone and the frame takes the whole screen.

## Shared phases: `__include`

The levels of one game share most of their game phase. A phase can start from a shared one and state only what differs:

```json
{"__include": "../common/freedoom1.json", "game": "VizdoomFreedoom1E2M5-S2-v0",
 "instructions": {"title": "Freedoom: Underground Hub"}}
```

`__include` names a file, relative to the curriculum's own folder, holding one phase object. The phase's other keys are laid over it: an object in both is merged key by key (the line above changes the title and keeps the instructions' text), and anything else, a list, a number or a string, replaces the shared value whole. A key cannot be taken away, so a shared phase holds only what every phase including it keeps. A shared phase may include another, relative to its own folder; an include that comes back round is refused.

Shared phases live in folders named `common`, which hold no curricula. Includes are resolved when the file is read, so the run, and the manifest that records the curriculum, see each phase written out in full.

## Controls

A game phase's `controls` maps controls to the actions the environment's `step` takes, written in JSON. There is no default: the file says what every key and button does, and a phase without `controls` is refused.

- A **control** is a name from [`humans/inputs/control_names.py`](https://github.com/hyruuk/neuroimagym/blob/main/humans/inputs/control_names.py): a keyboard key (`UP`, `SPACE`, `A` to `Z`, `0` to `9`, `KP0` to `KP9`, ...) or a controller's control (`CONTROLLER_BUTTON_A`, `CONTROLLER_AXIS_LEFTY_UP`, ...). Controls joined with `+` are a combination (`"UP+SPACE"`). A name no device has is refused, and so is an experimenter's key: RETURN, ESCAPE, the function keys `F1` to `F12` and the modifiers `LSHIFT`, `RSHIFT`, `LCTRL`, `RCTRL`, `LALT`, `RALT`.
- The **action** follows the environment's action space, which picks the keymap:

| action space | a control's value | `""`, nothing held |
|---|---|---|
| `MultiBinary` | the index of the button the control holds down; held controls combine, as on a controller | refused: nothing held is every button up |
| `Discrete` | the action's index; of the combinations held, the one with the most controls wins | required, unless `is_turn_based` |
| `Box`, whole actions | the whole action, a list (`"LEFT": [-1.0, 0.0]`); the most specific combination wins | required, unless `is_turn_based` |
| `Box`, dimensions | one dimension of the action, set by the control's value: the dimension's index (`"CONTROLLER_AXIS_LEFTX": 0`: the value as it is), or `{"dimension": 2, "range": [0.5, 1]}`, which maps the control's least and greatest values onto the two numbers (`[1, -1]` flips a stick) | required: the action whose dimensions no control sets |

A value that is not an action of the space, and any other action space, are refused when the environment is built. Each backend's README says its space and what its indices mean ([Backends](../backends/index.md)). For an Atari game, the environment lists them:

```python
import gymnasium as gym, ale_py; gym.register_envs(ale_py)
gym.make("ALE/Pong-v5").unwrapped.get_action_meanings()
# ['NOOP', 'FIRE', 'RIGHT', 'LEFT', 'RIGHTFIRE', 'LEFTFIRE']: RIGHT is 2, LEFT is 3
```

A control's value:

| control | its value | at rest |
|---|---|---|
| a key or a button | 1 held, 0 not | 0 |
| a trigger (`CONTROLLER_AXIS_TRIGGERLEFT`) | how far it is pulled, 0 to 1 | 0 |
| a side of a stick (`CONTROLLER_AXIS_LEFTY_UP`) | how far it is pushed that way, 0 to 1 | 0 |
| a stick axis (`CONTROLLER_AXIS_LEFTX`), only as a dimension | where it is, -1 to 1 (left and up negative) | 0 |

A stick is read through its calibration ([Controllers and calibration](../rig/controllers.md)). A whole stick axis is never held, so it sets a dimension and nothing else; a dimension is set by one control, never by a combination or by two controls. The action is clipped to the space.

In real time, a frame's action is that of the controls held at the tick and of those pressed during the frame, so a tap shorter than a frame counts. In a turn-based phase, each press of a control mapped alone steps once; combinations play no part.

A curriculum plays on the rigs whose input devices have every control it names, in `controls` and in its messages, surveys, instructions, menus and hints; on another, the run stops at start-up and names them.

## Resuming a changed curriculum

A run started with `--resume` carries on the game block where the participant's latest run of the curriculum stopped. The phase may have changed since, in these fields only: `duration`, `n_episodes`, `advance_on`, `show_outcome_duration`, `instructions`, `controls`, `menu`, `hint`, `hud`, `seed`, `has_audio`, `rewind_on` and `rewind_frames`, and its comments. A change to any other field makes it another game, and the run stops at start-up naming the fields that changed.

## Adapter-owned keys

The keys of a game phase beyond those above are read by its backend's adapter. `env_kwargs` is the environment's constructor options, passed as they are, for the backends that take it; the others are the adapter's own. Each backend's README says what they mean and which its curricula use.

| backend | its keys |
|---|---|
| [`gym`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/gym/common/README.md) | `env_kwargs`; `import_module` (a module imported first, which registers the id); `legacy_gym` (`true`: an old-`gym` id, through shimmy) |
| [`ale`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/ale/common/README.md) | `save_pixels` (also log the indexed screen) |
| [`retro`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/retro/README.md) | `state` (a named savestate or level), `scenario`, `save_pixels` |
| [`crafter`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/crafter/common/README.md) | `env_kwargs`, `show_achievements`, `cues`, `cue_overlay`; `game` is `Crafter-v0` or `CrafterMenu-v0` |
| [`minihack`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/minihack/common/README.md) | `observation_keys` |
| [`nethack`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/nethack/README.md) | `cell_px` (pixels per terminal cell, 10) |
| [`vgdl`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/vgdl/common/README.md) | `level` (0), `block_size` (pixels per cell, 25), `repo` |
| [`vizdoom`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/vizdoom/common/README.md) | `env_kwargs` |
| [`coom`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/coom/common/README.md) | `env_kwargs` (`task`, `seed`, `audio_buffer_enabled`, `audio_efx`), `repo` |
| [`baba`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/baba/README.md) | none |
| [`baba_auto`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/baba_auto/common/README.md) | `repo` |
| [`rushhour`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/rushhour/common/README.md) | `env_kwargs`; `game` is `RushHourHuman-v0` |
| [`aigamestore`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/aigamestore/common/README.md) | `game_keys`, `frame_skip` (6), `headed`, `browser_channel` (`"chrome"`), `games_dir` |
| [`arc3`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/arc3/common/README.md) | `environments_dir`, `cell_px` |
| [`stk`](https://github.com/hyruuk/neuroimagym/blob/main/configs/curricula/stk/common/README.md) | `action_mode` (required), `track`, `laps`, `num_karts`, `difficulty`, `frame_skip` (2), `screensize` (`"640x360"`), `binary` |

`repo` names a checkout of the game's repository other than the one under `external/` ([External checkouts](../setup/install.md#external-checkouts)).
