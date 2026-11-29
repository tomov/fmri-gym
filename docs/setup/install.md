# Installation

This page installs NeuroimaGym from its repository, with the games and the tools a lab uses. At the end, `uv run nigym` lists the commands and the test suite plays a game on this machine.

## Install

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/), which manages the Python, the packages and the commands:

    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2. Install the [system libraries](#system-libraries) of your operating system.
3. Clone the repository with the game repositories it pins, and install:

    ```bash
    git clone --recursive https://github.com/hyruuk/neuroimagym
    cd neuroimagym
    uv sync --extra dbp --extra gui --extra triggers
    ```

4. Check that the command answers:

    ```bash
    uv run nigym
    ```

`uv sync` makes the virtual environment `.venv/` in the repository. It holds Python and every package at the version `uv.lock` pins. Then run every command of this documentation from the repository's root, as `uv run nigym …`. [Commands](../reference/cli.md) lists the options of each command.

That line installs three extras. The first brings a set of games one study uses (`dbp`). The second brings the window of `nigym rig` (`gui`). The third brings the trigger lines (`triggers`). Name the extras your machine needs instead, from [the table below](#extras).

## System libraries

### Linux

On Ubuntu:

```bash
sudo apt install libportaudio2 libopenal1 libsdl2-2.0-0 libxcb-cursor0 build-essential python3-dev
```

| package | why |
|---|---|
| `libportaudio2` | PortAudio, which a run's sound output loads; the Linux wheel of `sounddevice` does not bundle it |
| `libopenal1` | OpenAL: the sound of ViZDoom and COOM, and the SuperTuxKart engine |
| `libsdl2-2.0-0` | SDL2, which the SuperTuxKart engine loads |
| `libxcb-cursor0` | the Qt window of `nigym rig` |
| `build-essential`, `python3-dev` | a compiler and Python's headers: the Baba Is Auto engine (`baba_auto`, in `dbp`) is compiled at install |

A stock Ubuntu 22.04 desktop has none of them.

### macOS

```bash
xcode-select --install
brew install openal-soft
```

The Command Line Tools compile the Baba Is Auto engine. They also compile NLE, the engine of `minihack` and `nethack`, which has no macOS wheel. OpenAL Soft (from [Homebrew](https://brew.sh)) plays the sound of ViZDoom and COOM. Without it, a phase with their sound stops at start-up.

### Windows

The wheels bundle PortAudio and SDL, so there is no system library to install. What differs:

- NLE supports Linux and macOS only, so `minihack` and `nethack`, and `dbp` with them, do not install.
- `stable-retro` (`retro`) has no Windows wheel. SuperTuxKart (`stk`) has no game pack for Windows: `STK_ENV_BIN` can name a binary of your own.
- A session script runs in Git Bash. The session recording stamps each event when Windows hands it over ([The session recording](../sessions/recording.md)).
- The test suite runs on Linux in CI ([Tests and CI](../contributing/testing.md)). Nothing tests Windows.

TODO: an install on Windows was not tried for this page. The limits above are read from the packages' wheels and the operating systems they declare.

## Python

uv installs the version `.python-version` names: 3.12, the one CI plays. It downloads that version when the machine has none. `requires-python` in `pyproject.toml` allows 3.10 to 3.13. The `arc3` extra needs 3.12 or later. On an older interpreter, uv leaves it out and gives no warning.

## Extras

No extra is installed by default. A plain `uv sync` installs the engine-agnostic core. The core plays Gymnasium's own classic-control and toy-text games (the `gym` backend). Every other game, and each tool beyond a run, is an extra:

| extra | what it brings |
|---|---|
| `ale` | `ale-py`: Atari 2600 games, their ROMs included |
| `retro` | `stable-retro`: console games, whose ROMs you import ([Backends](../backends/index.md)) |
| `crafter` | `crafter-gym` (`gym/crafter/`), on a crafter build whose blocks replay exactly |
| `baba` | `baba-gym` (`gym/baba/`): Baba Is AI puzzles |
| `baba_auto` | `baba-auto-gym` (`gym/baba_auto/`), which compiles the Baba Is Auto engine from `external/baba_auto` |
| `vgdl` | `vgdl-gym` (`gym/vgdl/`), over the games in `external/vgdl` |
| `minihack` | MiniHack, NLE and `minihack-levels` (`gym/minihack/`) |
| `nethack` | NLE and `minihack-levels`: NetHack itself |
| `aigamestore` | `aigamestore-gym` (`gym/aigamestore/`): ten browser games, played in Chrome through Playwright |
| `arc3` | `arc3-gym` (`gym/arc3/`): ARC-AGI-3 games, Python 3.12 or later |
| `vizdoom` | ViZDoom and `vizdoom-gym` (`gym/vizdoom/`) |
| `coom` | `coom-gym` (`gym/coom/`), over the scenarios in `external/coom` |
| `rushhour` | `rushhour-gym`, which downloads its engine on first use |
| `stk` | `supertuxkart-gym`, which downloads the game on first use |
| `box2d` | Box2D, for the `gym` backend's Box2D games |
| `mujoco` | MuJoCo, for the `gym` backend (`MUJOCO_GL=egl` without a screen) |
| `shimmy` | old-`gym` environments, through `"legacy_gym": true` |
| `tilematch` | `tile-match-gym` |
| `triggers` | `pylsl`, `pyserial`, `pyparallel`, `hidapi`: the trigger lines ([Triggers and sync](../rig/triggers.md)) |
| `gui` | PySide6: the window of `nigym rig` |
| `dbp` | a set of games one study uses: `vizdoom`, `coom`, `aigamestore`, `crafter`, `rushhour`, `baba_auto`, `minihack`, `stk` |
| `all` | every extra above but `baba` |

Extras combine: `uv sync --extra dbp --extra vgdl --extra gui`.

### `uv sync` and `uv run`

- **`uv sync` installs exactly the extras it names**, and removes every other. Name all of them every time. Keep the line with the rig's notes ([Principles](../overview/principles.md)).
- **`uv run` removes nothing**: it adds what the lock file requires and leaves the extras where they are. So the extras survive every `uv run`, until the next `uv sync` that leaves them out.
- `uv sync` also installs the `dev` group (pytest, ruff, import-linter). `--no-dev` leaves it out.

Install with uv, not pip. Several packages come from the repository's folders: the environments under `gym/`, and `replay-state-gym`, which the core needs. They come through `[tool.uv.sources]` in `pyproject.toml`, which pip does not read. So `pip install -e .` does not resolve.

## External checkouts

Three backends read their game files from a checkout of the game's own repository. Each checkout is a git submodule pinned to a commit. So every session plays the same files:

| folder | its repository | read by |
|---|---|---|
| `external/vgdl` | [tomov/language_and_experience](https://github.com/tomov/language_and_experience) (`dbp` branch) | `vgdl`: game, level and sprite files |
| `external/coom` | [TTomilin/COOM](https://github.com/TTomilin/COOM) | `coom`: the scenarios' `conf.cfg` and `.wad` files |
| `external/baba_auto` | [utilForever/baba-is-auto](https://github.com/utilForever/baba-is-auto) | `baba_auto`: the engine's C++ sources, maps and sprites |

`git clone --recursive` fetches them. In a clone made without it, run `git submodule update --init` once. `git submodule status` shows the commit each is pinned to. A game phase's `"repo"` names another checkout for that block. When the `baba_auto` checkout changes, add `--reinstall-package baba-auto-gym` to your `uv sync` line. The compiled engine belongs to the checkout it was built from.

`external/arc3` is not a submodule. It holds the ARC-AGI-3 game files, fetched once with the network on (`uv run python -m arc3_gym <game>`). Git ignores it.

## Docker

The repository's `Dockerfile` builds an image of Ubuntu with Python 3.12 and the extras `dbp`, `nethack` and `vgdl`. The image also has Google Chrome for the browser games, and the SuperTuxKart game already downloaded. The build copies the repository, `external/` included. Check out the submodules first: the build stops when they are missing. From the repository's root:

```bash
docker build -t neuroimagym:latest .
./run_docker.sh --rig configs/examples/rigs/minimal.json --curriculum configs/curricula/vizdoom/levels/basic.json --subject sub-test --ses 1 --run 1 --dummy-trigger
```

`run_docker.sh` plays one run in the image. Its arguments are those of `nigym play`. It uses this machine's X display and PulseAudio server. It also uses the GPU (`/dev/dri`) and the sound devices (`/dev/snd`) when the machine has them. The run writes its folder in `./data`. The rig files and curricula are the image's, as they were when it was built. `NEUROIMAGYM_IMAGE` names another image. The workflow `.github/workflows/docker-build.yml` builds the image on every push to `main`. It then plays a run in the image. Last, it pushes the image to the GitHub Container Registry.

TODO: say whether the image pushed to the GitHub Container Registry is public, and under which name. A lab could then pull it instead of building it.

## Hardware

Use a dedicated computer that plays one game at a time. It needs a working graphical desktop, because every game draws in a window. These figures are for Ubuntu 22.04 on x86-64, at the 1024x768 window of the example rigs. The minimum is a starting point to test a candidate machine, not a certified one.

| | minimum | recommended |
|---|---|---|
| processor | dual-core x86-64 with SSE3 | quad-core |
| memory | 4 GB | 8 GB |
| storage | room for the games and the data | an SSD, sized for the data you keep |

Of the games with a curriculum, two need 3D graphics. SuperTuxKart needs OpenGL on a real display: the frame is the game's own rendering. AI GameStore game 3 needs WebGL. The others draw their frames in software. Sound needs an output the participant hears, set as the operating system's default output. Whether the display locks frames to its refresh is measured, not assumed. See [Timing](../data/timing.md) and [Measuring the rig](../rig/measure-the-rig.md).

## Outside the repository

| where | what | written by |
|---|---|---|
| `~/.config/neuroimagym/pads/` | the controllers' calibrations, one file per controller per measurement ([Controllers and calibration](../rig/controllers.md)) | `nigym gamepad`, the rig measurement |
| `~/.cache/rushhour-gym/` | the Rush Hour engine, one folder per release | `rushhour-gym`, on first use |
| `~/.cache/supertuxkart-gym/` | the SuperTuxKart game, one folder per release | `supertuxkart-gym`, on first use |
| Playwright's cache (`~/.cache/ms-playwright/` on Linux, `~/Library/Caches/ms-playwright/` on macOS) | Chromium, when installed with `uv run playwright install chromium` for a phase whose `"browser_channel"` is `null` | Playwright |

A machine without network needs these caches filled once while online, or copied from another machine. Inside the repository, git ignores the data root (`data/`, unless the rig file says otherwise). It also ignores each rig's `measured/` folder.

| variable | read by | what it does |
|---|---|---|
| `XDG_CONFIG_HOME` | neuroimagym | the folder `neuroimagym/pads/` is in (default `~/.config`) |
| `XDG_CACHE_HOME` | `rushhour-gym`, `supertuxkart-gym` | the folder their caches are in (default `~/.cache`) |
| `RUSHHOUR_ENV_BIN`, `STK_ENV_BIN` | `rushhour-gym`, `supertuxkart-gym` | a game binary of your own, instead of the one downloaded |
| `RUSHHOUR_ENV_OFFLINE`, `STK_ENV_OFFLINE` | `rushhour-gym`, `supertuxkart-gym` | forbid the download |
| `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY` | the agents ([Playing with a model](../agents/models.md)) | the API keys |
| `ALSA_CONFIG_PATH`, `ALSA_PLUGIN_DIR` | neuroimagym, on Linux | left as they are when set; unset, a run points ALSA at the system's configuration, so the desktop's output is found |
| `DISPLAY`, `WAYLAND_DISPLAY` | `nigym rig`, on Linux | whether there is a screen to show the form on |
| `SDL_VIDEODRIVER`, `SDL_AUDIODRIVER` | SDL | `dummy` plays without a window or a sound card, as the test suite does |
| `OPERATION_MODE` | the ARC-AGI-3 toolkit | leave it unset: `arc3` plays offline |
| `NUM_JOBS` | the `baba_auto` build | parallel compile jobs (default: one per processor) |
| `NEUROIMAGYM_IMAGE` | `run_docker.sh` | the image to run (default `neuroimagym:latest`) |

## Check the install

```bash
uv run pytest --backend gym
uv run python -m humans.outputs.display --fullscreen
```

The first plays the engine-free tests and the `gym` backend through the chain a session depends on. In that chain, the game is played, recorded, replayed bit for bit and run headless. `uv run pytest --backend <backend>` plays another backend. It fails with the fix in its message when this machine cannot play it ([Tests and CI](../contributing/testing.md)).

The second flips a window a few hundred times. It then prints its verdict: `LOCKED to the refresh`, or `NOT locked` with what to try. Give it `--monitor` with the rig's monitor.

Then play [your first run](../tutorial/first-run.md).

## When it fails

[Troubleshooting](../troubleshooting.md#installing) lists the messages of a missing system library, extra, checkout or browser, and their fixes.
