# SuperTuxKart curricula

The `stk` backend's curricula: one per race track, each including `common/stk.json` (3 laps, 4 karts, difficulty 1, 640x360, `frame_skip` 2 at 60 fps, seed 1, 300 s, the instructions) and naming its `track` and title ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)). Each track also comes in a `*-GMPD3-stick-nav` version, which includes `common/stk-GMPD3-stick-nav.json` instead: the same race played on a Current Designs GMPD3 ([The rig file](https://github.com/hyruuk/neuroimagym/blob/main/docs/rig/rig-file.md)), steering and accelerating on the left stick; it plays on a rig whose `"inputs"` list the GMPD3 or an Xbox controller. Each also comes in a `*-GMPD3-stick-nav-analog` version (`common/stk-GMPD3-stick-nav-analog.json`), on the same controllers: the stick steers and accelerates as far as it is pushed, not all or nothing.

## Setup

The `stk` extra (also in `dbp`) installs [supertuxkart-gym](https://pypi.org/project/supertuxkart-gym/): the current SuperTuxKart with a gym server built in (`--gym`), and `stk_gym`, the Python client that drives it (the backend is `stk`, the client package `stk_gym`). Install it with `uv sync --extra stk`, together with every other extra you use (without uv, `pip install supertuxkart-gym`), and race a track:

```bash
uv run neuroimagym play --subject sub-01 --dummy-trigger --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/stk/levels/hacienda.json
```

The package brings the game itself, downloaded on the first run, and upgrading supertuxkart-gym upgrades the game. On Linux the game needs OpenAL and SDL2 from the system (`libopenal1`, `libsdl2-2.0-0`, in the `apt` line of [the installation page](https://github.com/hyruuk/neuroimagym/blob/main/docs/setup/install.md)). It needs a real OpenGL display, and does not work under `SDL_VIDEODRIVER=dummy` or with `--render-driver=vulkan`: the adapter drives `stk_gym.StkEnv` with `render_mode="rgb_array"`, so the game renders into a window that is created hidden, and every frame is read back and shown here. The participant and a model are in front of the same env object, and the adapter is a keymap and the fields to log. The package's PyPI page has the platforms it supports, its settings and its measured cost.

**The `*-GMPD3-stick-nav-analog` curricula need a supertuxkart-gym that is not released yet**, the one in [chrplr/stk-code#6](https://github.com/chrplr/stk-code/pull/6), whose `continuous_full` has fire and rescue (Box(7)). The released 0.1.5 has Box(5), and refuses these curricula when the env is built: their `""` action has 7 values. Until a release has it, install the package from that branch over the released one; the game itself is unchanged, so the engine 0.1.5 fetched into `~/.cache/supertuxkart-gym` serves it. On a Mac or on Linux, from the neuroimagym checkout:

```bash
uv sync --extra stk                       # and every other extra you use: the released 0.1.5, and its engine on first use
git clone --filter=blob:none --no-checkout --branch gym-continuous-full-fire-rescue \
    https://github.com/tomov/stk-code.git ../stk-code-gym
git -C ../stk-code-gym sparse-checkout set python && git -C ../stk-code-gym checkout
uv pip install --no-deps --reinstall ../stk-code-gym/python
uv run --no-sync python -c "import stk_gym.actions as a; print(a.space_for('continuous_full'))"   # (7,)
```

Two traps. The install must not be editable (`-e`): an editable `stk_gym` finds the checkout around it and asks for an engine built there, not the one in the cache. And every `uv sync`, and every `uv run` without `--no-sync`, puts the released 0.1.5 back: run with `uv run --no-sync`, and after a sync rerun the `uv pip install` line. The other STK curricula play on either version.

## Tracks

There is one curriculum per race track the package ships. Its other track names (abyss, mines, zengarden, ... and the battle arenas and soccer fields) have no geometry, and naming one kills the game process. The track is fixed for the life of a process (`reset(options={"track": ...})` is refused by name), so a curriculum races several by using one game phase per track.

## Keys

Every phase states its `action_mode`, which the adapter hands to the env; `stk.json` and `stk-GMPD3-stick-nav.json` play `"keys"`. With it, the env's action is MultiBinary(8) over SuperTuxKart's keys: 0=left, 1=right, 2=up (accelerate), 3=down (brake / reverse), 4=nitro, 5=skid, 6=fire, 7=rescue. Held keys combine, and the game's own player controller turns them into controls, so steering ramps and skids latch as they do for a keyboard. `stk.json` maps them to the rig's ten keys (arrows, X nitro, C skid, SPACE fire, Z rescue), and `stk-GMPD3-stick-nav.json` to a controller's stick (up accelerates, down brakes), RT fire, LT skid, A nitro and B rescue; in both controller versions, Y shows the controls image for as long as it is held; keep each shared phase's Controls text in sync by hand.

`stk-GMPD3-stick-nav-analog.json` sets `"action_mode": "continuous_full"`: the action is Box(7) of the kart's controls, 0=steer (-1 left .. 1 right), 1=accelerate (0..1), 2=brake, 3=nitro, 4=skid, 5=fire, 6=rescue (each on above 0.5), which the env sets directly, past the game's player controller (no steering ramp). The stick's x axis is the steering, its up side the throttle and its down side the brake (past half its travel), LT skid, A nitro, RT fire and B rescue.

## Timing

The game is lock-stepped: one step per frame, `frame_skip` physics ticks (120 Hz) per step, so fps must equal 120 / `frame_skip`; the adapter refuses otherwise. Measured: 2.5 ms per step at 640x360 with four karts on an Intel Arc laptop.

## Logging

Per frame: the action (the 8-vector; the 7 controls in `*-GMPD3-stick-nav-analog`), the reward (progress, in metres), and every `SAMPLE_FIELDS` column of stk_gym: tick/time/phase, speed, x/y/z, heading, distance_down_track, distance_to_center, on_road/on_ground/wrong_way, rank, finished_laps, powerup, nitro_energy, progress_m, and ctrl_* (the controls the kart applied). Frames are shown, not stored. A restarted race is not bit-identical to a fresh launch (`stk_gym`'s README measures the drift), so the adapter relaunches the game for every episode, about half a second of track loading between races. A block replays from `episode_seeds` + actions with the same track, karts, seed and supertuxkart-gym version: step a fresh `stk_gym.StkEnv` through the logged actions.

## Curricula

| file | track | lap |
|---|---|---|
| `cornfield_crossing.json` | Cornfield Crossing | 1264 m |
| `hacienda.json` | Hacienda | 1166 m |
| `lighthouse.json` | Around the Lighthouse | 880 m |
| `scotland.json` | Nessie's Pond | 1329 m |
| `snowmountain.json` | Northern Resort | 1147 m |
| `<track>-GMPD3-stick-nav.json` | the same track, on a controller | |
| `<track>-GMPD3-stick-nav-analog.json` | the same track, on a controller's analog stick | |
