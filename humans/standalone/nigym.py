"""``nigym``, or ``neuroimagym`` in full: the command names of version 0.2.0, on this version.

In 0.2.0 the project is named neuroimagym and has one command, ``nigym``, with a subcommand per
tool. This module gives this version (0.1.0) that command: ``nigym <subcommand> [options]`` runs
the tool the subcommand names, with the rest of the command line. A session script or a
scheduler written for 0.2.0 (``nigym play ...``) then plays here too. Each tool takes the same
options under both names, and its own command (``fmri-play``, ``session-logger``...) is unchanged.

A tool is imported only when it is named, so a subcommand that opens no window and plays no
game loads neither.
"""

from __future__ import annotations

import importlib
import sys
from importlib.metadata import version
from pathlib import Path
from typing import NamedTuple, Sequence

#: This version's distribution: what ``--version`` prints.
DISTRIBUTION_NAME = "fmri-gym"
#: The names the command is installed under: the two of 0.2.0.
COMMAND_NAMES = ("neuroimagym", "nigym")


class Subcommand(NamedTuple):
    """A subcommand of 0.2.0: this version's tool that it runs, and what it does, in one line."""

    old_name: str
    module: str
    function: str
    summary: str


SUBCOMMANDS: dict[str, Subcommand] = {
    "play": Subcommand("fmri-play", "fmri_play", "main",
                       "play one run: a curriculum on a rig, for one participant"),
    "rig": Subcommand("rig-setup", "humans.standalone.rig_setup.cli", "main",
                      "make, check or change a rig file in a form; --measure measures the rig"),
    "gamepad": Subcommand("gamepad-calibration", "humans.standalone.gamepad_calibration", "main",
                          "calibrate the controller plugged in, see what it sends, tune its "
                          "sticks"),
    "next-session": Subcommand("fmri-ses", "humans.standalone.session_script", "fmri_ses_main",
                               "print a subject's next free session number, for a session "
                               "script"),
    "record": Subcommand("session-logger", "humans.standalone.session_logger", "main",
                         "record a session's input devices from the OS: start, mark, stop"),
    "parse-logs": Subcommand("bids-from-logs", "humans.standalone.bids_from_logs", "main",
                             "write a behavioural BIDS dataset, and each run's timeline, from "
                             "the runs' logs"),
    "parse-block-logs": Subcommand("bids-from-block-logs", "humans.standalone.bids_from_block_logs",
                                   "main", "write the events table of each run that kept no log "
                                   "of its own, from its blocks' logs"),
}


def command_name() -> str:
    """The name this process was started by, when it is one of :data:`COMMAND_NAMES`;
    ``nigym`` otherwise (``python -m``, a test)."""
    started_as = Path(sys.argv[0]).stem
    return started_as if started_as in COMMAND_NAMES else "nigym"


def main(argv: Sequence[str] | None = None) -> None:
    """Run the tool the subcommand names with the rest of the command line; list them without one.

    Nothing is added to what the tool prints: a script reads a command's stdout
    (``SES=$(nigym next-session ...)``, ``RECORDING=$(nigym record start ...)``).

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
    subcommand = SUBCOMMANDS[name]
    tool = getattr(importlib.import_module(subcommand.module), subcommand.function)
    # The tools of this version read the process's command line. argparse takes the name in
    # a usage line or an error from its first word: the command as it was started.
    sys.argv = [f"{command} {name}", *rest]
    tool()


def usage(command: str = "nigym") -> str:
    """The subcommands, one line each, and how to see one's options."""
    width = max(map(len, SUBCOMMANDS))
    lines = [f"usage: {command} <subcommand> [options]", "", "subcommands:"]
    lines += [f"  {name:<{width}}  {subcommand.summary}"
              for name, subcommand in SUBCOMMANDS.items()]
    lines += ["", f"The options of each: {command} <subcommand> --help",
              f"This is {DISTRIBUTION_NAME} {version(DISTRIBUTION_NAME)}: each subcommand runs "
              f"this version's command ({', '.join(s.old_name for s in SUBCOMMANDS.values())})."]
    return "\n".join(lines)


if __name__ == "__main__":
    main()
