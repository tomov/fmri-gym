"""The documentation: its links lead somewhere, every page is in the site's menu, every image is
shown and every figure has its source, it names no command or project name of the past, its
generated parts are current, and every ``neuroimagym`` command it shows parses.

Engine-free: nothing is built and no game is imported; the commands are parsed by each tool's
own parser, which builds nothing else.
"""

from __future__ import annotations

import ast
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
DOCUMENTS = [*PAGES, REPO / "README.md", REPO / "CHANGELOG.md"]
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


#: Simplified Technical English (ASD-STE100), which instructions follow: a sentence of a step has
#: fewer words than this. Explanations are plain English, of any length that reads well.
MAX_WORDS_IN_A_SENTENCE = 20
#: An instruction: a numbered step, or an item of a checklist.
_INSTRUCTION = re.compile(r"^\s*(?:\d+\.|[-*+] \[[ xX]\])\s")
#: A page describing itself instead of its subject: "This page explains ...", "At the end you have ...".
_ABOUT_ITSELF = re.compile(r"(?:^|[.!?:]\s+|^[-*+]\s+|^\d+\.\s+)This (?:page|section)\b|"
                           r"\bthis (?:page|section) (?:explains|shows|walks|lists|says|covers|"
                           r"describes|tells|gives|compares)\b|\bAt the end,? you have\b")
#: One term per concept (docs/reference/glossary.md): the words the prose does not use instead.
WORDS_FOR_ANOTHER_TERM = {"participant": r"\b(subjects?|users?|people)\b", "rig": r"\bsetups?\b"}
_FRONT_MATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
_CODE_SPAN = re.compile(r"`[^`]*`")
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z`(\[*\"'])")
_NOT_AN_END = re.compile(r"\b(e\.g|i\.e|vs|etc|cf|approx)\.")
_LIST_MARK = re.compile(r"^(?:[-*+]|\d+\.)\s+(?:\[[ xX]\]\s+)?")


def _prose(document: Path, with_headings: bool = False) -> list[tuple[int, str]]:
    """The document's prose lines, numbered: outside code blocks, generated parts and the
    front matter; not tables, HTML, pictures, rules and admonition titles, nor headings unless
    ``with_headings``."""
    text = _FRONT_MATTER.sub(lambda m: "\n" * m.group(0).count("\n"), document.read_text())
    lines, in_code, in_generated = [], False, False
    for number, line in enumerate(text.split("\n"), 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if stripped.startswith("<!-- generated:") and stripped.endswith("start -->"):
            in_generated = True
        if in_generated:
            in_generated = not stripped.endswith("end -->")
            continue
        skipped = ("|", "<", "![", "---", "!!!", "???") + (() if with_headings else ("#",))
        if in_code or not stripped or stripped.startswith(skipped):
            continue
        lines.append((number, line))
    return lines


def _sentences(line: str) -> list[str]:
    """The sentences of a prose line, each code span and link target counted as one word."""
    text = _LIST_MARK.sub("", line.strip().lstrip("> "))
    text = _LINK.sub("]", _CODE_SPAN.sub("CODE", text)).replace("**", "")
    text = _NOT_AN_END.sub(r"\1", text)
    return [sentence for sentence in _SENTENCE_END.split(text) if sentence.strip()]


@pytest.mark.parametrize("document", DOCUMENTS, ids=[str(d.relative_to(REPO)) for d in DOCUMENTS])
def test_every_instruction_is_short(document):
    """A step or a checklist item is Simplified Technical English: each of its sentences has
    fewer than MAX_WORDS_IN_A_SENTENCE words."""
    long = [f"{number}: {sentence[:80]}" for number, line in _prose(document)
            if _INSTRUCTION.match(line) for sentence in _sentences(line)
            if len(sentence.split()) >= MAX_WORDS_IN_A_SENTENCE]
    assert not long, (f"{document.relative_to(REPO)}: {len(long)} instruction sentences of "
                      f"{MAX_WORDS_IN_A_SENTENCE} words or more, e.g. {long[:3]}")


@pytest.mark.parametrize("document", DOCUMENTS, ids=[str(d.relative_to(REPO)) for d in DOCUMENTS])
def test_a_page_talks_about_its_subject_not_about_itself(document):
    found = [f"{number}: {line.strip()[:80]}" for number, line in _prose(document)
             if _ABOUT_ITSELF.search(line)]
    assert not found, f"{document.relative_to(REPO)}: {found[:5]}"


@pytest.mark.parametrize("document", DOCUMENTS, ids=[str(d.relative_to(REPO)) for d in DOCUMENTS])
def test_one_term_per_concept(document):
    """The prose keeps the vocabulary of docs/reference/glossary.md: no synonym for a term."""
    found = [f"{number}: {term}, not {match.group(0)!r}"
             for number, line in _prose(document, with_headings=True)
             for term, words in WORDS_FOR_ANOTHER_TERM.items()
             for match in [re.search(words, _LINK.sub("]", _CODE_SPAN.sub("", line)), re.I)]
             if match]
    assert not found, f"{document.relative_to(REPO)}: {found[:5]}"


@pytest.mark.parametrize("document", DOCUMENTS, ids=[str(d.relative_to(REPO)) for d in DOCUMENTS])
def test_a_paragraph_is_one_line(document):
    """A paragraph is one line, however long: the viewer wraps it (AGENTS.md)."""
    prose = dict(_prose(document))
    wrapped = [number for number in prose
               if number + 1 in prose and re.match(r"[A-Za-z*_\"'(]", prose[number])
               and re.match(r"[A-Za-z*_\"'(]", prose[number + 1])]
    assert not wrapped, f"{document.relative_to(REPO)}: paragraphs wrapped at lines {wrapped[:5]}"


def _keys_of_the_tables_under(page: Path, heading: str) -> set[str]:
    """The keys (in backticks) of the first cell of each row of the tables under ``heading``."""
    section = page.read_text().split(f"\n{heading}\n", 1)[1].split("\n## ", 1)[0]
    return {key for line in section.splitlines() if line.startswith("| `")
            for key in re.findall(r"`([a-z_.]+)`", line.split("|")[1])}


