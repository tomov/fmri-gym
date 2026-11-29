# Architecture

The `humans` package is a stack of layers in which every import points down, and a run reaches a game only through one seam, the adapter. The rules that keep the code this way are in [`AGENTS.md`](https://github.com/hyruuk/neuroimagym/blob/main/AGENTS.md).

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

Around the package, `agents/` holds the agents, `gym/` the Gymnasium environments for games that ship none, and `external/` the game repositories read from a checkout. Next to them are `configs/`, `tests/` and `tools/` (the controls images' drawing, and others).

## The layers

An import only ever points down, type hints included, and each arrow points from a layer to one below it:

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

Each layer imports only the layers below it, so the lower ones can be read, tested and reused alone. The package's `__init__.py` imports none of its modules, so importing one layer loads only it and those below. A package of `gym/` imports no `humans`, and no other package of `gym/` except the one it is built on (`coom_gym` on `vizdoom_gym`). Only a package of `gym/` reads `external/`, by path or by compiling it; the linter cannot see these reads, so code review keeps that rule.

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

`cli.py` imports each tool by its name only when it is run, so a command that opens no window and plays no game loads neither. Each tool also imports from the layers below: the rig measurement reaches into the display, the sound, the triggers and the inputs to time them, and `next_session.py` reads a rig and the data folder.

### Sharing a type between layers

Two layers often pass one value between them. An adapter makes a `Sound` that the speakers play, the speakers measure an `AudioBlockLog` that the logger writes, and the run and its triggers both read the run's `Clock`. Such a type must live where both layers can import it without an import pointing up, which can be arranged in several ways:

- **The lower of the two owns it**, which is what this package does: `Sound` is in `outputs/sound.py`, `AudioBlockLog` in `save/logging.py` and `Clock` in `sync/clock.py`, each with the code that knows most about it. The cost is that the owner is sometimes a matter of judgement, and a type can move when its consumers change.
- **A shared vocabulary module at the bottom**, of plain types that every layer may import and that imports nothing. It is simple to state, but it tends to collect every type, far from the code that gives each type its meaning.
- **The consumer defines an interface** (a `typing.Protocol`, or an abstract base class in the lower layer) that the higher layer satisfies. It is the standard answer for behaviour that is swapped, like `EnvAdapter`, but for plain data it is a second definition of the same fields.
- **Pass plain values**: the lower layer takes floats, arrays and dicts rather than the type, as the logger takes a `perf_counter` stamp, not a `Clock`. There is no shared type at all, at the price of signatures that say less.
- **Duck typing** (annotate as `Any`): nothing checks it, a reader cannot find what is expected, and the linter cannot see the dependency, which is why this package avoids it.
- **A type-hint-only import** that points up (under `TYPE_CHECKING`): it loads nothing at run time, but the dependency is there for every reader and type checker, and the contracts count it like any import.

Thinking of each folder as a C++ library is a useful test: a library includes only the headers of the libraries it links against. A type two libraries share is in the lower one, or in a vocabulary library below both.

### Keeping it this way

```bash
PYTHONPATH="$(printf '%s:' gym/*/)" uv run lint-imports
```

It checks the contracts of `[tool.importlinter]` in `pyproject.toml`, on every pull request too, and a broken contract names the import and the chain that breaks it. Fix it in one of two ways. Move the shared piece down to the lower of the layers that use it: `MenuSettings` sits in `config/phases.py`, so that `config/` need not import the pop-ups. Or pass what a lower layer needs as an argument: `save.replay.reconstruct_episode` takes an adapter rather than building one. A new backend's engine and its `gym/` package go into the contracts' lists ([Adding a backend](add-a-backend.md)).

## The adapter seam

The run never imports a game engine, never touches `env.unwrapped` and never names a game: it calls an adapter, an `EnvAdapter` (`humans/adapters/base.py`), which wraps one environment for one block. A subclass overrides `_make` and the hooks its engine needs, and inherits the rest:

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

`FrameState` has the same shape for every backend. Its **`variables`** are the analysis fields, named and logged every frame (`ram`, retro's decoded `info_*`, MiniHack's `blstats`), so the loop and the analysis read every engine alike. Its **`blob`** is bytes that `restore` turns back into that exact state: the engine's own snapshot where it has one (ALE, stable-retro, VGDL, Crafter), taken every `state_stride` frames. An engine that keeps its state out of Python's reach (NLE, Doom, Rush Hour's Go process, a browser page) is wrapped in `ReplayState`, from `gym/replay_state/`. Its savestate is then the episode's seed and the actions since, restored by replaying them, and is written once, in the `block_end` line at the block's end.

`autoplay` is how a turn-based block gets through a stretch in which the environment takes no action. Crafter is the case it exists for: the engine replaces a sleeping avatar's action with sleep until its energy fills. Under turn-based play, the engine would throw away every button press a full night costs, a number set by the game, not decided by the participant. When `autoplay` returns an action, the block steps with it without waiting for a button press, at the phase's `fps`, showing and logging every frame, until `autoplay` returns `None` again. The participant watches the night pass, and the picture stops on the frame where the avatar wakes.

## The three layers of a game

A game reaches a run through up to three layers, each a folder, and each needed only when the one below it is not enough:

| layer | holds | needed when |
|---|---|---|
| `external/<backend>` | the game's own repository, a submodule pinned to a commit | its files or sources are read from a checkout (VGDL, COOM, Baba Is Auto) |
| `gym/<game>` | a small package with a `gymnasium.Env` for the game | the game ships no Gymnasium environment, or a rough one |
| `humans/adapters/<backend>.py` | the adapter: build the environment, map the controls, log the frames | always, one per backend |

Most games need only the adapter, because a package already gives the environment. Code goes in the lowest layer that owns the concern, and nothing about neuroimaging reaches below the adapter, so the environment an agent is trained on is the one the participant plays.

## Rule 1: the game lives in its environment

Agents are evaluated on the same Gymnasium environments that participants play in the scanner. If an adapter added rules, affordances, scoring or its own renderer, participants and agents would play different games, and the comparison would mean nothing. So an adapter is thin glue, ideally under about 150 lines. It builds the environment and says what its action indices mean, produces its frame and its sound, reads its engine's rate and pulls out the variables to log. Rules, a board, a selection cursor, legal moves and trial sequencing belong in the environment, so that the agents get them too. Put them upstream, in a fork, or in a thin `gymnasium.Wrapper` shipped with the environment ([`AGENTS.md`](https://github.com/hyruuk/neuroimagym/blob/main/AGENTS.md), rule 1).
