# SuperTuxKart curricula

The `stk` backend's curricula: one per race track. Each includes `common/stk.json` and names its `track` and title ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)). `common/stk.json` sets 3 laps, 4 karts, difficulty 1, 640x360 and `frame_skip` 2 at 60 fps. It also sets seed 1, 300 s and the instructions. Each track also comes in a `*-GMPD3-stick-nav` version. That version includes `common/stk-GMPD3-stick-nav.json` instead. It is the same race, played on a Current Designs GMPD3 ([The rig file](https://github.com/hyruuk/neuroimagym/blob/main/docs/rig/rig-file.md)). The left stick steers and accelerates. It plays on a rig whose `"inputs"` list the GMPD3 or an Xbox controller. Each track also comes in a `*-GMPD3-stick-nav-analog` version (`common/stk-GMPD3-stick-nav-analog.json`), on the same controllers. In it, how far the stick is pushed sets how much the kart steers and accelerates.

## Installation

The `stk` extra (also in `dbp`) installs [supertuxkart-gym](https://pypi.org/project/supertuxkart-gym/). It has the current SuperTuxKart with a gym server built in (`--gym`). It also has `stk_gym`, the Python client that drives the game. The backend is `stk`, and the client package is `stk_gym`. Install it with `uv sync --extra stk`, together with every other extra you use (without uv, `pip install supertuxkart-gym`). Then race a track:

```bash
uv run nigym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/stk/levels/hacienda.json
```

The package brings the game itself, downloaded on the first run. Upgrading supertuxkart-gym upgrades the game. On Linux, the game needs OpenAL and SDL2 from the operating system (`libopenal1`, `libsdl2-2.0-0`). They are in the `apt` line of [the installation page](https://github.com/hyruuk/neuroimagym/blob/main/docs/setup/install.md). It needs a real OpenGL display. It does not work under `SDL_VIDEODRIVER=dummy` or with `--render-driver=vulkan`. The adapter drives `stk_gym.StkEnv` with `render_mode="rgb_array"`. The game therefore renders into a window that is created hidden. Every frame is read back and shown here. The participant and an agent are in front of the same environment object. The adapter is a keymap and the fields to log. The package's PyPI page has the platforms it supports, its settings and its measured cost.

**The `*-GMPD3-stick-nav-analog` curricula need a supertuxkart-gym that is not released yet.** It is the one in [chrplr/stk-code#6](https://github.com/chrplr/stk-code/pull/6), whose `continuous_full` has fire and rescue (Box(7)). The released 0.1.5 has Box(5). It refuses these curricula when the environment is built, because their `""` action has 7 values. Install the package from that branch over the released one, until a release has it. The game itself is unchanged. The engine 0.1.5 fetched into `~/.cache/supertuxkart-gym` therefore serves it. On a Mac or on Linux, from the neuroimagym checkout:

```bash
uv sync --extra stk                       # and every other extra you use: the released 0.1.5, and its engine on first use
git clone --filter=blob:none --no-checkout --branch gym-continuous-full-fire-rescue \
    https://github.com/tomov/stk-code.git ../stk-code-gym
git -C ../stk-code-gym sparse-checkout set python && git -C ../stk-code-gym checkout
uv pip install --no-deps --reinstall ../stk-code-gym/python
uv run --no-sync python -c "import stk_gym.actions as a; print(a.space_for('continuous_full'))"   # (7,)
```

Two traps. Do not make the install editable (`-e`). An editable `stk_gym` finds the checkout around it. It then asks for an engine built there, not the one in the cache. Every `uv sync`, and every `uv run` without `--no-sync`, puts the released 0.1.5 back. Run with `uv run --no-sync`. Rerun the `uv pip install` line after a sync. The other STK curricula play on either version.

## Tracks

There is one curriculum per race track the package ships. Its other track names (abyss, mines, zengarden, ... and the battle arenas and soccer fields) have no geometry. Naming one kills the game process. The track is fixed for the life of a process (`reset(options={"track": ...})` is refused by name). A curriculum therefore races several tracks by using one game phase per track.

## Keys

Every phase states its `action_mode`, which the adapter hands to the environment. `stk.json` and `stk-GMPD3-stick-nav.json` play `"keys"`. With it, the environment's action is MultiBinary(8) over SuperTuxKart's keys. Its indices are 0=left, 1=right, 2=up (accelerate), 3=down (brake / reverse), 4=nitro, 5=skid, 6=fire, 7=rescue. Held controls combine. The game's own player controller turns SuperTuxKart's keys into the kart's controls. Steering therefore ramps and skids latch, as they do for a keyboard. `stk.json` maps these indices to the rig's ten keys (arrows, X nitro, C skid, SPACE fire, Z rescue). `stk-GMPD3-stick-nav.json` maps them to a controller's stick (up accelerates, down brakes). It maps the rest to RT fire, LT skid, A nitro and B rescue. In both controller versions, Y shows the controls image for as long as it is held. Keep each shared phase's Controls text in sync by hand.

`stk-GMPD3-stick-nav-analog.json` sets `"action_mode": "continuous_full"`. With it, the action is Box(7) of the kart's controls. Its indices are 0=steer (-1 left .. 1 right) and 1=accelerate (0..1). The others are 2=brake, 3=nitro, 4=skid, 5=fire, 6=rescue (each on above 0.5). The environment sets them directly, past the game's player controller (no steering ramp). The stick's x axis is the steering. Its up side is the throttle. Its down side is the brake (past half its travel). LT is skid, A is nitro, RT is fire and B is rescue.

## Timing

The game is lock-stepped: one step per frame, `frame_skip` physics ticks (120 Hz) per step. The fps must therefore equal 120 / `frame_skip`. The adapter refuses any other value. Measured: 2.5 ms per step at 640x360 with four karts on an Intel Arc laptop.

## Logging

Per frame, the log holds the action (the 8-vector; the 7 controls in `*-GMPD3-stick-nav-analog`). It also holds the reward (progress, in metres) and every `SAMPLE_FIELDS` column of stk_gym. These columns are tick/time/phase, speed, x/y/z, heading, distance_down_track, distance_to_center and on_road/on_ground/wrong_way. The rest are rank, finished_laps, powerup, nitro_energy, progress_m and ctrl_* (the controls the kart applied). Frames are shown, not stored. A restarted race is not bit-identical to a fresh launch (`stk_gym`'s README measures the drift). The adapter therefore relaunches the game for every episode. This costs about half a second of track loading between races. A block replays from `episode_seeds` + actions with the same track, karts, seed and supertuxkart-gym version. Step a fresh `stk_gym.StkEnv` through the logged actions to replay it.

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
