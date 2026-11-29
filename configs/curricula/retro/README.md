# stable-retro curricula

`airstriker.json` plays Airstriker. `airstriker-GMPD3-stick-nav.json` plays it on a controller (left stick moves, RT fires). Its instructions and controls image are in `common/`. Both curricula play at the Genesis's own frame rate, the game's real speed. Airstriker is the one game whose ROM ships with stable-retro. It is also the game that the test suite plays the backend with (`levels/airstriker.json`). Any other game needs an imported ROM and an integration in stable-retro, as below.

**Installation.** The `retro` extra installs stable-retro. Install it with `uv sync --extra retro`, together with every other extra you use. The stable-retro package exposes a game only when the game has an integration and an imported ROM. The import matches a ROM by its SHA-1 checksum. It copies the ROM into a data directory inside the installed `stable_retro` package. A ROM must live there. This repository has no ROM folder. Never commit a ROM. `uv run python -m stable_retro.import /path/to/dir_of_roms/` scans the folder and checksums each ROM. It installs each ROM that matches a known integration as `…/site-packages/stable_retro/data/stable/<Game>/rom.<ext>`.

**Games without an integration.** A game without a stable-retro integration needs one before its ROM can run. Examples are the homebrew titles on the DBP list (Tobu Tobu Girl DX, Nomolos, Anguna). `add_game.py` in [tomov/stable-retro-examples](https://github.com/tomov/stable-retro-examples/blob/main/add_game.py) makes the integration. It takes a ROM and a `--name`. It picks the platform from the extension (`.gb`→GameBoy, `.gbc`→GbColor, `.nes`→Nes, `.md`→Genesis, `.sfc`→Snes, …). It copies the ROM into the package's data directory. It writes a minimal `data.json` and `metadata.json`, so that stable-retro can create the environment. It prints the `<Name>-<Platform>` id to use. Run it with `uv run python` from the neuroimagym checkout. This way, it writes into the package that the runs import.

**A curriculum of your own.** After you import its ROM, a game phase names the game by its environment id. The phase then plays like any other backend's game phase. `state_stride` keeps a savestate every 15th frame, because a Genesis state is about 1 MB:

```jsonc
{"type": "game", "backend": "retro", "game": "SonicTheHedgehog-Genesis-v0",
 "controls": {"LEFT": 6, "RIGHT": 7, "DOWN": 5, "X": 0},
 "mode": "duration", "duration": 30.0, "fps": 59.92274340431231, "state_stride": 15}
```

**Keys.** This Genesis core's buttons are 0=B, 1=A, 2=MODE, 3=START, 4=UP, 5=DOWN, 6=LEFT, 7=RIGHT, 8=C, 9=Y, 10=X, 11=Z. The `controls` values are those indices. Held controls combine. Airstriker moves on the D-pad and fires with B. The keyboard curriculum maps the arrows to the D-pad and the X key to B. The participant sees the controls in the instructions' text (in `levels/airstriker.json`, a plain message phase). Keep this text in sync with `controls` by hand.

**Sound and fps.** The sound plays a constant delay after each frame's flip. The rig file's `"has_audio": false` mutes it. `fps` is this Genesis core's native rate. The run stops a block whose sound per step does not match 1/fps.
