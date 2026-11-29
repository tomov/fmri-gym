# Contributing to NeuroimaGym (humans and agents)

Please read this before writing code.

## Where things are explained

Using the tools is the documentation, `docs/` (a website, `mkdocs.yml`; it starts at `docs/index.md`): an agent asked to set up, run or debug a session reads `docs/overview/rules.md` first, and this file only to change code. This file is the rules: the five below, and the shape of the repo. The step-by-step procedures live as skills, one folder each under `.claude/skills/<name>/SKILL.md`, which is plain Markdown anyone can open: `testing` (run the suite, read a failure, what CI does), `add-backend` (the checklist for a new game engine and the traps), `pull-request` (branch, local checks, the description, CI), `controls-images` (draw a game's controls image, and keep it in step with its curriculum's bindings), `troubleshooting` (how to read an error that stops a run before it starts; each error and its fix are `docs/troubleshooting.md`). Claude Code and Cursor load them from `.claude/skills/`; Codex reads `.agents/skills/`, where each entry is a symlink to the same folder. A procedure belongs in a skill and a rule belongs here; neither belongs in both. The test suite describes itself in `tests/README.md`. Claude Code reads this file through `CLAUDE.md`, which imports it and holds nothing else; personal instructions go in `CLAUDE.local.md` (gitignored) or `~/.claude/CLAUDE.md`, which load alongside it.

## The shape of the repo

```text
humans/play.py                   CLI   `neuroimagym play`: parse the flags of one run, then play it (Run.from_config)
humans/config/run.py             CORE  RunConfig: one run's command line (subject, session, switches) and its RigConfig
humans/config/rig.py             CORE  RigConfig: one rig's file (configs/<team>/rigs/<rig>.json): window, inputs, audio, data root
humans/config/curriculum.py      CORE  Curriculum: the curriculum file, loaded once into typed phases; load, save, includes
humans/config/phases.py          CORE  one frozen dataclass per phase type (Fixation, Message, GamePhase, Check*...)
humans/run.py                    CORE  one run's experiment loop: trigger, phases, timing
humans/popup.py                  CORE  hold-a-key pop-ups: pause menu (reset / forfeit / resume) and hint (opt-in per phase)
humans/inputs/                   CORE  the input devices: one named control per key, button, stick direction
humans/outputs/                  CORE  what the participant sees and hears: display.py (the window), audio.py, sound.py
humans/sync/                     CORE  triggers.py: the scanner's start pulse and the event codes; clock.py
humans/save/                     CORE  the data: bids.py (where), logging.py (manifest + the run's log + one log per block), replay.py
humans/adapters/base.py          CORE  EnvAdapter + FrameState: the seam
humans/adapters/<BACKEND>.py     YOU   one small wrapper per game engine
humans/keymaps/                  CORE  the phase's controls -> actions: base.py, one file per Keymap class
humans/standalone/                     `neuroimagym` (cli.py: a subcommand per tool), and the tools that are not a run: rig, gamepad, next-session, record, parse-logs
configs/curricula/<BACKEND>/     YOU   the game's curricula: levels/ one per level, the folder a sequence; common/ the phase they share
gym/<GAME>/                      YOU   a Gymnasium env for a game that ships none, or a rough one
gym/replay_state/                      ReplayState: a savestate by replay, for any env
external/<BACKEND>/              a game's own repo, a submodule at the commit the README pins
tests/                                 the suite: every backend played, logged, replayed, run headless (tests/README.md)
docs/                                  the documentation website (mkdocs.yml); tools/docs_tables.py writes its generated parts, tools/docs_images.py its figures and screenshots
.claude/skills/<NAME>/SKILL.md         the procedures (testing, add-backend, pull-request, controls-images); .agents/skills links to them
.github/workflows/tests.yml            CI: the suite on every pull request that is ready for review
```

**Core** is every `humans/*.py` but `play.py`, the command line of a run, and every file under `humans/config/`, `keymaps/`, `inputs/`, `outputs/`, `sync/` and `save/`, whether the table lists it or not, plus the adapter seam, `adapters/base.py`. Every other file under `humans/adapters/` is a backend's. `humans/standalone/` is not core: it holds the tools that run on their own (Rule 5), and nothing outside it imports from it. The package is a stack of layers, top to bottom `standalone/`, `play.py`, `run.py`, `popup.py`, `config/`, `adapters/`, then `keymaps/` and `outputs/` side by side, then `sync/` and `inputs/` side by side, then `save/`: a module imports only from the layers below it, type hints included, and a type two layers share lives in the lower one. Game engines and the `gym/` packages are imported only from `adapters/`; a `gym/` package imports no `humans` and no other `gym/` package but the one it is built on; only a `gym/` package reads `external/`. `uv run lint-imports` checks all of it but the last, the contracts in `pyproject.toml`; the stack is drawn in `docs/contributing/architecture.md`, with the ways to share a type between layers.

