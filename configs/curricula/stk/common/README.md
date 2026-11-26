# SuperTuxKart curricula

The `stk` backend has one curriculum per race track. Each includes `common/stk.json` and names its `track` and title ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)). `common/stk.json` sets 3 laps, 4 karts, difficulty 1, 640x360, `frame_skip` 2 at 60 fps, seed 1, 300 s and the instructions.

Each track also comes in a `*-GMPD3-stick-nav` version, which includes `common/stk-GMPD3-stick-nav.json` instead: the same race played on a Current Designs GMPD3 ([The rig file](https://github.com/hyruuk/neuroimagym/blob/main/docs/rig/rig-file.md)), steering on the left stick and accelerating with RT. It plays on a rig whose `"inputs"` list the GMPD3 or an Xbox controller. A third version of each track, `*-GMPD3-stick-nav-analog` (`common/stk-GMPD3-stick-nav-analog.json`), plays on the same controllers; in it, how far the stick and RT are pushed sets how much the kart steers and accelerates.

## Installation

The `stk` extra (also in `dbp`) installs [supertuxkart-gym](https://pypi.org/project/supertuxkart-gym/): the current SuperTuxKart with a gym server built in (`--gym`), and `stk_gym`, the Python client that drives the game. The backend is `stk`, the client package `stk_gym`. Install it with `uv sync --extra stk`, together with every other extra you use (without uv, `pip install supertuxkart-gym`). Then race a track:

```bash
uv run nigym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/stk/levels/hacienda.json
```

The package brings the game itself, downloaded on the first run, so upgrading supertuxkart-gym upgrades the game. On Linux, the game needs OpenAL and SDL2 from the operating system (`libopenal1`, `libsdl2-2.0-0`, in the `apt` line of [the installation page](https://github.com/hyruuk/neuroimagym/blob/main/docs/setup/install.md)). It also needs a real OpenGL display, and does not work under `SDL_VIDEODRIVER=dummy` or with `--render-driver=vulkan`. The adapter drives `stk_gym.StkEnv` with `render_mode="rgb_array"`, so the game renders into a window that is created hidden, and every frame is read back and shown here. The participant and an agent are in front of the same environment object, and the adapter is a keymap and the fields to log. The package's PyPI page has the platforms it supports, its settings and its measured cost.

**The `*-GMPD3-stick-nav-analog` curricula need a supertuxkart-gym that is not released yet**, the one in [chrplr/stk-code#6](https://github.com/chrplr/stk-code/pull/6), whose `continuous_full` has fire and rescue (Box(7)). The released 0.1.5 has Box(5), and refuses these curricula when the environment is built, because their `""` action has 7 values. Until a release has it, install the package from that branch over the released one. The game itself is unchanged, so the engine that 0.1.5 fetched into `~/.cache/supertuxkart-gym` serves it. On a Mac or on Linux, from the NeuroimaGym checkout:

```bash
uv sync --extra stk                       # and every other extra you use: the released 0.1.5, and its engine on first use
git clone --filter=blob:none --no-checkout --branch gym-continuous-full-fire-rescue \
    https://github.com/tomov/stk-code.git ../stk-code-gym
git -C ../stk-code-gym sparse-checkout set python && git -C ../stk-code-gym checkout
uv pip install --no-deps --reinstall ../stk-code-gym/python
uv run --no-sync python -c "import stk_gym.actions as a; print(a.space_for('continuous_full'))"   # (7,)
```

Two traps. First, do not make the install editable (`-e`). An editable `stk_gym` finds the checkout around it and asks for an engine built there, not the one in the cache. Second, every `uv sync`, and every `uv run` without `--no-sync`, puts the released 0.1.5 back. Run with `uv run --no-sync`. Rerun the `uv pip install` line after a sync. The other STK curricula play on either version.

## Tracks

Every race track the package ships has a curriculum here. The package's other track names (abyss, mines, zengarden, ... and the battle arenas and soccer fields) have no geometry, and naming one kills the game process. The track is fixed for the life of a process (`reset(options={"track": ...})` is refused by name), so a curriculum races several tracks with one game phase per track.

## Keys

Every phase states its `action_mode`, which the adapter hands to the environment. `stk.json` and `stk-GMPD3-stick-nav.json` play `"keys"`, in which the environment's action is MultiBinary(8) over SuperTuxKart's keys: 0=left, 1=right, 2=up (accelerate), 3=down (brake / reverse), 4=nitro, 5=skid, 6=fire, 7=rescue. Held controls combine, and the game's own player controller turns SuperTuxKart's keys into the kart's controls, so steering ramps and skids latch as they do for a keyboard. `stk.json` maps the indices to eight keyboard keys (arrows, X nitro, C skid, SPACE fire, Z rescue). `stk-GMPD3-stick-nav.json` maps them to a controller: the stick's x axis steers, RT accelerates, A is nitro, B skid, X fire and Y rescue. Brake has no control. In both controller versions, LT shows the controls image for as long as it is held. Keep each shared phase's Controls text in sync by hand.

`stk-GMPD3-stick-nav-analog.json` sets `"action_mode": "continuous_full"`, in which the action is Box(7) of the kart's controls: 0=steer (-1 left .. 1 right), 1=accelerate (0..1), and 2=brake, 3=nitro, 4=skid, 5=fire, 6=rescue, each on above 0.5. The environment sets them directly, past the game's player controller, so there is no steering ramp. The stick's x axis steers, and RT is the throttle, as far as it is pressed. A is nitro, B skid, X fire and Y rescue. Brake has no control.

## Timing

The game is lock-stepped, with one step per frame and `frame_skip` physics ticks (120 Hz) per step, so the fps must equal 120 / `frame_skip`; the adapter refuses any other value. A step takes 2.5 ms at 640x360 with four karts, measured on an Intel Arc laptop.

## Logging

Per frame, the log holds the action (the 8-vector, or the 7 controls in `*-GMPD3-stick-nav-analog`), the reward (progress, in metres) and every `SAMPLE_FIELDS` column of stk_gym. Those columns are tick/time/phase, speed, x/y/z, heading, distance_down_track, distance_to_center, on_road/on_ground/wrong_way, rank, finished_laps, powerup, nitro_energy, progress_m and ctrl_* (the controls the kart applied). Frames are shown, not stored. A restarted race is not bit-identical to a fresh launch (`stk_gym`'s README measures the drift), so the adapter relaunches the game for every episode. That costs about half a second of track loading between races. A block replays from `episode_seeds` + actions with the same track, karts, seed and supertuxkart-gym version. To replay one, step a fresh `stk_gym.StkEnv` through the logged actions.

## Curricula

| file | track | lap |
|---|---|---|
| `cornfield_crossing.json` | Cornfield Crossing | 1264 m |
| `hacienda.json` | Hacienda | 1166 m |
| `lighthouse.json` | Around the Lighthouse | 880 m |
| `scotland.json` | Nessie's Pond | 1329 m |
| `snowmountain.json` | Northern Resort | 1147 m |
| `<track>-GMPD3-stick-nav.json` | the same track, on a controller | |
| `<track>-GMPD3-stick-nav-analog.json` | the same track, on a controller's analogue stick | |
