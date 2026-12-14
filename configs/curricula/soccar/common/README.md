# Soccar curricula

The `soccar` backend's curricula: Rocket League's soccar against bots, and the lessons and drills that teach it. The participant drives a blue car. Bots drive the other cars. Every level includes `common/soccar.json`, which holds the keyboard's controls, the instructions and a 5:00 match ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)). A level states its title and what it changes in `env_kwargs`. Each level also comes in a `*-GMPD3-stick-nav` version: the same level, on a controller. That version includes `common/soccar-GMPD3-stick-nav.json`. It plays on a rig whose `"inputs"` list the GMPD3 or an Xbox controller.

## Installation

`uv sync --extra soccar` (Python 3.11 or later) installs [soccar-gym](https://github.com/hyruuk/soccar-gym) at the commit pyproject.toml pins. It also installs RocketSim's wheel for macOS 14+ on arm64, Linux (x86_64, aarch64) or Windows x86_64. `uv run soccar-bots fetch kilobyte` downloads the two weight files of Kilobyte (17 MB), the bot of the 1v1 and 3v3 levels. Without them, a block of those levels stops when it starts, and the error names the command. The lessons and the drills need no download. The environment draws the frames offscreen with OpenGL 3.3. On Linux, it uses Mesa's EGL (`libegl1 libegl-mesa0 libgl1-mesa-dri`). Mesa's EGL needs no display. The arena is soccar-gym's homemade one. It holds nothing from the game: soccar-gym builds it from Rocket League's published field dimensions and from lengths measured on the community's reference meshes. Its goals are round at the back, as the game's are: a ball shot in rolls up the back and out again, and a car can drive up the back onto the roof.

## Levels

Each level is on the keyboard and, as `<level>-GMPD3-stick-nav.json`, on a controller:

| Level | Plays | A block ends |
|---|---|---|
| `practice.json` | the tutorial, in two blocks: Controls (10 lessons: drive, steer, reverse, boost, drift, jump, double jump, flip, air control, ball cam), then Rules (7 lessons: score, defend, the kickoff, the walls, boost pads, demolitions, the clock) | after its last lesson is passed, or after 15:00 (Controls) and 10:30 (Rules) |
| `drills.json` | the three sets of drills below, in three blocks: basics, mechanics, aerial shots | as each of the three |
| `drills_basics.json` | 10 drills: shots on an open goal, rings on the floor and in the air, a first touch in the air, a save | after 3 attempts at each drill, or after 15:00 |
| `drills_mechanics.json` | 10 drills: the power shot, the wall, the half-flip, the fast aerial, the wavedash, the carry, the catch, the flick, the speed flip, the kickoff | after 3 attempts at each drill, or after 15:00 |
| `drills_aerials.json` | 8 drills: a goal off a touch in the air, on still balls and then on balls that move | after 3 attempts at each drill, or after 12:00 |
| `1v1_beginner.json`, `1v1_easy.json`, `1v1_medium.json`, `1v1_hard.json` | a 5:00 match of 1v1 against `kilobyte` at skill 1, 5, 8 or 14 | at the match's end |
| `3v3_beginner.json`, `3v3_easy.json`, `3v3_medium.json`, `3v3_hard.json` | a 5:00 match of 3v3. `kilobyte` at skill 1, 5, 8 or 14 drives the five other cars, teammates and opponents | at the match's end |
| `staircase.json` | a 5:00 match of 1v1 a run, against `kilobyte` at a skill that follows the score, goal by goal ([The staircase](#the-staircase)) | never: each run plays one match of it, and the next run carries it on |

Kilobyte's skills carry Rocket League's ranks, which are its author's estimates: 1 is Bronze I, 5 is Silver II, 8 is Gold II and 14 is Diamond II ([Bots](#bots)). They have not been measured against participants here.

## A session

`configs/examples/sessions/soccar-fmri-stick-nav.sh` is a session of eight runs on a controller, and `soccar-xbox-stick-nav.sh` is the same session on a desk with an Xbox controller ([Session scripts](https://github.com/hyruuk/neuroimagym/blob/main/docs/sessions/session-scripts.md)). The runs are, in order: `practice`, the 1v1 matches `1v1_beginner`, `1v1_easy` and `1v1_medium`, `drills`, then the three matches again. A match played twice has another seed the second time, so its kickoffs differ.

## The staircase

`staircase.json` is 5:00 matches of 1v1 against `kilobyte`, one match a run. Kilobyte's skill follows the score. It is 1 at first. Each goal that the participant scores takes it a skill up, and each goal that they concede takes it a skill down, from 1 to 22, Kilobyte's skills ([Bots](#bots)). The skill changes in the match: the kickoff after a goal is played at the new skill.

The block does not end by itself. A run plays one match of it (`episodes_per_run`), and `--resume` starts the next run's match at the level where the run before stopped:

```bash
uv run nigym play --subject sub-01 --ses 1 --run 1 --rig configs/<team>/rigs/<rig>.json --resume --curriculum configs/curricula/soccar/levels/staircase.json
```

A run that is stopped during a match carries that match on in the next run. Without `--resume`, a run starts the staircase again at skill 1. The level is the environment's (`staircase`, [Options](#options)). Each frame's `staircase_level` logs it, and the match's `episode_start` line holds the level that the match began at. The console says the level at the match's start and at each change, with the score, and the run's log keeps those lines (`console`).

## Lessons and drills

With `env_kwargs.scenario`, an episode is one attempt at a scenario of a soccar-gym pack, in place of a match. `tutorial-controls` and `tutorial-rules` are the tutorial's lessons. `basics`, `mechanics` and `aerial-shots` are the drills. A scenario has a start, a goal and a time limit. An attempt that reaches the goal is passed, and the episode's outcome is `won`. An attempt that fails is `lost`. The environment draws the lesson's text and the instructions on its own frames. The outcome screen after the episode says whether the attempt passed.

- **Pages.** `attempt_start` is `"pages"`. The attempt waits while the participant reads. A lesson's text is shown one paragraph at a time. A button press on jump (A, or SPACE) shows the next paragraph. After the last one, it begins the attempt. A button press on powerslide (B, or Z) shows the paragraph before. The car obeys nothing until the participant releases the jump button, so it does not jump. `"countdown"` starts each attempt after 3 s with the whole text on one frame, and `"now"` starts it at once.
- **Order.** `seed` is 0, so every participant meets the scenarios in the pack's order. Of a pack's n scenarios, episode number k is an attempt at scenario k modulo n: the pack again and again.
- **No examples.** soccar-gym has an example of each scenario, played by a script with the 12 buttons. No level here shows it: `examples` stays `"never"`.
- **A lesson is repeated until it is passed.** The practice blocks set `advance_on` to `["won"]`: a failed attempt plays the same lesson again, from the first page of its text. Their `n_episodes` is n.
- **A drill is attempted three times.** The drills blocks count every attempt, passed or failed. Their `n_episodes` is 3n: the pack three times, so the three attempts at a drill are not in a row. For another number of attempts, set `n_episodes` to n times that number. For drills that are repeated until passed, set `advance_on` to `["won"]`.

`input_names`, a key of each shared phase beside its `controls`, says what holds each input on that device. The adapter gives it to the environment, and the lessons' text names the controls by it ("Hold X until you see the two trails"). Its names are `throttle`, `reverse`, `steer`, `pitch`, `forward`, `jump`, `boost`, `powerslide`, `ball_cam`, `air_roll_left` and `air_roll_right`, and an input left out keeps soccar-gym's own words ("the jump button"). Keep it in sync with `controls` by hand. It is the phase's own key and not one of `env_kwargs`: it differs with the device, and the game does not.

## Options

A level of your own includes `common/soccar.json` or `common/soccar-GMPD3-stick-nav.json` and sets what it changes in `env_kwargs`. The settings a curriculum can change:

| `env_kwargs` | Values | Default |
|---|---|---|
| `match_seconds` | the regulation time, in seconds. A tie plays overtime until a goal | 300 |
| `team_size` | cars a team: 1, 2 or 3 | 1 |
| `bots` | the bot of a car, by the car's name: `chaser`, `beast` or `kilobyte?skill=N` ([Bots](#bots)). In a lesson or a drill, it replaces the bot that the scenario gives the car | `chaser` for every car |
| `car_bodies` | the body of a car, by the car's name: `octane`, `dominus`, `plank`, `breakout`, `hybrid` or `merc` ([Cars](#cars)) | a different body for each car; the participant's is an Octane |
| `camera` | Rocket League's camera settings, by name: `field_of_view` (60 to 110), `distance` (100 to 400), `height` (40 to 200), `angle` (-15 to 0), `stiffness` (0 to 1), `transition_speed` (1 to 2) | 110, 270, 100, -3, 1, 1 |
| `render_width`, `render_height` | the frame's size, in pixels | 1024, 576 |
| `scenario` | a pack, or one scenario of it as `PACK/SCENARIO`: the block plays attempts in place of matches ([Lessons and drills](#lessons-and-drills)) | none: matches |
| `attempt_start` | how an attempt starts: `pages`, `countdown`, `now`, or `input` (on the first control held) | `input` |
| `examples` | `never`, or `first`: the environment plays each scenario's example before the first attempt at it (soccar-gym's `docs/scenarios.md`) | `never` |
| `staircase` | `true`: Kilobyte drives every car that `bots` does not name, at one skill, which goes a step up at each goal that blue scores and a step down at each goal that orange scores ([The staircase](#the-staircase)). Matches only, not scenarios | `false` |
| `show_outcome` | `true` or `false`: whether the frames say how an attempt or a match ended ("PASSED", "FAILED", who wins). The shared phases set `false`: the outcome screen after the episode says it | `true` |

The cars are named `blue1` (the participant's), `blue2`, `blue3`, `orange1`, `orange2` and `orange3`. For example, a 2v2 of two minutes, with a `chaser` teammate that leaves the ball to the participant, `beast` opponents, and the participant in a Dominus:

```json
{
  "curriculum": [
    {
      "__include": "../common/soccar-GMPD3-stick-nav.json",
      "env_kwargs": {
        "team_size": 2,
        "match_seconds": 120,
        "bots": {"orange1": "beast", "orange2": "beast"},
        "car_bodies": {"blue1": "dominus"}
      },
      "instructions": {"title": "Soccar: 2v2"}
    }
  ]
}
```

The phase's own fields are the curriculum's, as for every game ([the curriculum reference](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md)): `duration` (600 s, enough for a 5:00 match and its pauses), `n_episodes` (1 match), `fps` (60, the game's real speed), `controls` and `instructions`. A longer `match_seconds` needs a longer `duration`.

## Cars

Each car has one of Rocket League's six bodies: `octane`, `dominus`, `plank`, `breakout`, `hybrid` or `merc`. A body has its own hitbox and wheels, so it drives and hits the ball a little differently. A curriculum chooses bodies with the environment's `car_bodies`, by the car's name: `"env_kwargs": {"car_bodies": {"blue1": "dominus", "orange1": "merc"}}`. The participant's car is `blue1`. A car left out keeps its default. Blue's cars are an Octane (the participant's), a Breakout and a Hybrid. Orange's are a Dominus, a Plank and a Merc. The defaults are the same in every match, and the block's log names each car's body.

## Bots

A bot drives every car but the participant's. A curriculum names a car's bot with the environment's `bots`: `"env_kwargs": {"bots": {"orange1": "kilobyte?skill=5"}}`. A car left out gets `chaser`. The block's log names each car's bot.

- `kilobyte?skill=N` is [Kilobyte](https://github.com/SubparN0va/ByteBotpack) by SubparNova (MIT licence), a policy trained by self-play that plays 1v1, 2v2 and 3v3. It is the strongest of the three. Its skill goes from 1 to 21, which its author names by Rocket League's ranks from Bronze I to Grand Champion III, three skills a rank. 22, or `kilobyte` alone, is its full strength. A lower skill decides less often and strays further from its best action. soccar-gym runs it inside the match, with numpy, from its two weight files ([Installation](#installation)).
- `chaser` is soccar-gym's scripted bot. It goes for the ball when it is its team's nearest car, and waits behind the ball otherwise. It does not jump at the ball.
- `beast` is [Beast from the East](https://github.com/NicEastvillage/RLBot-Beast) by NicEastvillage, a bot of the RLBot community (MIT licence). It dodges into its shots, clears, saves, carries the ball and collects boost. In soccar-gym's ten test matches it beat `chaser` 46 goals to 10. It plays for itself, so it is an opponent more than a teammate.

The levels here play `kilobyte`, at one skill for every car of a match; in the staircase, the skill changes at each goal. The lessons and the drills play the bots that their scenarios name.

## Replay

A match, a lesson and a drill replay exactly from the seed and the actions, on the computer that played them. A match of the staircase replays from the level it began at too, which the log holds as the match's `initial_state`. The page an attempt opens on and the pages turned follow from the seed and the actions. Kilobyte's network is numpy's arithmetic, which another processor or another numpy may round otherwise: a match against it is not sure to replay on another computer. Its frames and its log, as played, are complete in every case. RocketSim steps an arena's cars in the order it holds them in memory, and a match with more than two cars depends on that order. soccar-gym makes each arena with one fixed order, and warns on the console when it finds none. Its tests find one on Linux, on macOS and on Windows.

## Buttons

The environment's action is MultiBinary(12), a controller's buttons. Its first four indices are 0 throttle, 1 reverse, 2 stick left and 3 stick right. Stick left and stick right steer on the ground and yaw in the air. The next four are 4 stick up (nose down), 5 stick down (nose up), 6 jump and 7 boost. The last four are 8 powerslide, 9 ball cam, 10 air roll left and 11 air roll right. In the air, powerslide makes stick left and stick right roll the car. A button press on ball cam switches between car cam and ball cam. Held buttons combine. Each stick button is the stick pushed all the way. `soccar.json` keeps Rocket League's PC keys W / S (throttle, reverse) and A / D (steer). It also keeps Q / E (air roll). In Rocket League, W / S also pitch the car. Here, a key holds only one button. Pitch therefore has keys of its own (UP / DOWN). Jump and boost, on the mouse in Rocket League, are on SPACE and X. Powerslide, on Left Shift in Rocket League, is on Z. Ball cam is on C. The shift, control and alt keys are the experimenter's here. `soccar-GMPD3-stick-nav.json` puts the game on the controls a GMPD3 has. RT is throttle, LT is reverse, and the stick steers and pitches. A is jump, X is boost, B is powerslide and Y is ball cam. Air roll left and right have no control. Rocket League also leaves them unbound on a controller. Each trigger and each side of the stick is a button, held from half its travel. For the stick, its controller's calibration sets where half its travel is ([Controllers and calibration](https://github.com/hyruuk/neuroimagym/blob/main/docs/rig/controllers.md)). The participant's car therefore steers and pitches all the way or not at all, as on the keyboard. Keep the keyboard phase's Controls text, the controller phase's controls image (`configs/images/controls/soccar/`) and each phase's `input_names` in sync with its `controls` by hand.

## Timing

Physics runs at 120 Hz. A step advances `ticks_per_step` (2) ticks. The game therefore plays at its real speed at 60 fps. A phase at another fps plays faster or slower. The run reports the speed on the console and in the manifest. On an Apple M4, a step takes 0.1 ms in 1v1 and 0.25 ms in 3v3. A 1024x576 frame takes about 3 ms.

## Logging

Per frame, the log holds the action and the reward. The reward is +1 for each blue goal and -1 for each orange one. The log also holds the environment's `sample_fields`. These are the match's phase, clock, overtime and score, and the goal scored during the step. They also include whether ball cam is on, and the ball. Each car's fields are under its name, from `blue1` (the participant's car) to `orange3`. They are its position, velocity, rotation, boost, ground and supersonic flags, and demolition. They also include the touches and demolitions of the step, the controls the car obeyed, and the controls its bot or the participant gave. In a lesson or a drill, the log also holds the scenario's name, the attempt's outcome and the mark that ended it, its seconds, the rings passed, the marks of the step, and whether the frame is an example's. The run stores every frame, about 48 KB each at 1024x576 (170 MB a minute). The block's `block_end` record carries the end state and the environment's provenance. The provenance holds the package versions, the collision meshes' SHA-256s and the number of cars per team. It also holds the tick rates, the OpenGL renderer, and the camera and controller settings. On a machine with the same provenance, a block replays bit for bit from `episode_seeds` and the actions.
