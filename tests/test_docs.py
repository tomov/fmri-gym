"""The documentation: its links lead somewhere, every page is in the site's menu, every image is
shown and every figure has its source, it names no command or project name of the past, its
generated parts are current, and every ``neuroimagym`` command it shows parses.

Engine-free: nothing is built and no game is imported; the commands are parsed by each tool's
own parser, which builds nothing else.
"""

from __future__ import annotations

import importlib
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

from humans.standalone.cli import SUBCOMMANDS

REPO = Path(__file__).resolve().parent.parent
DOCS = REPO / "docs"
PAGES = sorted(DOCS.rglob("*.md"))
#: The Markdown a reader meets: the site's pages and the repository's front door.
DOCUMENTS = [*PAGES, REPO / "README.md"]
#: Names from before 0.2.0, which a document mentions only to say what they became.
FORMER_NAMES = re.compile(r"fmri-play|fmri-ses|rig-setup|gamepad-calibration|session-logger|"
                          r"bids-from-logs|session-editor|fmri-gym|fmri_gym")
#: How a line that mentions a former name says it is about the rename.
ABOUT_THE_RENAME = re.compile(r"[Rr]enamed from|before 0\.2\.0|before version 0\.2\.0")
_LINK = re.compile(r"\]\(([^)\s]+)\)")
_URL = re.compile(r"https?://\S+")
_FENCE = re.compile(r"^```(\w*)\n(.*?)^```", re.MULTILINE | re.DOTALL)


def _relative_links(document: Path) -> list[str]:
    """The targets of the document's Markdown links, outside its code blocks, that point at
    another file of the repo."""
    targets = []
    for target in _LINK.findall(_FENCE.sub("", document.read_text())):
        path = target.split("#")[0]
        if path and not re.match(r"[a-z]+:", path):
            targets.append(path)
    return targets


@pytest.mark.parametrize("document", DOCUMENTS, ids=[str(d.relative_to(REPO)) for d in DOCUMENTS])
def test_every_relative_link_leads_to_a_file(document):
    missing = [link for link in _relative_links(document)
               if not (document.parent / link).exists()]
    assert not missing, f"{document.relative_to(REPO)} links to files that do not exist: {missing}"


def test_every_image_is_shown_on_a_page():
    shown = {(page.parent / link).resolve() for page in PAGES for link in _relative_links(page)}
    images = [path for path in (DOCS / "images").rglob("*") if path.suffix in (".svg", ".png")]
    unshown = [str(image.relative_to(DOCS)) for image in images if image.resolve() not in shown]
    assert not unshown, f"images no page shows: {unshown}"


def test_every_figure_has_its_source():
    """A figure is made from ``docs/images/src/<name>.tex`` (``tools/docs_images.py``)."""
    sourceless = [figure.name for figure in (DOCS / "images").glob("*.svg")
                  if not (DOCS / "images" / "src" / f"{figure.stem}.tex").exists()]
    assert not sourceless, f"figures without docs/images/src/<name>.tex: {sourceless}"


def test_every_page_is_in_the_site_menu():
    menu = set(re.findall(r"([\w./-]+\.md)\s*$", (REPO / "mkdocs.yml").read_text(), re.MULTILINE))
    pages = {str(page.relative_to(DOCS)) for page in PAGES}
    assert pages - menu == set(), "pages missing from mkdocs.yml's nav"
    assert menu - pages == set(), "mkdocs.yml's nav names pages that do not exist"


def _lines_that_mention_a_former_name_without_saying_what_it_became(document: Path) -> list[str]:
    """A line is about the rename when it says so, or when it is a row of a table whose header
    says so. An address is not a mention: a clone from before the rename, an issue of upstream."""
    stale, in_a_table_about_the_rename = [], False
    for line in document.read_text().splitlines():
        is_a_table_row = line.lstrip("> ").startswith("|")
        if is_a_table_row and ABOUT_THE_RENAME.search(line):
            in_a_table_about_the_rename = True
        elif not is_a_table_row:
            in_a_table_about_the_rename = False
        about_the_rename = in_a_table_about_the_rename or ABOUT_THE_RENAME.search(line)
        if FORMER_NAMES.search(_URL.sub("", line)) and not about_the_rename:
            stale.append(line)
    return stale


@pytest.mark.parametrize("document", DOCUMENTS, ids=[str(d.relative_to(REPO)) for d in DOCUMENTS])
def test_a_former_name_is_mentioned_only_to_say_what_it_became(document):
    stale = _lines_that_mention_a_former_name_without_saying_what_it_became(document)
    assert not stale, f"{document.relative_to(REPO)}: {stale}"


#: A link into the repository: a README beside the curricula, a source file, a page.
_REPOSITORY_LINK = re.compile(r"https://github\.com/(?:tomov|hyruuk)/(?:fmri-gym|neuroimagym)/blob/main/")


def test_every_link_into_the_repository_shares_one_address():
    """Every link into the repository starts with tools/docs_tables.py's REPOSITORY_FILES, so
    that moving the repository (the fork today, tomov's once it is neuroimagym) is one
    constant and one substitution."""
    tool = (REPO / "tools" / "docs_tables.py").read_text()
    address = re.search(r'^REPOSITORY_FILES = "([^"]+)"', tool, re.MULTILINE)[1]
    assert _REPOSITORY_LINK.fullmatch(address), address
    documents = [*DOCUMENTS, *sorted((REPO / "configs").rglob("README.md"))]
    elsewhere = {f"{d.relative_to(REPO)}: {link}" for d in documents
                 for link in _REPOSITORY_LINK.findall(d.read_text()) if link != address}
    assert not elsewhere, sorted(elsewhere)


def test_the_generated_parts_are_what_the_code_gives():
    checked = subprocess.run([sys.executable, str(REPO / "tools" / "docs_tables.py"), "--check"],
                             capture_output=True, text=True, cwd=REPO)
    assert checked.returncode == 0, checked.stderr


def _commands_shown(document: Path) -> list[list[str]]:
    """Every ``nigym`` or ``neuroimagym`` command in the document's shell code blocks, as words, with
    placeholders (``<team>``) and variables (``$SES``) given values a parser accepts."""
    commands = []
    for language, block in _FENCE.findall(document.read_text()):
        if language not in ("bash", "sh", "shell", ""):
            continue
        for line in block.replace("\\\n", " ").splitlines():
            if not re.search(r"\b(nigym|neuroimagym) ", line) or "..." in line or "…" in line:
                continue
            line = re.sub(r"<[^>]+>", "1", line)  # a value any option takes, a number included
            line = re.sub(r"\$\{?\w+\}?|\$\$", "1", line)
            line = re.sub(r"\$\(|[()}]", " ", line)  # a command substituted in a script's head
            words = shlex.split(line, comments=True)
            command = [i for i, word in enumerate(words) if word in ("nigym", "neuroimagym")]
            if command:
                commands.append(words[command[0] + 1:])
    return commands


@pytest.mark.parametrize("document", DOCUMENTS, ids=[str(d.relative_to(REPO)) for d in DOCUMENTS])
def test_every_command_shown_parses(document):
    for words in _commands_shown(document):
        if not words or words[0].startswith("-"):
            continue
        name, *rest = words
        assert name in SUBCOMMANDS, f"{document.relative_to(REPO)}: no subcommand {name!r}"
        tool = importlib.import_module(SUBCOMMANDS[name].module)
        try:
            tool.build_parser(f"neuroimagym {name}").parse_args(rest)
        except SystemExit as exit_:
            assert exit_.code == 0, f"{document.relative_to(REPO)}: neuroimagym {name} {rest}"
