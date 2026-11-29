# Architecture

How the code is laid out, and why. This page shows the folders of the `humans` package and the layers they form. It shows the seam between a run and the game engines. It also shows the three layers a game goes through to reach a run. The rules that keep it this way are in [`AGENTS.md`](https://github.com/hyruuk/neuroimagym/blob/main/AGENTS.md).

## The package

| folder or file | what it is |
|---|---|
| `humans/standalone/` | the `neuroimagym` command (`cli.py`), and the tools that are not a run: the rig form and measurement, the gamepad tool, the photodiode test, the next session's number, the session recording, the conversion of logs |
| `humans/play.py` | `nigym play`: the command line of one run |
| `humans/run.py` | one run's loop: the trigger, the phases, the episodes, the frames |
| `humans/popup.py` | the pop-ups a held control opens over a game: the pause menu and the hint |
| `humans/config/` | the three kinds of settings: the curriculum and its phases, the rig, the run |
| `humans/adapters/` | `base.py`, the seam (`EnvAdapter`, `FrameState`); then one adapter per backend |
| `humans/keymaps/` | a phase's controls to the environment's actions, one class per action space |
| `humans/outputs/` | what the participant sees and hears: the window, the sound |
| `humans/sync/` | the run's clock, and the trigger lines |
| `humans/inputs/` | the input devices: one named control per key, button and stick direction; calibrations |
| `humans/save/` | the data: where a run writes, the manifest and the logs, replay |

Around the package, `agents/` holds the model players, and `gym/` the Gymnasium environments for games that ship none. `external/` holds the game repositories read from a checkout. Next to them are `configs/`, `tests/`, and `tools/` (the controls images' drawing, and others).

## The layers

The package is a stack of layers, and an import only ever points down, type hints included. Each arrow points from a layer to one below it:

```mermaid
flowchart TD
    standalone["standalone/"] --> play["play.py"]
    play --> run["run.py"]
    run --> popup["popup.py"]
    popup --> config["config/"]
    config --> adapters["adapters/"]
    config --> inputs
    adapters --> keymaps["keymaps/"]
    adapters --> outputs["outputs/"]
    keymaps --> inputs["inputs/"]
    outputs --> sync["sync/"]
    sync --> save["save/"]
    adapters --> engines["game engines: ale_py, stable_retro, vizdoom, nle, crafter, ..."]
    adapters --> gymenvs["gym/: a Gymnasium environment per game that ships none"]
    gymenvs --> engines
    gymenvs --> external["external/: a game's own repository, read from a checkout"]
```

From the top:

1. **`standalone/`**: the `neuroimagym` command and the tools that are not a run. They may import anything below; nothing outside `standalone/` imports from it.
2. **`play.py`**: the command line of one run.
3. **`run.py`**, then **`popup.py`**: one run's loop, and the pop-ups it opens.
4. **`config/`**: the curriculum, the rig and the run, checked against the layers below.
5. **`adapters/`**: the seam, and one adapter per backend. Only this layer imports a game engine or a package of `gym/`.
6. **`keymaps/`** and **`outputs/`**, side by side, neither importing the other.
7. **`sync/`** and **`inputs/`**, side by side.
8. **`save/`**, which only writes and reads the data. The layers above hand it what it writes, times included.

Each layer imports only the layers below it, so the lower ones can be read, tested and reused alone. The package's `__init__.py` imports none of its modules, so importing one layer loads only it and those below. A package of `gym/` imports no `humans`. It imports no other package of `gym/`, except the one it is built on (`coom_gym` on `vizdoom_gym`). Only a package of `gym/` reads `external/`, by path or by compiling it. The linter cannot see these reads, so code review keeps that rule.

### Module by module

What each module imports from another folder of `humans` (imports within its own folder left out):

| module | imports |
|---|---|
| `play.py` | `run`, `config/curriculum`, `config/rig`, `config/run`, `outputs/display` |
| `run.py` | `popup`, `config/run`, `config/curriculum`, `config/phases`, `adapters`, `inputs`, `outputs/display`, `outputs/audio`, `save/logging`, `save/bids`, `save/provenance`, `sync/clock`, `sync/triggers` |
| `popup.py` | `config/phases` (`MenuSettings`, `HintSettings`), `inputs`, `outputs/display` |
| `config/run.py` | `adapters` (`get_adapter`, only to build each game once before the window), `inputs`, `save/provenance` |
| `config/phases.py` | `adapters/base` (`HudSettings`), `inputs`, `outputs/display` (`image_line_problems`) |
| `config/rig.py` | `inputs`, `outputs/display` (`PhotodiodePatch`), `sync/triggers` (`TriggerSettings`) |
| `adapters/base.py` | `keymaps` (`make_keymap`), `outputs/sound` (`Sound`) |
| the adapters that make sound | `outputs/sound` (`Sound`) |
| `keymaps/` | `inputs` (`STICK_AXIS_NAMES`, `value_range`) |
| `outputs/audio.py` | `save/logging` (`AudioBlockLog`) |
| `outputs/display.py` | `save/logging` (`Logger`) |
| `sync/triggers.py` | `save/logging` (`Logger`) |
| `save/`, `inputs/` | nothing outside their folder |

### Inside `standalone/`

```mermaid
flowchart TB
    cli["cli.py: neuroimagym"]
    subgraph rig_setup["rig_setup/: nigym rig"]
        rig_cli["cli"] --> report --> measure
        rig_cli --> window
        window --> measure
        window --> ruler
    end
    window --> widgets --> forms
    window --> forms
    measure --> gamepad_calibration
    measure --> photodiode
    parse_logs --> events_table --> run_timeline
    parse_logs --> timeline_text --> run_timeline
    run_timeline --> key_codes
    run_timeline --> record
```

`cli.py` imports each tool by its name only when it is run. So a command that opens no window and plays no game loads neither. Each tool also imports from the layers below. The rig measurement reaches into the display, the sound, the triggers and the inputs to time them. `next_session.py` reads a rig and the data folder.

### Sharing a type between layers

Two layers often pass one value between them. An adapter makes a `Sound` that the speakers play. The speakers measure an `AudioBlockLog` that the logger writes. The run and its triggers both read the run's `Clock`. The type must live where both can import it without an import pointing up. The ways to arrange that:

- **The lower of the two owns it**, which is what this package does. `Sound` is in `outputs/sound.py`, `AudioBlockLog` in `save/logging.py`, `Clock` in `sync/clock.py`. Each lives with the code that knows most about it. The cost: the owner is sometimes a matter of judgement. A type can also move when its consumers change.
- **A shared vocabulary module at the bottom**, of plain types that every layer may import and that imports nothing. It is simple to state. But it tends to collect every type, far from the code that gives each type its meaning.
- **The consumer defines an interface** (a `typing.Protocol`, or an abstract base class in the lower layer). The higher layer satisfies it. It is the standard answer for behaviour that is swapped, like `EnvAdapter`. For plain data, it is a second definition of the same fields.
- **Pass plain values**: the lower layer takes floats, arrays and dicts rather than the type. For example, the logger takes a `perf_counter` stamp, not a `Clock`. No shared type at all, at the price of signatures that say less.
- **Duck typing** (annotate as `Any`): nothing checks it, and a reader cannot find what is expected. The linter cannot see the dependency either. That is why this package avoids it.
- **A type-hint-only import** that points up (under `TYPE_CHECKING`): it loads nothing at run time. But the dependency is there for every reader and type checker. The contracts count it like any import.

Thinking of each folder as a C++ library is a useful test. A library includes only the headers of the libraries it links against. A type two libraries share is in the lower one, or in a vocabulary library below both.

### Keeping it this way

```bash
PYTHONPATH="$(printf '%s:' gym/*/)" uv run lint-imports
```

It checks the contracts of `[tool.importlinter]` in `pyproject.toml`, on every pull request too. A broken contract names the import and the chain that breaks it. Fix it in one of two ways. Move the shared piece down to the lower of the layers that use it. For example, `MenuSettings` sits in `config/phases.py`, so that `config/` need not import the pop-ups. Or pass what a lower layer needs as an argument. For example, `save.replay.reconstruct_episode` takes an adapter rather than building one. A new backend's engine and its `gym/` package go into the contracts' lists ([Adding a backend](add-a-backend.md)).

## The adapter seam

The run never imports a game engine, never touches `env.unwrapped`, and never names a game. It calls an adapter, an `EnvAdapter` (`humans/adapters/base.py`), which wraps one environment for one game block. A subclass overrides `_make` and the hooks its engine needs, and inherits the rest:

| hook | what it gives the run |
|---|---|
| `_make(spec)` | the environment, always a `gymnasium.Env` whose `render()` gives an RGB frame |
| `reset(seed)`, `step(action)` | the Gymnasium contract |
| `render()` | the frame to show; the environment's own render by default |
| `sound()` | the step's sound, at the engine's rate, for an engine that makes any |
| `native_fps()` | the steps per second at which the engine plays at its real speed, for an engine with a clock of its own |
| `capture(obs, info)` | the frame's `FrameState`: the variables to log, and a savestate |
| `restore(blob)` | the state a savestate holds, restored |
| `block_extra()` | what the block's log says once, at its end: the state the block ended in, say |
| `outcome(terminated, truncated)` | how an episode ended, in the [outcomes' vocabulary](../reference/curriculum.md#outcomes), and the line the participant reads |
| `hud(score, time_remaining)`, `overlay()` | the lines of the status strip, and lines drawn on the frame |
| `autoplay(info)` | the action to step with while the environment takes none; `None` by default |

`FrameState` has the same shape for every backend. Its **`variables`** are the analysis fields, named and logged every frame (`ram`, retro's decoded `info_*`, MiniHack's `blstats`). So the loop and the analysis read every engine alike. Its **`blob`** is bytes that `restore` turns back into that exact state. The blob is the engine's own snapshot where it has one (ALE, stable-retro, VGDL, Crafter), taken every `state_stride` frames. Python cannot reach the state of some engines: NLE, Doom, Rush Hour's Go process, a browser page. `ReplayState`, from `gym/replay_state/`, wraps such an engine. Its state is then the episode's seed and the actions since, restored by replaying them. It is written once, in the `block_end` line at the block's end.

`autoplay` is how a turn-based block gets through a stretch in which the environment takes no action. Crafter is the case it exists for. The engine replaces a sleeping player's action with sleep until their energy fills. Under turn-based play, the engine would discard all the button presses a full night costs. How many there are is a fact of the game, not a decision of the participant. When `autoplay` returns an action, the block steps with it without waiting for a button press. It does so at the phase's `fps`, showing and logging every frame, until `autoplay` returns `None` again. The participant watches the night pass, and the picture stops on the frame where they wake.

## The three layers of a game

A game reaches a run through up to three layers, each a folder. A layer is needed only when the one below it is not enough:

| layer | holds | needed when |
|---|---|---|
| `external/<backend>` | the game's own repository, a submodule pinned to a commit | its files or sources are read from a checkout (VGDL, COOM, Baba Is Auto) |
| `gym/<game>` | a small package with a `gymnasium.Env` for the game | the game ships no Gymnasium environment, or a rough one |
| `humans/adapters/<backend>.py` | the adapter: build the environment, map the controls, log the frames | always, one per backend |

Most games need only the adapter: a package already gives the environment. Code goes in the lowest layer that owns the concern. Nothing about neuroimaging reaches below the adapter. So the environment an agent is trained on is the one the participant plays.

## Rule 1: the game lives in its environment

Models are evaluated on the same Gymnasium environments participants play in the scanner. If an adapter added rules, affordances, scoring or its own renderer, participants and models would play different games. The comparison would then mean nothing. So an adapter is thin glue, ideally under about 150 lines. It builds the environment and says what its action indices mean. It produces its frame and its sound, reads its engine's rate and pulls out the variables to log. Rules, a board, a selection cursor, legal moves or trial sequencing belong in the environment. Put them upstream, in a fork, or in a thin `gymnasium.Wrapper` shipped with the environment. There, the models get them too ([`AGENTS.md`](https://github.com/hyruuk/neuroimagym/blob/main/AGENTS.md), rule 1).