The core is engine-agnostic: `run.py` never imports a game engine, never touches `env.unwrapped`, and never mentions a game by name. Everything engine-specific goes through an `EnvAdapter`.

Three layers, three directories, each optional until needed: `external/` is a game's own repo when its files must be read from a checkout (use only when `pip install` is not an option); `gym/` is a `gymnasium.Env` for a game that ships none (or a rough one); `humans/adapters/` is the fMRI adapter over whatever env results. Code goes in the lowest layer that owns the concern -- game rules in the game or its `gym/` env, never in the adapter.

Three kinds of settings, kept apart because they are shared differently, all in `humans/config/`, and neither of the first two knows the other exists. The **curriculum** (`config/curriculum.py`, `Curriculum`, the `--curriculum` JSON) is what is played: a sequence of phases -- one game or several -- the same for every subject on every rig that plays it, read once into one typed object per phase (`config/phases.py`: `Fixation`, `Message`, `Survey`, `GamePhase`). The **rig config** (`config/rig.py`, `RigConfig`, one file per rig in `configs/<team>/rigs/`) is how one rig plays every run, the same for all of its subjects and games: what the rig is, its window, input devices, audio, triggers and data root. A rig and its curricula go together: a curriculum names the controls of input devices, so it plays only on the rigs whose inputs have them; still, neither file names the other. The **run config** (`config/run.py`, `RunConfig`) is one curriculum on one rig plus the handful of things only the run says (subject, session and run number, duration, the test switches); what needs both -- a game key the rig's scanner types, a block's sound being its game's `has_audio` and the rig's -- is decided there or in the `Run`, never by one config rewriting the other. `humans/play.py` builds the `RunConfig` and calls `Run.from_config`; the `Run` keeps it whole (`run.config.curriculum`, `run.config.rig`, `run.config.duration`), records both in the manifest, and nothing below opens a file of either. A setting goes in the kind it is shared like, and keeps that kind's word all the way down the call stack.

## Rule 1: the game logic lives in the gym env, not the adapter

We evaluate AI models against the same gym environments that humans play in the scanner. If an adapter adds rules, affordances, scoring, or its own renderer, humans and models are no longer playing the same game and the comparison is void.

An adapter is lightweight glue that takes a `gymnasium.Env` and makes it fMRI-friendly. That env is the whole point: it is what the agents are trained and evaluated on, so a game that is not a `gymnasium.Env` yet is not ready for an adapter -- wrap it first. Ideally, an adapter should do only these things:

- build the env (`_make`): a `gymnasium.Env`, always. Prefer a ready-made pip package (`ale-py`, `stable-retro`, `minihack`, `rushhour-gym`, ...). If the game's own env speaks another API (old `gym`, a bare engine, a `with_img=` of its own), a thin Gymnasium env under `gym/` puts the contract in front of it (`gym/baba/`, `gym/crafter/`, `gym/vgdl/`, `gym/coom/`, `gym/baba_auto/`), and that is where any new one goes; the adapter never normalizes `reset`/`step` itself. Two rules for that env:
  - **Only the wrapper lives here.** The game's own code is a pip package, or a checkout in `external/<backend>` at the commit the README pins ("External checkouts"). The env reads that path by default and takes `repo=` for another; the pin is the README's.
  - **It is a plain RL env.** It follows the Gymnasium API and knows nothing about fMRI, scanners, phases, blocks, subjects or how it will be used; someone training an agent on it should find nothing odd. That vocabulary belongs to the adapter and the core.
- say in the module docstring what the env's action indices mean, so a config can write its `controls` (there is no default keyboard map: the config states all of it)
- produce an RGB frame for the screen (`render`)
- if the engine makes sound, hand over this step's PCM (`sound`; the contract is in `EnvAdapter.sound`, and `retro.py` is a two-line example)
- if the engine has a clock of its own, say how many steps per second are real speed (`native_fps`), read from the engine where it tells; the run reports the block's speed against it
- pull out the analysis-relevant variables (`capture`)

