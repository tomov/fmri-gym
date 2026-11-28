# COOM curricula

The `coom` backend's curricula: one per scenario of [COOM](https://github.com/TTomilin/COOM), the Doom continual-RL suite (its own scenarios, not the stock ViZDoom ones, which the `vizdoom` backend plays). Each includes `common/coom.json` (audio on, EFX off, 300 s at 35 fps) and states its scenario, instructions and keys ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Setup

Needs TTomilin/COOM, the `external/coom` submodule, at its pinned commit (see [the installation page](https://github.com/hyruuk/neuroimagym/blob/main/docs/setup/install.md)); without it, the run stops at start-up. COOM's own Python package pins gymnasium 0.28.1, older than the one every other backend here shares, so it is never installed or imported. The `coom` extra (also in `dbp`) installs coom-gym (`gym/coom/`) instead, which drives `vizdoom.DoomGame` on the checkout's scenario assets directly: `<repo>/COOM/env/scenarios/<scenario>/conf.cfg` and `<task>.wad`, where `<repo>` is the checkout, or the one the phase's `repo` names. Install it with `uv sync --extra coom`, together with every other extra you use, and play a scenario:

```bash
uv run neuroimagym play --subject sub-01 --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/coom/levels/pitfall.json
```

`env_kwargs.task` picks the WAD variant, `default` unless it names another: every scenario ships `default`, all but parkour also `hard`, and run_and_gun also `blue`, `green`, `monsters`, `obstacles`, `red`, `resized` and `shadows`.

A COOM block logs each frame's raw ViZDoom `game_variables` (health, ammo, position, ...) as analysis variables, with every object and label coom-gym turns on, and the level's sector geometry once per episode, on its first frame. The savestate is the seed and the actions since (`ReplayState`), restored by replay.

## Keys

COOM's action is Discrete(12), a table of turn x move x execute: 0=noop, 1=execute, 2=forward, 3=forward+execute, 4=turn right, 6=turn right+forward, 8=turn left, 10=turn left+forward, and any other combination is the sum of its parts (5=turn right+execute). Every scenario has exactly these four buttons: TURN_LEFT, TURN_RIGHT, MOVE_FORWARD and its execute button. Every curriculum maps UP, LEFT, RIGHT and their combinations the same way, with "" (no key) as 0; the scenario decides what the execute button is, and which key carries it (table below). Keep each curriculum's Controls text in sync with its `controls` by hand.

## Audio

Requires OpenAL (Ubuntu: `sudo apt install libopenal1`). `common/coom.json` turns the sound on (`env_kwargs.audio_buffer_enabled`): native stereo PCM at 44100 Hz, one Doom tic per step, so keep fps at 35 (with the sound on, the backend refuses any other rate, or a turn-based block). EFX reverb is disabled (`env_kwargs.audio_efx` false), since an older OpenAL crashes while setting it up. The rig file's `"has_audio": false` mutes playback but keeps the logged PCM. A terminal frame has no sound of its own: it is logged as silence, marked `audio_valid` false. Sounds still queued when an episode ends can be cut off. The logged onsets (`onset_time` in the block's `audio.h5`) are the DAC times PortAudio reports, not when the sound leaves the speakers. MIDI music also needs a working engine MIDI renderer; check the engine's start-up log.

## Curricula

| file | scenario | execute button, key |
|---|---|---|
| `arms_dealer.json` | Arms Dealer | SPEED, SPACE |
| `chainsaw.json` | Chainsaw | ATTACK, SPACE |
| `floor_is_lava.json` | Floor is Lava | SPEED, SPACE |
| `health_gathering.json` | Health Gathering | SPEED, SPACE |
| `hide_and_seek.json` | Hide and Seek | SPEED, SPACE |
| `parkour.json` | Parkour | JUMP, SPACE |
| `pitfall.json` | Pitfall | JUMP, SPACE |
| `raise_the_roof.json` | Raise the Roof | USE, SPACE |
| `run_and_gun.json` | Run and Gun | ATTACK, SPACE |
| `all.json` (in `coom/`) | the nine in a row, as above | |
