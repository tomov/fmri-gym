# Contributing

This page says how to change NeuroimaGym: what to change where, how to set a checkout up for it, the three checks before every push, and what a pull request says. The rules every change follows, by people and coding agents alike, are in [`AGENTS.md`](https://github.com/hyruuk/neuroimagym/blob/main/AGENTS.md); read it before writing code.

## What goes where

- **A lab's rigs and sessions**: its rig files and session scripts, in its team's folder ([The configs folder](../reference/configs-layout.md)), committed and changed through pull requests, so that each change is reviewed and dated.
- **A curriculum** for a game a backend already plays: a file in `configs/curricula/<backend>/`, its shared phase in `common/`, which the test suite validates and plays ([Curricula](../sessions/curricula.md)).
- **A new game engine**: a backend, by its checklist ([Adding a backend](add-a-backend.md)).
- **The code**: under the rules of `AGENTS.md`, and the layers of [Architecture](architecture.md).
- **A problem or an idea**: an issue on [GitHub](https://github.com/hyruuk/neuroimagym/issues), with the run's manifest and the console's lines when a run is involved.

## Set up a checkout

```bash
git clone --recursive https://github.com/hyruuk/neuroimagym
cd neuroimagym
uv sync --extra <backend> --extra gui
```

Name the extras of every backend the change touches. `uv sync` also installs the development tools, pytest, ruff and import-linter. Work on a branch off `main`, in a git worktree of its own when the main checkout is in use (`git worktree add ../neuroimagym-worktrees/<branch> -b <branch> main`); a new worktree needs its own `uv sync` and `git submodule update --init`.

## Before every push

```bash
uv run pytest --changed
uv run ruff check humans agents tests gym/*/tests
PYTHONPATH="$(printf '%s:' gym/*/)" uv run lint-imports
```

1. **The suite**, for the backends the branch touches, committed or not, against `origin/main`. A backend this machine cannot play is skipped, with the fix in the reason; one whose own files changed fails instead. If it cannot be installed here, say so in the pull request and let CI play it ([Tests and CI](testing.md)).
2. **The linter**, with the rules of `pyproject.toml`.
3. **Who imports whom**: the contracts of `pyproject.toml` that keep the layers apart ([Architecture](architecture.md#keeping-it-this-way)).

Then read every curriculum the branch touches, and each shared phase it includes: the controls the instructions name must be the ones the phase binds, each to the action its adapter gives that index. No test checks it.

## The rules and the procedures

`AGENTS.md` holds the rules, and the shape of the repository:

1. The game's logic lives in its Gymnasium environment, never in the adapter ([Architecture](architecture.md#rule-1-the-game-lives-in-its-environment)).
2. A change to the core is a last resort: additive, off by default, and naming no backend.
3. Code is written for the next person to read it.
4. When something is wrong, the run stops, with the fix in its message, before the participant's screen.
5. Build the smallest thing that reuses what is already there.

The procedures are skills, one Markdown file each, which coding agents load (Claude Code and Cursor from `.claude/skills/`, Codex from `.agents/skills/`) and people read as they are:

| skill | the procedure |
|---|---|
| [`testing`](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/testing/SKILL.md) | run the suite, read a failure, what CI runs |
| [`add-backend`](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/add-backend/SKILL.md) | the checklist of a new backend, and its traps |
| [`pull-request`](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/pull-request/SKILL.md) | from a branch to a merged pull request |
| [`controls-images`](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/controls-images/SKILL.md) | draw a game's controls image, and keep it in step with its curriculum |
| [`troubleshooting`](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/troubleshooting/SKILL.md) | each error that stops a run, and its fix |

Claude Code reads `AGENTS.md` through `CLAUDE.md`; personal instructions go in `CLAUDE.local.md`, which git ignores.

## The documentation

The site is `docs/`, built by mkdocs from `mkdocs.yml`. Preview it with `uvx --with mkdocs-material --with mkdocs-print-site-plugin mkdocs serve`, and build its HTML and PDF versions with `./build_docs.sh`. Its rules are in `AGENTS.md` (Rule 3): one fact in one place, the normal path first, the words of [Concepts](../overview/concepts.md).

Some of it is made by tools, so that it stays what the code gives:

| What | Made by | Rerun it after |
|---|---|---|
| the command reference and the backends table | `uv run python tools/docs_tables.py` | a change to a command's options, or to the backends |
| the figures, `docs/images/<name>.svg` | `uv run python tools/docs_images.py figures`, from their TikZ source, `docs/images/src/<name>.tex`; needs [Tectonic](https://tectonic-typesetting.github.io) and Poppler's `pdftocairo` | a change to a figure's source |
| the screenshots, `docs/images/screens/` | `uv run python tools/docs_images.py screens`, which plays a curriculum headless and opens the rig form unseen; needs the `gui` and `crafter` extras | a change to what the participant sees, or to the rig form |

`tests/test_docs.py` fails when a generated part is out of date, when an image is shown on no page, and when a figure has no source.

## A pull request

Its **title** names the behaviour the branch makes true, in the present tense ("A muted rig logs the game's sound"), never the old behaviour or how it was found. Its **description** is written for a reviewer who checks it by hand, in six parts, each under its own heading:

1. **Before**: what the code did, observably: a file, a frame, a number.
2. **Why that was a problem**: what it cost a session or an analysis.
3. **Now**: what the code does, in the same terms, and the files changed; a change to the core is listed and said to be additive, off by default and nameless.
4. **Why that solves it**: the link from the change to the problem going away, and what it leaves alone.
5. **How it was verified**: what was run and what came out, and the backends the suite could not play here, with its reason.
6. **See it yourself**: the exact commands a reviewer pastes to see the before and the after.

Open it as a draft while the work is in flux: CI runs nothing on a draft, and the suite runs when it is marked ready for review, and again at every push. A pull request that conflicts with `main` runs no check at all. The `pull-request` skill has the details.