If you find yourself writing game rules, drawing a board, tracking a selection cursor, computing legal moves, or sequencing trials inside an adapter -> pause. That likely belongs in the environment package (upstream, a fork, or a thin `gymnasium.Wrapper` shipped with the env), where the model evaluation harness gets it too.

`adapters/vizdoom.py` is a good example: one small action wrapper, then a class with a handful of short methods. `baba.py` and `minihack.py` are equally good, smaller examples.

**Budget:** a new adapter should ideally be under ~150 lines, one file (no new subpackage). Over that, ask whether the extra code belongs upstream in the env.

## Rule 2: changes to core libraries are a last resort, and stay generic

Before editing a core file (any `humans/*.py`, any file under `config/`, `keymaps/`, `inputs/`, `outputs/`, `sync/` or `save/`, or `adapters/base.py`; see "The shape of the repo"), please try to solve the problem in your adapter. If you cannot:

- Keep it **additive and default-off**, so no existing backend changes behaviour.
- Keep it **nameless**: no `if backend == "rushhour"`, no game ids, no engine imports. This holds for the prose too -- a core file's comments and docstrings state the contract, they don't cite the backend that happens to use it.
- Prefer the **opt-in capability** pattern already in use: the adapter sets a flag or defines an optional method, and core reads it defensively.
- Say so in the PR description. A core change is the part a reviewer must read closely.

## Rule 3: write for the next *human* to read

