# Contributing

This page says how to change NeuroimaGym: what to change where, and how to set up a checkout. It also gives the three checks before every push, and what a pull request says. The rules every change follows, by human contributors and coding agents alike, are in [`AGENTS.md`](https://github.com/hyruuk/neuroimagym/blob/main/AGENTS.md). Read it before you write code.

## What goes where

- **A lab's rigs and sessions**: its rig files and session scripts, in its team's folder ([The configs folder](../reference/configs-layout.md)). Commit and change them through pull requests, so that each change is reviewed and dated.
- **A curriculum** for a game a backend already plays: a file in `configs/curricula/<backend>/`, and its shared phase in `common/`. The test suite validates and plays it ([Curricula](../sessions/curricula.md)).
- **A new game engine**: a backend, by its checklist ([Adding a backend](add-a-backend.md)).
- **The code**: under the rules of `AGENTS.md`, and the layers of [Architecture](architecture.md).
- **A problem or an idea**: an issue on [GitHub](https://github.com/hyruuk/neuroimagym/issues). When a run is involved, add the run's manifest and the console's lines.

## Kinds of pages

The site has four kinds of page:

| kind | in the menu | what it holds |
|---|---|---|
| a tutorial | Get started | a first run, step by step |
| how-to pages | The rig, Curricula (Runs), Sessions | one task each: its steps and what the reader has at the end, with "When it fails" as the last section |
| reference pages | Reference, Curriculum format, the backends' pages | facts, tables and generated parts |
| explanation pages | Overview, How it works | why things are as they are |

One page has one kind. A how-to page opens with what it does and what the reader has at the end. The normal path comes first. A caveat goes under "When it fails", or in [Troubleshooting](../troubleshooting.md). A fact lives on the page that owns it, and other pages link to it.

`uv run python tools/docs_tables.py` writes the generated parts: the command reference, the backends table and the backends' pages. Each backend's page is a copy of the README beside its curricula. `tests/test_docs.py` checks the links, the menu, the generated parts and the commands shown. It also checks the length of sentences and the vocabulary.

A new page goes into the nav of `mkdocs.yml`, under its tab. Changes a reader must act on go into `CHANGELOG.md`.

## Set up a checkout

```bash
git clone --recursive https://github.com/hyruuk/neuroimagym
cd neuroimagym
uv sync --extra <backend> --extra gui
```

Name the extras of every backend the change touches. `uv sync` also installs the development tools, pytest, ruff and import-linter. Work on a branch off `main`. When the main checkout is in use, give the branch a git worktree of its own (`git worktree add ../neuroimagym-worktrees/<branch> -b <branch> main`). A new worktree needs its own `uv sync` and `git submodule update --init`.

## Before every push

```bash
uv run pytest --changed
uv run ruff check humans agents tests gym/*/tests
PYTHONPATH="$(printf '%s:' gym/*/)" uv run lint-imports
```

1. **The suite**, for the backends the branch touches, committed or not, against `origin/main`. A backend this machine cannot play is skipped, with the fix in the reason. A backend whose own files changed fails instead. If you cannot install it here, say so in the pull request. Let CI play it ([Tests and CI](testing.md)).
2. **The linter**, with the rules of `pyproject.toml`.
3. **Who imports whom**: the contracts of `pyproject.toml` that keep the layers apart ([Architecture](architecture.md#keeping-it-this-way)).

Then read every curriculum the branch touches, and each shared phase it includes. The controls the instructions name must be the ones the phase binds. Each must be bound to the index whose action, in its adapter, is the one the instructions name. No test checks it.

## The rules and the procedures

`AGENTS.md` holds the rules, and the shape of the repository:

1. The game's logic lives in its Gymnasium environment, never in the adapter ([Architecture](architecture.md#rule-1-the-game-lives-in-its-environment)).
2. A change to the core is a last resort: additive, off by default, and naming no backend.
3. Code is written for the next person to read it.
4. When something is wrong, the run stops, with the fix in its message, before the participant's screen.
5. Build the smallest thing that reuses what is already there.

The procedures are skills, one Markdown file each. Coding agents load them (Claude Code and Cursor from `.claude/skills/`, Codex from `.agents/skills/`). Human contributors read them as they are:

| skill | the procedure |
|---|---|
| [`testing`](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/testing/SKILL.md) | run the suite, read a failure, what CI runs |
| [`add-backend`](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/add-backend/SKILL.md) | the checklist of a new backend, and its traps |
| [`pull-request`](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/pull-request/SKILL.md) | from a branch to a merged pull request |
| [`controls-images`](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/controls-images/SKILL.md) | draw a game's controls image, and keep it in step with its curriculum |
| [`troubleshooting`](https://github.com/hyruuk/neuroimagym/blob/main/.claude/skills/troubleshooting/SKILL.md) | each error that stops a run, and its fix |

Claude Code reads `AGENTS.md` through `CLAUDE.md`; personal instructions go in `CLAUDE.local.md`, which git ignores.

## The documentation

The site is `docs/`, built by mkdocs from `mkdocs.yml`. Preview it with `uvx --with mkdocs-material --with mkdocs-print-site-plugin mkdocs serve`, and build its HTML and PDF versions with `./build_docs.sh`. Its rules are in `AGENTS.md` (Rule 3). One fact lives in one place, the normal path comes first, and the words are those of [Concepts](../overview/concepts.md).

Some of it is made by tools, so that it stays what the code gives:

| What | Made by | Rerun it after |
|---|---|---|
| the command reference and the backends table | `uv run python tools/docs_tables.py` | a change to a command's options, or to the backends |
| the figures, `docs/images/<name>.svg` | `uv run python tools/docs_images.py figures`, from their TikZ source, `docs/images/src/<name>.tex`; needs [Tectonic](https://tectonic-typesetting.github.io) and Poppler's `pdftocairo` | a change to a figure's source |
| the screenshots, `docs/images/screens/` | `uv run python tools/docs_images.py screens`, which plays a curriculum headless and opens the rig form unseen; needs the `gui` and `crafter` extras | a change to what the participant sees, or to the rig form |

`tests/test_docs.py` fails when a generated part is out of date. It also fails when no page shows an image, and when a figure has no source.

## A pull request

Its **title** names the behaviour the branch makes true. It is in the present tense ("A muted rig logs the game's sound"). It never names the old behaviour or how it was found. Its **description** is written for a reviewer who checks it by hand. It has six parts, each under its own heading:

1. **Before**: what the code did, observably: a file, a frame, a number.
2. **Why that was a problem**: what it cost a session or an analysis.
3. **Now**: what the code does, in the same terms, and the files changed. List a change to the core, and say that it is additive, off by default and nameless.
4. **Why that solves it**: the link from the change to the problem going away, and what it leaves alone.
5. **How it was verified**: what was run and what came out. Name the backends the suite could not play here, with its reason.
6. **See it yourself**: the exact commands a reviewer pastes to see the before and the after.

Open it as a draft while the work is not finished. CI runs nothing on a draft. The suite runs when you mark the pull request ready for review, and again at every push. A pull request that conflicts with `main` runs no check at all. The `pull-request` skill has the details.
