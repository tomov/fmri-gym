"""``nigym``, or ``neuroimagym`` in full: one command, a subcommand per tool.

``nigym <subcommand> [options]`` runs the tool with the rest of the command line, and the
tool's usage line and errors name it as it was started, ``nigym <subcommand>`` or
``neuroimagym <subcommand>``. A tool is imported only when it is named, so a subcommand that
opens no window and plays no game loads neither.
"""

from __future__ import annotations

import importlib
import sys
from importlib.metadata import version
from pathlib import Path
from typing import NamedTuple, Sequence

from ..save.provenance import DISTRIBUTION_NAME

#: The names the command is installed under: the distribution's, and a shorter one.
COMMAND_NAMES = (DISTRIBUTION_NAME, "nigym")


def command_name() -> str:
    """The name this process was started by, when it is one of :data:`COMMAND_NAMES`; the
    distribution's otherwise (``python -m``, a test)."""
    started_as = Path(sys.argv[0]).stem
    return started_as if started_as in COMMAND_NAMES else DISTRIBUTION_NAME


class Subcommand(NamedTuple):
    """A tool: the module whose ``main(argv, prog)`` runs it, and what it does, in one line."""

    module: str
    summary: str


SUBCOMMANDS: dict[str, Subcommand] = {
    "play": Subcommand("humans.play",
                       "play one run: a curriculum on a rig, for one participant"),
    "rig": Subcommand("humans.standalone.rig_setup.cli",
                      "make, check or change a rig file in a form; --measure measures the rig"),
    "gamepad": Subcommand("humans.standalone.gamepad_calibration",
                          "calibrate the controller plugged in, see what it sends, tune its "
                          "sticks"),
    "next-session": Subcommand("humans.standalone.next_session",
                               "print a subject's next free session number, for a session "
                               "script"),
    "record": Subcommand("humans.standalone.session_logger",
                         "record a session's input devices from the OS: start, mark, stop"),
    "parse-logs": Subcommand("humans.standalone.bids_from_logs",
                             "write a behavioural BIDS dataset, and each run's timeline, from "
                             "the runs' logs"),
}


def main(argv: Sequence[str] | None = None) -> None:
    """Run the subcommand the command line names with the rest of it; list them without one.

    :param argv: the command line after the program's name; the process's by default.
    """
    words = list(sys.argv[1:] if argv is None else argv)
    command = command_name()
    if not words or words[0] in ("-h", "--help"):
        print(usage(command))
        sys.exit(0 if words else 2)
    if words[0] == "--version":
        print(f"{DISTRIBUTION_NAME} {version(DISTRIBUTION_NAME)}")
        return
    name, *rest = words
    if name not in SUBCOMMANDS:
        print(f"{command}: no subcommand {name!r}\n\n{usage(command)}", file=sys.stderr)
        sys.exit(2)
    tool = importlib.import_module(SUBCOMMANDS[name].module)
    tool.main(rest, prog=f"{command} {name}")


def usage(command: str = DISTRIBUTION_NAME) -> str:
    """The subcommands, one line each, and how to see one's options."""
    width = max(map(len, SUBCOMMANDS))
    lines = [f"usage: {command} <subcommand> [options]", "", "subcommands:"]
    lines += [f"  {name:<{width}}  {subcommand.summary}"
              for name, subcommand in SUBCOMMANDS.items()]
    lines += ["", f"The options of each: {command} <subcommand> --help"]
    return "\n".join(lines)