- **Each method should ideally fit on one screen** (~40 lines). If it doesn't, extract a helper with a name that says what it does. `run._episode` and `_game` are at the upper limit already; let's try to not to expand them, if possible.
- **Stay within two levels of nesting.** Use guard clauses and early `return`/`continue` instead of `else` ladders — see `_poll_keys_until` and `make_keymap`.
- **Comments are short.** A module docstring is a few lines: what the file is, and why, if that is not obvious (why this backend and not COOM, what is deliberately not supported). A docstring or comment is one or two lines; a paragraph nobody reads is noise, and every sentence is one more thing that can go stale.
- **Code knows no folder layout.** A `.py` file takes the paths it is given and never builds, parses or names a folder under `configs/` (a backend's folder, `levels/`, `common/`), in code or in a comment. Moving or renaming config files must not require changing any `.py` file. The only exceptions are the roots, `configs/` and `configs/curricula/`, a team's `rigs/` and `subjects/` folders (a rig's site is the team whose `rigs/` holds it), and the task label, which is the path after `curricula/` in camelCase (`bids.task_label`).
- **A name says exactly what the thing is or does, in full words.** A reader who meets `_start(listed)`, `use(found)`, `require(needed)` or `_EVERY` mid-file has to go and read the body; `open_input_devices(input_device_names)`, `set_calibration(calibration_file)`, `require_calibrated_axes_for(required_controls)` and `_CONTROLS_OF_ALL_INPUT_DEVICES` he does not. So: no abbreviations (`input_device_names`, not `names`; `controls_of_input_devices`, not `controls_of`), no generic verbs (`use`, `start`, `handle_it`, `process`) and no vague nouns (`needed`, `listed`, `found`, `data`, `item`) where a specific word exists, and a method that checks or finds something says what it checks (`is_control_of_any_input_device`, `_curriculum_requires_controls_missing_from_rig`). The length is not a cost; the trip to the definition is. The same idea keeps the same word everywhere, from the JSON key to the field, the parameter, the local and the error message (`controls`, never `keys` in one place and `controls` in another), and two ideas never share a word.
- **Docstrings on public methods** in the existing Sphinx style (`:param:`, `:return:`, `:raises:`). Short private helpers can get a one-liner.
- **Comments explain the trap, not the code.** The good ones here record a fact you cannot see from the source: why MiniHack needs an explicit `seed(core=, disp=)`, why classic control tears down the shared pygame window.
- **A docstring describes its own subject, not its callers.** Say what the class or function *is* and what it guarantees, in terms a reader who has only this file can check. A docstring that instead recites the order some other module calls the methods in ("construct after X is built, this one after each reset, that one once at the end") couples the two: either side can change and the text becomes a lie that nothing catches, and the reader still does not know what the thing holds. Document each method's own contract — what it opens, what it writes, what it flushes — and let the call sequence live in the caller, the one place it is actually visible. The same holds across layers: a module's docstrings, comments and error messages name nothing above it -- no module, class, function, file, command or flag of a caller, no "the loop" or "for the manifest". An error message states the cause; the fix for each start-up error is in `docs/troubleshooting.md`, where it can name every layer.
- **Prose should not copy a value the code defines.** A string the user sees, a default, a field list, a key name is best written once, where the code uses it; comments, docstrings, error messages and READMEs should describe its role ("a heading with the title") rather than quote it. A copy is a second source of truth that nothing tests, and it goes stale the first time the value changes. Where an error message has to name the options, prefer building them from the code (`sorted(allowed)`) over a literal list. Quote a value only when a reader truly cannot act without it, and expect to keep the copy in sync by hand.
- **Describe the present, not the path to it.** Comments, docstrings, READMEs and config `##` comments state how things are, never what they replaced or what was considered: no "no longer", "instead of the old X", "there is no env var", "not submoduled". A reader who never saw the earlier iterations should not have to. The reasoning behind a change goes in the commit message; a rejected alternative is mentioned only when a reader would otherwise try it (a documented trap), and then as a fact, not a story.
- **Typed contracts in memory, dicts at the boundaries.** A dict is for data that crosses a serialization boundary: the curriculum JSON on the way in, a manifest or log line on the way out, a message on the writer queue. Anything handed between functions gets a frozen dataclass or a NamedTuple whose fields say what is there and what is optional (`RunConfig`, `RunProgress`, `GamePhase`, `EpisodeResult`, `AudioBlockLog`, `TriggerSettings`), with the conversion in one place on the type: a `from_dict` on the way in (`from_args` when the source is the parsed command line), a `record()` on the way out. A function that takes another module's parsed command line, or returns a dict whose keys are documented only in prose, is the thing to avoid.
- **How those types are written.** The name says what the thing is, and a type read straight off the command line or a JSON file ends in `Config` (`RunConfig`), never `Options`, `Settings` or `Args`. A boolean field starts with `is_` or `has_` (`is_turn_based`, `has_audio`), so a reader never wonders whether `audio` is a flag or the sound. A field with a closed set of string values is an `Enum` (`BlockMode`), so the options are in the code and not in a docstring. Two fields that are the same thing in two modes are one field (`duration` is the block's seconds in both of its modes). Fields that belong together sit together (`advance_on` next to `rewind_on`). The data classes go at the top of the file, under the constants, with their factory methods inside them: the shape of what a module passes around is the first thing a reader meets, and the parsing is never a loose function elsewhere.
- **Documentation: one fact in one place.** A fact lives on the page that owns it (a rig file's fields on `docs/rig/rig-file.md`, a backend's setup in its `configs/curricula/<backend>/common/README.md`), and other pages link to it. A page opens on its subject, never on a description of itself ("This page explains ..."). Instructions (a numbered step, a checklist item, the fix for an error) are Simplified Technical English: one action per sentence, imperative, fewer than 20 words; explanations are plain, concise English that reads well. In a how-to page the normal path comes first, and a caveat goes under a "When it fails" heading or in `docs/troubleshooting.md` (the message, then its fix), never between the steps. The words are those of the glossary, `docs/reference/glossary.md`. A new feature adds its line to `docs/overview/features.md`, and a change to a command or to the backends reruns `uv run python tools/docs_tables.py`; `tests/test_docs.py` checks the links, the menu, the generated parts, that every command a page shows parses, the length of instructions, the vocabulary, and that no page describes itself.
- **Paragraphs are single lines.** In Markdown, one paragraph, list item or quote is one line, however long: the viewer wraps it, and so does the editor's soft wrap. Only code blocks and tables have a layout of their own.
- `from __future__ import annotations`, type hints on signatures, `_private` for helpers, lines under ~100 chars. Otherwise, code should be self-explanatory.
- **Import heavy/optional deps lazily**, inside `_make` or inside `get_adapter`, so that installing one backend never requires the others. This is especially important when using outdated `gym` or `gym-retro` libraries, which result in dependency conflicts if imported globally.
- **No stray `print` in the frame loop.** Please make sure to remove any debugging logic before committing, to avoid code bloat and unnecessary latency.

## Rule 4: when something is wrong, stop -- never run with an invisible problem

The worst outcome this code can produce is not a crash. It is a session that runs to the end, looks fine, and turns out afterwards to have sent no triggers, opened the wrong port, ignored a config key, or quietly fallen back to something else: the participant's hour is gone and nobody knew. So:

- **Validate at start-up and raise, with the fix in the message**, before the participant screen (`humans/play.py` builds the triggers before the window for this reason). Don't catch an error to `sys.exit` politely, and don't catch one to continue.
- **One shape per input.** No `isinstance` branches that accept two config layouts, no `x or {}` / `.get(k) or []` that turn a wrong value into an empty one. Enforce the shape and say what was expected.
- **A default that changes what the recording gets is allowed only if it is visible**: on the console, where the experimenter reads it, and in the manifest; never on the participant's screen (see `Triggers.status()` / `triggers.defaulted`). A silent default is a bug.
- **Test switches announce themselves** (`--dummy-trigger` prints what it skips and lands in the manifest). Degrading gracefully is for the frame loop mid-session, not for set-up.

## Rule 5: build the smallest thing that reuses what is already there

- **Start from what is already recorded.** Before adding a file, a record or a module, check whether the log, the manifest, a savestate or an existing code path already holds what you need; usually the change is to read it, not to keep a second copy (resume needed no new record: the end state, elapsed time and episode count were already in `block_end`).
- **One mechanism per idea.** When features need the same thing -- resume, rewind and replay all start an episode from a saved state -- make one path (`initial_state`) serve them all, rather than a subsystem each with its own log lines and replay rules.
- **Build what was asked, then stop.** Alternative units, caps, extra menu entries and configurable timings each cost validation, docs and tests for good; ask first. A feature is cheap to add later and expensive to remove.
- **Use the seam that exists.** A new `EnvAdapter` hook or phase field is a core change (Rule 2); try `overlay()`, `block_extra()`, `info` or an env wrapper first.
- **Keep it off the hot path.** The hot path is the code that runs while a participant plays during imaging: `humans/play.py`, the `Run` and everything it calls. Every line there is one more thing that can slow a frame or break mid-session, so add to it only what the recording cannot do without. A tool that can run on its own -- measuring the rig, calibrating a controller, making a rig file, building a report from the logs -- is a command of its own that the run never imports, runs or offers (`neuroimagym rig`, `neuroimagym gamepad`); the run at most reads what such a tool filed, at start-up, and says when it is missing.
- **Agree the design before writing it.** For a change that touches the core, write the plan in a few lines and ask the questions only a human can answer (is this ever interleaved? should finishing end the level?). A conversation is cheaper than rewriting a branch.
- **Treat size as a warning.** If a feature passes a few hundred lines, or its docstring needs paragraphs to defend the design, stop and look for a simpler one: a long justification usually marks a design that fights the code around it.
- **Verify against a reference.** When porting or rewriting, run the old and new side by side on the same inputs; when saving and restoring, compare bytes. Keep the result in the commit message, not a check script in the repo.

## Adding a backend, testing it, opening the PR

The checklist for a new backend and the traps that make one look fine and replay wrong are the `add-backend` skill. The suite is `uv run pytest --changed` before every push and runs on every pull request marked ready for review (the `testing` skill; `tests/README.md`). A backend is not done until its block replays bit for bit in a second process: `uv run python -m tests.verify_replay --curriculum <config>` is the check, and the suite runs it on every backend it selects. The road from a branch to a merged PR, and what the description must say, is the `pull-request` skill.

A pull request is written for a reviewer who will check it by hand. Its title names the new behaviour, never the old one or how it was found. Its description says, each under its own heading: what happened before, why that was a problem, what happens now, why that solves it, how it was verified, and how a reviewer can see the before and the after for themselves, with the exact commands. Keep the before and the after in their own sections, so no sentence mixes the two.

## Widely accepted references

- [PEP 8 — Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [PEP 20 — The Zen of Python](https://peps.python.org/pep-0020/) ("Flat is better than nested", "Simple is better than complex", "Readability counts" — that's this document)
- [PEP 257 — Docstring Conventions](https://peps.python.org/pep-0257/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- [Hitchhiker's Guide to Python — Code Style](https://docs.python-guide.org/writing/style/)
- [Martin Fowler — Extract Function](https://refactoring.com/catalog/extractFunction.html)
- [Gymnasium Env API](https://gymnasium.farama.org/api/env/) — the contract every adapter presents to `run.py`