def test_the_rig_file_page_names_every_key_of_a_rig_file_and_only_those():
    from humans.config import rig
    page = DOCS / "rig" / "rig-file.md"
    settings = _keys_of_the_tables_under(page, "## The settings")
    assert _keys_of_the_tables_under(page, "## The notes") == set(rig.FIELDS)
    assert {key.split(".")[0] for key in settings} == set(rig.DEFAULTS)
    # A rig file's "screen" takes its defaults' keys and "geometry" (rig.screen_problems).
    assert {key.split(".", 1)[1] for key in settings if key.startswith("screen.")} == {
        *rig.DEFAULTS["screen"], "geometry"}


#: Messages of other programs, which Troubleshooting quotes as they print them.
OTHER_PROGRAMS = ("OSError: PortAudio library not found", "pip install -e .",
                  "the following arguments are required")
#: What a quoted message shows where the program fills a value in: <a placeholder>, [a list],
#: an aside with "...", '...', a quoted name, N, a time, a number.
_FILLED_IN = re.compile(r"<[^>]+>|\[[^\]]*\]|\([^)]*\.\.\.[^)]*\)|\.\.\.|…|'[^']*'|\"[^\"]*\"|"
                        r"\bN\b|HH:MM:SS|\b\d+\b")


def _string_literals_of_the_program() -> str:
    """Every string literal of the program's code, each f-string's expressions cut out."""
    parts = []
    for path in [*REPO.glob("humans/**/*.py"), *REPO.glob("gym/*/*/*.py"),
                 *REPO.glob("agents/**/*.py")]:
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.JoinedStr):
                parts.append("\0".join(value.value if isinstance(value, ast.Constant) else ""
                                       for value in node.values))
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                parts.append(node.value)
    return "\n".join(parts)


def test_every_message_troubleshooting_quotes_is_one_the_program_prints():
    """A quoted message is found by its words in the code: every run of three words or more
    between the values the program fills in, and the tool it starts with."""
    code = _string_literals_of_the_program()
    messages = re.findall(r"^- \*\*`([^`]+)`", (DOCS / "troubleshooting.md").read_text(), re.M)
    unprinted = []
    for message in messages:
        if message.startswith(OTHER_PROGRAMS):
            continue
        runs_of_words = [part.strip(" .,;:'()") for piece in _FILLED_IN.split(message)
                         for part in piece.split(": ")]
        runs_of_words = [run for run in runs_of_words if len(run.split()) >= 3]
        tool = re.match(r"(nigym|neuroimagym) [a-z-]+:", message)
        lost = [run for run in runs_of_words + ([tool.group(0)] if tool else []) if run not in code]
        if lost:
            unprinted.append(f"{message[:60]}: {lost[0]!r}")
    assert not unprinted, unprinted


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
