# stable-retro curricula

`airstriker.json` plays Airstriker, and `airstriker-GMPD3-stick-nav.json` plays it on a controller (left stick moves, RT fires), with its instructions and controls image in `common/`, both at the Genesis's own frame rate, the game's real speed; Airstriker is the one game whose ROM ships with stable-retro, and the one the test suite plays the backend with (`levels/airstriker.json`). Any other needs its ROM imported and an integration in stable-retro, as below.

**Setup.** The `retro` extra installs stable-retro: `uv sync --extra retro`, together with every other extra you use. stable-retro exposes a game only once it has an integration and the game's ROM is imported. A ROM is matched by its SHA-1 checksum and copied into a data directory inside the installed `stable_retro` package, which is where it must live: there is no ROM folder in this repo, and a ROM must never be committed. `uv run python -m stable_retro.import /path/to/dir_of_roms/` scans the folder, checksums each ROM, and installs each one that matches a known integration as `…/site-packages/stable_retro/data/stable/<Game>/rom.<ext>`.

**Games without an integration.** A game stable-retro has no integration for, such as the homebrew titles on the DBP list (Tobu Tobu Girl DX, Nomolos, Anguna), needs one made before its ROM can run. `add_game.py` in [tomov/stable-retro-examples](https://github.com/tomov/stable-retro-examples/blob/main/add_game.py) makes it: given a ROM and a `--name`, it picks the platform from the extension (`.gb`→GameBoy, `.gbc`→GbColor, `.nes`→Nes, `.md`→Genesis, `.sfc`→Snes, …), copies the ROM into the package's data directory, writes a minimal `data.json` and `metadata.json` so the env can be created, and prints the `<Name>-<Platform>` id to use. Run it with `uv run python` from the neuroimagym checkout, so that it writes into the package the runs import.

**A curriculum of your own.** Once its ROM is imported, a game phase names the game by its env id and plays like any other backend's; `state_stride` keeps a savestate every 15th frame, since a Genesis state is about 1 MB:

```jsonc
{"type": "game", "backend": "retro", "game": "SonicTheHedgehog-Genesis-v0",
 "controls": {"LEFT": 6, "RIGHT": 7, "DOWN": 5, "X": 0},
 "mode": "duration", "duration": 30.0, "fps": 59.92274340431231, "state_stride": 15}
```

**Keys.** This Genesis core's buttons are 0 = B, 1 = A, 2 = MODE, 3 = START, 4 = UP, 5 = DOWN, 6 = LEFT, 7 = RIGHT, 8 = C, 9 = Y, 10 = X, 11 = Z, and `controls` values are those indices (held keys combine). Airstriker moves on the D-pad and fires with B, so the map is the arrows plus X (keyboard) to B (console). The controls the participant sees are the instructions' text (in `levels/airstriker.json`, a plain message phase), kept in sync with `controls` by hand.

**Sound and fps.** The sound plays a constant delay after each frame's flip; the rig file's `"has_audio": false` mutes it. `fps` is this Genesis core's native rate: the session stops a block whose sound per step does not match 1/fps.
