# Installation

NeuroimaGym runs through uv from a clone of its repository, and every game or tool beyond its core is an extra you choose at install.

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

`uv sync` makes the virtual environment `.venv/` in the repository, with Python and every package at the version `uv.lock` pins. Run every command of this documentation from the repository's root, as `uv run nigym …`. [Commands](../reference/cli.md) lists the options of each command.

The three extras of that line are a set of games one study uses (`dbp`), the window of `nigym rig` (`gui`), and the trigger lines (`triggers`). Name the extras your machine needs instead, from [the table below](#extras).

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

The Command Line Tools compile the Baba Is Auto engine and NLE, the engine of `minihack` and `nethack`, which has no macOS wheel. OpenAL Soft (from [Homebrew](https://brew.sh)) plays the sound of ViZDoom and COOM; without it, a phase with their sound stops at start-up.

### Windows

The wheels bundle PortAudio and SDL, so there is no system library to install. What differs:

- NLE supports Linux and macOS only, so `minihack` and `nethack`, and `dbp` with them, do not install.
- `stable-retro` (`retro`) has no Windows wheel, and SuperTuxKart (`stk`) has no game pack for Windows, though `STK_ENV_BIN` can name a binary of your own.
- A session script runs in Git Bash, and the session recording stamps each event when Windows hands it over ([The session recording](../sessions/recording.md)).
- The test suite runs on Linux in CI ([Tests and CI](../contributing/testing.md)); nothing tests Windows.

TODO: an install on Windows was not tried for this page; the limits above are read from the packages' wheels and the operating systems they declare.

## Python

uv installs the version `.python-version` names (3.12, the one CI plays) and downloads it when the machine has none. `requires-python` in `pyproject.toml` allows 3.10 to 3.13. The `arc3` extra needs 3.12 or later: on an older interpreter, uv leaves it out without a warning.

## Extras

No extra is installed by default: a plain `uv sync` installs the engine-agnostic core, which plays Gymnasium's own classic-control and toy-text games (the `gym` backend). Every other game, and each tool beyond a run, is an extra:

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
| `boardgames` | `boardgames-gym`, from its repository at the commit `pyproject.toml` pins, with python-chess; Python 3.11 or later. Its adaptive opponent and its opponents of a set strength run Stockfish, which is installed apart (`brew install stockfish`, `sudo apt-get install stockfish`) |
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

- **`uv sync` installs exactly the extras it names**, and removes every other. Name all of them every time. Keep the line with the rig's notes ([Rules for reliable data](../overview/rules.md#install-what-you-use-and-name-all-of-it)).
- **`uv run` removes nothing**: it adds what the lock file requires and leaves the extras where they are, so they survive every `uv run` until the next `uv sync` that leaves them out.
- `uv sync` also installs the `dev` group (pytest, ruff, import-linter), which `--no-dev` leaves out.

Install with uv, not pip. Several packages come from the repository's own folders through `[tool.uv.sources]` in `pyproject.toml`: the environments under `gym/`, and `replay-state-gym`, which the core needs. Since pip does not read that table, `pip install -e .` does not resolve.

## External checkouts

Three backends read their game files from a checkout of the game's own repository, a git submodule pinned to a commit, so that every session plays the same files:

| folder | its repository | read by |
|---|---|---|
| `external/vgdl` | [tomov/language_and_experience](https://github.com/tomov/language_and_experience) (`dbp` branch) | `vgdl`: game, level and sprite files |
| `external/coom` | [TTomilin/COOM](https://github.com/TTomilin/COOM) | `coom`: the scenarios' `conf.cfg` and `.wad` files |
| `external/baba_auto` | [utilForever/baba-is-auto](https://github.com/utilForever/baba-is-auto) | `baba_auto`: the engine's C++ sources, maps and sprites |

`git clone --recursive` fetches them; in a clone made without it, run `git submodule update --init` once. `git submodule status` shows the commit each is pinned to. A game phase's `"repo"` names another checkout for that block. The compiled Baba Is Auto engine belongs to the checkout it was built from: when the `baba_auto` checkout changes, add `--reinstall-package baba-auto-gym` to your `uv sync` line.

`external/arc3` is not a submodule: it holds the ARC-AGI-3 game files, fetched once with the network on (`uv run python -m arc3_gym <game>`), and git ignores it.

## Docker

The repository's `Dockerfile` builds an Ubuntu image with Python 3.12, the extras `dbp`, `nethack` and `vgdl`, Google Chrome for the browser games, and the SuperTuxKart game already downloaded. The build copies the repository, `external/` included, so check out the submodules first: the build stops when they are missing. From the repository's root:

```bash
docker build -t neuroimagym:latest .
./run_docker.sh --rig configs/examples/rigs/minimal.json --curriculum configs/curricula/vizdoom/levels/basic.json --subject sub-test --ses 1 --run 1 --dummy-trigger
```

`run_docker.sh` plays one run in the image, with the arguments of `nigym play`, on this machine's X display and PulseAudio server. It also uses the GPU (`/dev/dri`) and the sound devices (`/dev/snd`) when the machine has them. The run writes its folder in `./data`, but the rig files and curricula are the image's, as they were when it was built. `NEUROIMAGYM_IMAGE` names another image. The workflow `.github/workflows/docker-build.yml` builds the image on every push to `main`, plays a run in it, and pushes it to the GitHub Container Registry.

TODO: say whether the image pushed to the GitHub Container Registry is public, and under which name, so that a lab can pull it instead of building it.

## Hardware

Use a dedicated computer that plays one game at a time. It needs a working graphical desktop, because every game draws in a window. These figures are for Ubuntu 22.04 on x86-64, at the 1024x768 window of the example rigs; the minimum is a starting point to test a candidate machine, not a certified one.

| | minimum | recommended |
|---|---|---|
| processor | dual-core x86-64 with SSE3 | quad-core |
| memory | 4 GB | 8 GB |
| storage | room for the games and the data | an SSD, sized for the data you keep |

Of the games with a curriculum, two need 3D graphics: SuperTuxKart needs OpenGL on a real display, since the frame is the game's own rendering, and AI GameStore game 3 needs WebGL. The others draw their frames in software. Sound needs an output the participant hears, set as the operating system's default output. Whether the display locks frames to its refresh is measured, not assumed: see [Timing](../data/timing.md) and [Measuring the rig](../rig/measure-the-rig.md).

## Outside the repository

| where | what | written by |
|---|---|---|
| `~/.config/neuroimagym/pads/` | the controllers' calibrations, one file per controller per measurement ([Controllers and calibration](../rig/controllers.md)) | `nigym gamepad`, the rig measurement |
| `~/.cache/rushhour-gym/` | the Rush Hour engine, one folder per release | `rushhour-gym`, on first use |
| `~/.cache/supertuxkart-gym/` | the SuperTuxKart game, one folder per release | `supertuxkart-gym`, on first use |
| Playwright's cache (`~/.cache/ms-playwright/` on Linux, `~/Library/Caches/ms-playwright/` on macOS) | Chromium, when installed with `uv run playwright install chromium` for a phase whose `"browser_channel"` is `null` | Playwright |

A machine without network needs these caches filled once while online, or copied from another machine. Inside the repository, git ignores the data root (`data/`, unless the rig file says otherwise) and each rig's `measured/` folder.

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

The first plays the engine-free tests and the `gym` backend through the chain a session depends on: the game played, recorded, replayed bit for bit and run headless. `uv run pytest --backend <backend>` plays another backend, and fails with the fix in its message when this machine cannot play it ([Tests and CI](../contributing/testing.md)).

The second flips a window a few hundred times and prints its verdict: `LOCKED to the refresh`, or `NOT locked` with what to try. Give it `--monitor` with the rig's monitor.

Then play [your first run](../tutorial/first-run.md).

## When it fails

[Troubleshooting](../troubleshooting.md#installing) lists the messages of a missing system library, extra, checkout or browser, and their fixes.
