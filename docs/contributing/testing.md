# Tests and CI

The test suite answers one question per backend: can a session be run on it and trusted afterwards? It plays each selected game through the chain a session depends on. It refuses to vouch for a backend it could not play. [`tests/README.md`](https://github.com/hyruuk/neuroimagym/blob/main/tests/README.md) is its own map; the [`testing` skill](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/testing/SKILL.md) says how to read a failure.

```bash
uv run pytest --changed             # before pushing: the backends the branch touches
uv run pytest --backend crafter     # one backend, by name
uv run pytest                       # every backend this machine can play
uv run pytest --backend none        # the engine-free tests alone
```

## Options

| option | what it does |
|---|---|
| `--changed [BASE]` | play the backends that the files changed since `BASE` (default `origin/main`) touch, committed or not |
| `--backend NAME[,NAME]` | play these backends; `all`, or `none` for the engine-free tests alone. Not with `--changed` |
| `--strict-backends` | a selected backend this machine cannot play fails, instead of being skipped |
| `--thorough` | play every curriculum of each selected backend, not only its smoke curricula, and the long sweeps |
| `--no-audio` | the headless runs play into a fake sound card, for a machine without one |
| `--frames N` | frames per episode of the recordings (default 120) |
| `--run-seconds S` | length of each headless run (default 8); the game plays a second less, the run closing on a one-second fixation |
| `--window` | the headless runs open a real window, one at a time, instead of SDL's dummy driver |

With neither `--changed` nor `--backend`, every backend is selected. A selected backend this machine cannot play is **skipped, with the fix in the reason**. Fixes include `uv sync --extra <backend>`, `git submodule update --init`, installing Chrome and fetching the game files. The summary prints the reason. The backend **fails** instead when named with `--backend`, when the change touched its own files, or under `--strict-backends`. A suite that passed on a backend it never played would vouch for nothing.

`--changed` selects a backend *directly* when something it reads changed. That can be an adapter, a package of `gym/`, a curriculum or a checkout of `external/`. A change to the core (`humans/` outside the backends' adapters, `agents/`, `pyproject.toml`, `uv.lock`, `tests/`, `.github/`) selects every backend. The suite then plays the headless runs only for the backends the change touched directly. It also plays them for `gym`, `minihack` and `vizdoom`, which stand for the loop. Every other backend gets its adapter, recording and replay checks. `uv run python -m tests.changed` prints the selection.

Tests run one at a time, so the machine stays usable. Headless runs use SDL's dummy video driver. So a fault that only a real display shows is caught neither here nor in CI. Add `--window` to catch it.

## What runs

| file | needs | checks |
|---|---|---|
| `test_configs.py` | nothing | every curriculum under `configs/curricula/` validates as `nigym play` would, and plays on its example rig (a `-GMPD3-` one on `gmpd3.json`, every other on `laptop.json`); no screen's text carries a `[KEY]` tag; every backend of `get_adapter` has a row in `backends.py` |
| `test_core.py` | nothing | the logger's round trip (lines, frames, savestates, sound), the keymaps, the curriculum's checks, the map from changed files to backends |
| `test_rig.py` | nothing | the rig file: which rig is read, the defaults it leaves out, the files it refuses; the reports the `hid` trigger line sends, on a fake device |
| `test_inputs.py` | nothing | the input devices, fed the events SDL would send: controls, stick axes, calibration files and a whole calibration by a scripted controller; the gamepad tool; how a run reads and logs each event (CTRL+ESCAPE stops it, ESCAPE alone does not, a tap within a frame counts); the session recording on fake devices, and each operating system's reader |
| `test_audio_stream.py` | nothing | the sound output plays queued chunks whole, once, in order, at the onset asked for |
| `test_session_script.py` | nothing | every committed session script plays only runs that `nigym play` accepts, on files that exist; a session's recording starts before its first run, with the script's process, and stops however the script ends: at its end, at a failed run, or interrupted |
| `test_docs.py` | nothing | the documentation: its links lead to files, every page is in the site's menu, its generated parts are current, and every `neuroimagym` command it shows parses |
| `test_gui.py` | the `gui` extra | the rig form's windows, built off screen: its steps, its presets, the file it writes, the screen ruler; the rig measurement's plan follows the rig |
| `test_backends.py` | the backend | for each selected backend, on its smoke curricula: **playable** (the adapter builds, resets, steps, renders, captures and sounds as the seam requires), **recorded** (a block of the random policy has the log's shape), **replays** (rebuilt in a second process under another `PYTHONHASHSEED`, bit for bit), **runs** (the real `nigym play` loop plays it headless, logs what was on the screen and in the speakers, and replays), **resumes** (a second run with `--resume` opens on the picture the first ended on, and plays the stopped episode on, frame for frame) |
| `test_game_loads.py` | `gym` | a run builds each distinct game once before its window, gives the seconds, and stops on a game that cannot start, naming its phase |
| `test_loop.py` | `gym` | `--loop` plays the curriculum again until `--duration`, with the same seeds; with `--resume` after a curriculum played to its end, it starts again; without `--duration`, it is refused |
| `test_resume_between_phases.py` | `gym` | `--resume` of a run whose time ran out in a message after a finished block starts at that message, after the `include_on_resume` phases, without playing the block again |
| `test_crafter_cues.py` | `crafter` | the adapter's predicted sound cue against the engine's own outcome, for each button press |
| `gym/minihack/tests/` | `minihack` | the `minihack-levels` package's own tests |
| `gym/vizdoom/tests/` | `vizdoom` | where OpenAL Soft is found on a Mac, and that other operating systems are left alone |
| `gym/coom/tests/` | `coom` | a COOM environment with sound, on a Mac without OpenAL Soft, stops before its engine starts; without sound, it plays |

The repository's root `conftest.py` declares these options (pytest reads them before it reaches `tests/`). `tests/backends.py` is the table of backends. Each row gives a backend's extra and the import that proves it installed. It also gives the backend's checkout, browser or game files, and its smoke curricula. Last, it says why CI cannot play the backend, if it cannot. A new backend adds its row there ([Adding a backend](add-a-backend.md)).

The backend tests drive two tools that work on their own:

```bash
uv run python -m tests.verify_replay --curriculum configs/curricula/minihack/levels/room5x5.json --max-frames 200
uv run python -m tests.headless --curriculum configs/curricula/vizdoom/levels/basic.json --data-root /tmp/h --duration 25
```

`tests.verify_replay` records a curriculum's blocks with the random policy and replays them in a second process. `--check <run folder>` replays a run that was played. `--resumed <stopped run> <resumed run>` checks that a resumed run carried the stopped game on. `tests.headless` plays the real loop without a window, with a scripted participant, and prints the run's folder. `--tap <file>` records what reached the screen and the speakers. `--fake-audio` plays into a fake sound card.

## CI

`.github/workflows/tests.yml` runs the suite when a pull request is opened, reopened, pushed to or marked ready for review. It never runs on a draft. It also runs the suite on every push to `main`, and by hand.

- A **core** job, on Ubuntu 24.04, installs the `gui` extra and runs the linter and the import contracts. Then it runs the engine-free tests and the `gym` backend.
- **One job per backend** a hosted Linux runner can play. Each installs only that backend's extra and `gui`, with the submodules checked out. The job for `aigamestore` also has Chrome, and the job for `arc3` the game files.
- Every job plays with `--strict-backends --thorough --no-audio --run-seconds 25`: every curriculum of its backend, and nothing skipped.
- `stk` needs a real OpenGL display and `retro` its ROMs, so neither is played there; `tests/backends.py` says so. `stk` plays on a computer whose game pack exists (Linux x86-64, macOS) or whose `STK_ENV_BIN` names a binary. Its headless runs open a real window.
- A failed backend job keeps its run folders as an artifact for a week. `gh pr checks <number> --watch` follows the jobs of a pull request.

A second workflow, `.github/workflows/docker-build.yml`, builds the Docker image on every push to `main`. It then plays a run in that image ([Installation](../setup/install.md#docker)).
