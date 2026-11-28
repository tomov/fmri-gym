"""Write the parts of the documentation that the code defines, or check that they are current.

    uv run python tools/docs_tables.py           # write them
    uv run python tools/docs_tables.py --check   # exit 1, naming each part that is stale

A generated part sits between ``<!-- generated:<name> start -->`` and
``<!-- generated:<name> end -->`` in a Markdown file; what is outside the markers is written by
hand. The parts: every subcommand's ``--help`` (``docs/reference/cli.md``), and the table of
backends (``docs/backends/index.md``), from the test suite's list of backends.
"""

from __future__ import annotations

import argparse
import importlib
import os
import sys
from pathlib import Path
from typing import Callable

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))  # the suite's list of backends, tests/backends.py

from humans.standalone.cli import SUBCOMMANDS  # noqa: E402
from tests.backends import BACKENDS  # noqa: E402

#: The width help text is wrapped at, whatever the terminal, so every machine writes the same.
HELP_WIDTH = 100
#: Where a repository file is read on the web, for a page of the site that links to it.
REPOSITORY_FILES = "https://github.com/hyruuk/neuroimagym/blob/main/"


def cli_reference() -> str:
    """Each subcommand's ``--help``, and each of its own subcommands', as the command prints it."""
    os.environ["COLUMNS"] = str(HELP_WIDTH)
    # A folder built from the user's config home is shown as the variable, not as this machine's.
    os.environ["XDG_CONFIG_HOME"] = "$XDG_CONFIG_HOME"
    sections = []
    for name, subcommand in SUBCOMMANDS.items():
        parser = importlib.import_module(subcommand.module).build_parser(f"neuroimagym {name}")
        summary = subcommand.summary[0].upper() + subcommand.summary[1:]
        sections.append(f"## neuroimagym {name}\n\n{summary}.\n\n"
                        f"```text\n{parser.format_help().rstrip()}\n```")
        for action in parser._actions:
            if isinstance(action, argparse._SubParsersAction):
                sections += [f"### {sub.prog}\n\n```text\n{sub.format_help().rstrip()}\n```"
                             for sub in action.choices.values()]
    return "\n\n".join(sections)


def backend_table() -> str:
    """One row per backend: its extra, whether CI plays it, and its own documentation."""
    rows = ["| Backend | Extra | Played in CI | Its documentation |", "|---|---|---|---|"]
    for backend in BACKENDS.values():
        readme = _readme_of_backend(backend.name)
        extra = f"`{backend.extra}`" if backend.extra else "none: the core"
        played = "yes" if backend.ci is None else "no: " + backend.ci.replace("|", "/")
        rows.append(f"| `{backend.name}` | {extra} | {played} | "
                    f"[{_title_of(readme)}]({REPOSITORY_FILES}{readme.relative_to(REPO)}) |")
    return "\n".join(rows)


def _readme_of_backend(name: str) -> Path:
    folder = REPO / "configs" / "curricula" / name
    shared = folder / "common" / "README.md"
    return shared if shared.exists() else folder / "README.md"


def _title_of(readme: Path) -> str:
    return next(line[2:].strip() for line in readme.read_text().splitlines()
                if line.startswith("# "))


#: Each generated part: the file it is in, and what writes it.
PARTS: dict[str, tuple[str, Callable[[], str]]] = {
    "cli": ("docs/reference/cli.md", cli_reference),
    "backends": ("docs/backends/index.md", backend_table),
}


def main(argv: list[str] | None = None) -> None:
    """Write every generated part, or with ``--check`` name those that are stale."""
    parser = argparse.ArgumentParser(description="Write the documentation's generated parts.")
    parser.add_argument("--check", action="store_true",
                        help="write nothing; exit 1 if a part is not what the code gives")
    is_check = parser.parse_args(argv).check
    stale = [path for name, (path, write) in PARTS.items()
             if _update(REPO / path, name, write(), is_check)]
    if stale and is_check:
        sys.exit(f"out of date, run `uv run python tools/docs_tables.py`: {', '.join(stale)}")


def _update(page: Path, name: str, generated: str, is_check: bool) -> bool:
    """Put ``generated`` between the page's markers for ``name``; whether it changed."""
    start, end = f"<!-- generated:{name} start -->", f"<!-- generated:{name} end -->"
    text = page.read_text()
    if start not in text or end not in text:
        sys.exit(f"{page.relative_to(REPO)}: no {start} ... {end} markers")
    before, rest = text.split(start, 1)
    after = rest.split(end, 1)[1]
    updated = f"{before}{start}\n{generated}\n{end}{after}"
    if updated != text and not is_check:
        page.write_text(updated)
    return updated != text


if __name__ == "__main__":
    main()
