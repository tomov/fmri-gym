# COOM curricula

The `coom` backend's curricula: one per scenario of [COOM](https://github.com/TTomilin/COOM), the Doom continual-RL suite. These are COOM's own scenarios, not the stock ViZDoom ones, which the `vizdoom` backend plays. Each curriculum includes `common/coom.json` (audio on, EFX off, 300 s at 35 fps) and states its scenario, instructions and controls ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Installation

The backend needs TTomilin/COOM, the `external/coom` submodule, at its pinned commit (see [the installation page](https://github.com/hyruuk/neuroimagym/blob/main/docs/setup/install.md)); without it, the run stops at start-up. COOM's own Python package pins gymnasium 0.28.1, older than the version that every other backend here shares, so NeuroimaGym never installs or imports it. Instead, the `coom` extra (also in `dbp`) installs coom-gym (`gym/coom/`), which drives `vizdoom.DoomGame` directly on the checkout's scenario assets, `<repo>/COOM/env/scenarios/<scenario>/conf.cfg` and `<task>.wad`. `<repo>` is the checkout, or the one that the phase's `repo` names. Install it with `uv sync --extra coom`, together with every other extra you use. Then play a scenario:

```bash
uv run nigym play --subject sub-01 --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/coom/levels/pitfall.json
```

`env_kwargs.task` picks the WAD variant, which is `default` unless it names another. Every scenario ships `default`, all but parkour also ship `hard`, and run_and_gun also ships `blue`, `green`, `monsters`, `obstacles`, `red`, `resized` and `shadows`.

A COOM block logs each frame's raw ViZDoom `game_variables` (health, ammo, position, ...) as analysis variables, along with every object and label that coom-gym turns on. It logs the level's sector geometry once per episode, on its first frame. The savestate is the seed and the actions since (`ReplayState`), which the run restores by replay.

## Keys

COOM's action is Discrete(12), a table of turn x move x execute: 0=noop, 1=execute, 2=forward, 3=forward+execute, 4=turn right, 6=turn right+forward, 8=turn left and 10=turn left+forward. Any other combination is the sum of its parts (5=turn right+execute). Every scenario has exactly four buttons: TURN_LEFT, TURN_RIGHT, MOVE_FORWARD and its execute button. Every curriculum maps UP, LEFT, RIGHT and their combinations the same way, with "" (no key) as 0, while the scenario decides what the execute button is and which key carries it (table below). Keep each curriculum's Controls text in sync with its `controls` by hand.

## Audio

The sound requires OpenAL (Ubuntu: `sudo apt install libopenal1`). `common/coom.json` turns it on (`env_kwargs.audio_buffer_enabled`): native stereo PCM at 44100 Hz, one Doom tic per step. Keep fps at 35: with the sound on, the backend refuses any other rate and any turn-based block. `common/coom.json` also disables EFX reverb (`env_kwargs.audio_efx` false), because an older OpenAL crashes while setting it up. The rig file's `"has_audio": false` mutes playback but keeps the logged PCM. A terminal frame has no sound of its own, so the run logs it as silence, marked `audio_valid` false. Sounds still queued when an episode ends can be cut off. The logged onsets (`onset_time` in the block's `audio.h5`) are the DAC times that PortAudio reports, not the moments when the sound leaves the speakers. MIDI music also needs a working engine MIDI renderer. Check the engine's start-up log for it.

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
