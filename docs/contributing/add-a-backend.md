# Adding a backend

This page outlines how to add a game engine as a backend. It also says how to check that its blocks replay. The full checklist is the [`add-backend` skill](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/add-backend/SKILL.md). The skill also lists the traps that make a backend look fine and replay wrong. Follow it step by step. Read rule 1 of [`AGENTS.md`](https://github.com/hyruuk/neuroimagym/blob/main/AGENTS.md) first ([Architecture](architecture.md#rule-1-the-game-lives-in-its-environment)): it decides where every line goes.

## Steps

1. **Check that no backend plays the game already.** `ale` takes any Atari ROM, `retro` any game stable-retro integrates, `gym` any registered Gymnasium environment, `vizdoom` any Doom scenario. If one does, the game needs only a curriculum.
2. **Give the game a Gymnasium environment** if it has none, or a rough one. Make it a small package under `gym/<game>/`, listed in `[tool.uv.sources]` of `pyproject.toml`. It wraps the game, which stays a pip package or a checkout under `external/`. It knows nothing of scanners or participants.
3. **Write the adapter**, `humans/adapters/<backend>.py`. Start with a module docstring that says what the engine is and what its action indices mean. Then write an `EnvAdapter` subclass that overrides only the hooks the engine needs. Keep it in one file, ideally under about 150 lines. Constructor options come from the phase's `env_kwargs`. Register it with a lazily imported branch in `humans/adapters/__init__.py`.
4. **Write its curricula**: `configs/curricula/<backend>/levels/<game>.json`, a shared phase in `common/`, and `common/README.md`. The README says how to set up the backend and what its indices mean.
5. **Add its extra** to `pyproject.toml` (and to `dbp` or `all` where it belongs), then `uv lock`.
6. **Add its row** to `tests/backends.py`, and to the CI workflow's matrix unless a hosted runner cannot play it. The suite fails until the row exists ([Tests and CI](testing.md)).
7. **Add its engine and its `gym/` package to the import contracts** of `pyproject.toml` ([Keeping it this way](architecture.md#keeping-it-this-way)).

## Check it

```bash
uv run pytest --backend <backend>
uv run nigym play --rig configs/examples/rigs/laptop.json --curriculum configs/curricula/<backend>/levels/<game>.json --subject sub-test --ses 1 --run 1 --dummy-trigger
uv run python -m tests.verify_replay --curriculum configs/curricula/<backend>/levels/<game>.json
```

The suite plays the backend through its checks. **Playable**: the adapter builds, steps, renders, captures and sounds as the seam requires. **Recorded**: a block played by the random policy has the log's shape. **Replays**: that block, rebuilt in a second process, matches bit for bit. **Runs**: the real loop plays it headless. **Resumes**: a second run with `--resume` carries the stopped episode on. Then play it yourself, and read every screen the participant will read.

**A backend is not done until its blocks replay.** `tests.verify_replay` records the curriculum's game blocks with the random policy, without a window. Then it rebuilds every frame in a second Python process, under another `PYTHONHASHSEED`. It compares the pixels, the logged variables, the rewards, the episodes' ends and each frame's sound, bit for bit. Last, it restores every savestate and plays on from it. A second process exposes the usual cause: an order that holds for the life of one interpreter. The order of a `set` is an example. `--max-frames` and `--n-episodes` size the recording. `--check <run folder>` replays a run that was played. [Replay and savestates](../data/replay.md) says how a block is rebuilt.

Then lint, check the imports, and open the pull request ([Contributing](index.md)).
