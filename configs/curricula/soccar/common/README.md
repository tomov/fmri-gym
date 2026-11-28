# Soccar curricula

The `soccar` backend's curricula: Rocket League's soccar, one match per episode, 1v1, 2v2 or 3v3. The participant drives a blue car. Bots drive the other cars. A team's cars take turns at the ball. The car nearest the ball chases it. The others wait behind the ball. The participant's car counts as one of its team's cars. While it is the nearest, its teammates leave the ball to it. `levels/1v1.json`, `2v2.json` and `3v3.json` include `common/soccar.json` (a 5:00 match, the keyboard's controls, the instructions). Each names its title ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)). The 2v2 and 3v3 files also name the environment's `team_size`. The 1v1 files leave it at its default, 1. Each also comes in a `*-GMPD3-stick-nav` version: the same match, on a controller. That version includes `common/soccar-GMPD3-stick-nav.json`. It plays on a rig whose `"inputs"` list the GMPD3 or an Xbox controller.

## Installation

`uv sync --extra soccar` (Python 3.11 or later) installs [soccar-gym](https://github.com/hyruuk/soccar-gym) at the commit pyproject.toml pins. It also installs RocketSim's wheel for macOS 14+ on arm64, Linux (x86_64, aarch64) or Windows x86_64. The environment draws the frames offscreen with OpenGL 3.3. On Linux, it uses Mesa's EGL (`libegl1 libegl-mesa0 libgl1-mesa-dri`). Mesa's EGL needs no display. The arena is soccar-gym's homemade one. It holds nothing from the game: soccar-gym builds it from Rocket League's published field dimensions and from lengths measured on the community's reference meshes. Its goals are round at the back, as the game's are: a ball shot in rolls up the back and out again, and a car can drive up the back onto the roof.

## Options

The levels, each on the keyboard and, as `<level>-GMPD3-stick-nav.json`, on a controller:

| Level | Match | Bots |
|---|---|---|
| `1v1.json` | 1v1 | the opponent is `chaser` |
| `1v1-beast.json` | 1v1 | the opponent is `beast` |
| `2v2.json`, `3v3.json` | 2v2, 3v3 | every bot is `chaser` |
| `2v2-beast.json`, `3v3-beast.json` | 2v2, 3v3 | every bot is `beast`, teammates and opponents |

A level of your own includes `common/soccar.json` or `common/soccar-GMPD3-stick-nav.json` and sets what it changes in `env_kwargs`. The settings a curriculum can change:

| `env_kwargs` | Values | Default |
|---|---|---|
| `match_seconds` | the regulation time, in seconds. A tie plays overtime until a goal | 300 |
| `team_size` | cars a team: 1, 2 or 3 | 1 |
| `bots` | the bot of a car, by the car's name: `chaser` or `beast` ([Bots](#bots)) | `chaser` for every car |
| `car_bodies` | the body of a car, by the car's name: `octane`, `dominus`, `plank`, `breakout`, `hybrid` or `merc` ([Cars](#cars)) | a different body for each car; the participant's is an Octane |
| `camera` | Rocket League's camera settings, by name: `field_of_view` (60 to 110), `distance` (100 to 400), `height` (40 to 200), `angle` (-15 to 0), `stiffness` (0 to 1), `transition_speed` (1 to 2) | 110, 270, 100, -3, 1, 1 |
| `render_width`, `render_height` | the frame's size, in pixels | 1024, 576 |

The cars are named `blue1` (the participant's), `blue2`, `blue3`, `orange1`, `orange2` and `orange3`. For example, a 3v3 of two minutes, with `chaser` teammates that leave the ball to the participant, `beast` opponents, and the participant in a Dominus:

```json
{
  "curriculum": [
    {
      "__include": "../common/soccar-GMPD3-stick-nav.json",
      "env_kwargs": {
        "team_size": 3,
        "match_seconds": 120,
        "bots": {"orange1": "beast", "orange2": "beast", "orange3": "beast"},
        "car_bodies": {"blue1": "dominus"}
      },
      "instructions": {"title": "Soccar: 3v3"}
    }
  ]
}
```

The phase's own fields are the curriculum's, as for every game ([the curriculum reference](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md)): `duration` (600 s, enough for a 5:00 match and its pauses), `n_episodes` (1 match), `fps` (60, the game's real speed), `controls` and `instructions`. A longer `match_seconds` needs a longer `duration`.

## Cars

Each car has one of Rocket League's six bodies: `octane`, `dominus`, `plank`, `breakout`, `hybrid` or `merc`. A body has its own hitbox and wheels, so it drives and hits the ball a little differently. A curriculum chooses bodies with the environment's `car_bodies`, by the car's name: `"env_kwargs": {"car_bodies": {"blue1": "dominus", "orange1": "merc"}}`. The participant's car is `blue1`. A car left out keeps its default. Blue's cars are an Octane (the participant's), a Breakout and a Hybrid. Orange's are a Dominus, a Plank and a Merc. The defaults are the same in every match, and the block's log names each car's body.

## Bots

A bot drives every car but the participant's. A curriculum names a car's bot with the environment's `bots`: `"env_kwargs": {"bots": {"orange1": "beast"}}`. A car left out gets `chaser`. The block's log names each car's bot.

- `chaser` is soccar-gym's scripted bot. It goes for the ball when it is its team's nearest car, and waits behind the ball otherwise. It does not jump at the ball.
- `beast` is [Beast from the East](https://github.com/NicEastvillage/RLBot-Beast) by NicEastvillage, a bot of the RLBot community (MIT licence). It dodges into its shots, clears, saves, carries the ball and collects boost. In soccar-gym's ten test matches it beat `chaser` 46 goals to 10. It plays for itself, so it is an opponent more than a teammate.

`levels/1v1-beast.json` is the 1v1 against `beast`. In `levels/2v2-beast.json` and `levels/3v3-beast.json`, `beast` drives every car but the participant's, teammates and opponents. Each has its `*-GMPD3-stick-nav` version.

## Replay

A 1v1 replays exactly from its seed and actions, with any bodies and either bot. A 2v2 or a 3v3 does not always. RocketSim steps its cars in the order it holds them in memory. That order differs from one process to the next, and the match can go another way from the first time cars touch. In soccar-gym's tests this happened in about one process in four, over 30 s matches. The frames and the log of the run as played are complete in every case.

## Buttons

The environment's action is MultiBinary(12), a controller's buttons. Its first four indices are 0 throttle, 1 reverse, 2 stick left and 3 stick right. Stick left and stick right steer on the ground and yaw in the air. The next four are 4 stick up (nose down), 5 stick down (nose up), 6 jump and 7 boost. The last four are 8 powerslide, 9 ball cam, 10 air roll left and 11 air roll right. In the air, powerslide makes stick left and stick right roll the car. A button press on ball cam switches between car cam and ball cam. Held buttons combine. Each stick button is the stick pushed all the way. `soccar.json` keeps Rocket League's PC keys W / S (throttle, reverse) and A / D (steer). It also keeps Q / E (air roll). In Rocket League, W / S also pitch the car. Here, a key holds only one button. Pitch therefore has keys of its own (UP / DOWN). Jump and boost, on the mouse in Rocket League, are on SPACE and X. Powerslide, on Left Shift in Rocket League, is on Z. Ball cam is on C. The shift, control and alt keys are the experimenter's here. `soccar-GMPD3-stick-nav.json` keeps Rocket League's controller defaults on the controls a GMPD3 has. RT is throttle, LT is reverse, and the stick steers and pitches. A is jump, B is boost, X is powerslide and Y is ball cam. Air roll left and right have no control. Rocket League also leaves them unbound on a controller. Each trigger and each side of the stick is a button, held from half its travel. For the stick, its controller's calibration sets where half its travel is ([Controllers and calibration](https://github.com/hyruuk/neuroimagym/blob/main/docs/rig/controllers.md)). The participant's car therefore steers and pitches all the way or not at all, as on the keyboard. Keep each shared phase's Controls text and controls image (`configs/images/controls/soccar/`) in sync by hand.

## Timing

Physics runs at 120 Hz. A step advances `ticks_per_step` (2) ticks. The game therefore plays at its real speed at 60 fps. A phase at another fps plays faster or slower. The run reports the speed on the console and in the manifest. On an Apple M4, a step takes 0.1 ms in 1v1 and 0.25 ms in 3v3. A 1024x576 frame takes about 3 ms.

## Logging

Per frame, the log holds the action and the reward. The reward is +1 for each blue goal and -1 for each orange one. The log also holds the environment's `sample_fields`. These are the match's phase, clock, overtime and score, and the goal scored during the step. They also include whether ball cam is on, and the ball. Each car's fields are under its name, from `blue1` (the participant's car) to `orange3`. They are its position, velocity, rotation, boost, ground and supersonic flags, and demolition. They also include the touches and demolitions of the step, and the controls the car obeyed. The run stores every frame, about 48 KB each at 1024x576 (170 MB a minute). The block's `block_end` record carries the end state and the environment's provenance. The provenance holds the package versions, the collision meshes' SHA-256s and the number of cars per team. It also holds the tick rates, the OpenGL renderer, and the camera and controller settings. On a machine with the same provenance, a block replays bit for bit from `episode_seeds` and the actions.
