# COOM curricula

The `coom` backend's curricula: one per scenario of [COOM](https://github.com/TTomilin/COOM), the Doom continual-RL suite. These are COOM's own scenarios, not the stock ViZDoom ones. The `vizdoom` backend plays the stock ones. Each curriculum includes `common/coom.json` (audio on, EFX off, 300 s at 35 fps). It states its scenario, instructions and controls ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Installation

The backend needs TTomilin/COOM, the `external/coom` submodule, at its pinned commit (see [the installation page](https://github.com/hyruuk/neuroimagym/blob/main/docs/setup/install.md)). Without it, the run stops at start-up. COOM's own Python package pins gymnasium 0.28.1. That version is older than the one that every other backend here shares. For this reason, NeuroimaGym never installs or imports that package. The `coom` extra (also in `dbp`) installs coom-gym (`gym/coom/`) instead. This package drives `vizdoom.DoomGame` directly on the checkout's scenario assets. These are `<repo>/COOM/env/scenarios/<scenario>/conf.cfg` and `<task>.wad`. Here `<repo>` is the checkout, or the one that the phase's `repo` names. Install it with `uv sync --extra coom`, together with every other extra you use. Then play a scenario:

```bash
uv run nigym play --subject sub-01 --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/coom/levels/pitfall.json
```

`env_kwargs.task` picks the WAD variant. The variant is `default` unless `env_kwargs.task` names another. Every scenario ships `default`, and all but parkour also ship `hard`. The run_and_gun scenario also ships `blue`, `green`, `monsters`, `obstacles`, `red`, `resized` and `shadows`.

A COOM block logs each frame's raw ViZDoom `game_variables` (health, ammo, position, ...) as analysis variables. It also logs every object and label that coom-gym turns on. It logs the level's sector geometry once per episode, on its first frame. The savestate is the seed and the actions since (`ReplayState`). The run restores it by replay.

## Keys

COOM's action is Discrete(12), a table of turn x move x execute. The indices are 0=noop, 1=execute, 2=forward, 3=forward+execute, 4=turn right, 6=turn right+forward, 8=turn left and 10=turn left+forward. Any other combination is the sum of its parts (5=turn right+execute). Every scenario has exactly these four buttons: TURN_LEFT, TURN_RIGHT, MOVE_FORWARD and its execute button. Every curriculum maps UP, LEFT, RIGHT and their combinations the same way, with "" (no key) as 0. The scenario decides the execute button and the key that carries it (table below). Keep each curriculum's Controls text in sync with its `controls` by hand.

## Audio

The sound requires OpenAL (Ubuntu: `sudo apt install libopenal1`). `common/coom.json` turns the sound on (`env_kwargs.audio_buffer_enabled`). The sound is native stereo PCM at 44100 Hz, one Doom tic per step. Keep fps at 35. With the sound on, the backend refuses any other rate and any turn-based block. `common/coom.json` disables EFX reverb (`env_kwargs.audio_efx` false). An older OpenAL crashes when it sets up the reverb. The rig file's `"has_audio": false` mutes playback but keeps the logged PCM. A terminal frame has no sound of its own. The run logs it as silence, marked `audio_valid` false. The end of an episode can cut off sounds still in the queue. The logged onsets (`onset_time` in the block's `audio.h5`) are the DAC times that PortAudio reports. They are not the times when the sound leaves the speakers. MIDI music also needs a working engine MIDI renderer. Check the engine's start-up log for it.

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
