"""The commands' names from before 0.2.0, kept so that a session script written then still plays.

Each old name (``fmri-play``, ``session-logger``...) runs the ``neuroimagym`` subcommand it
became, with the same command line, after one line on stderr that names the new command. A
script reads a command's stdout (``SES=$(fmri-ses ...)``, ``RECORDING=$(session-logger start
...)``), so nothing is added there.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

from . import cli

#: Each command of before 0.2.0, and the subcommand it became.
OLD_NAMES: dict[str, str] = {
    "fmri-play": "play",
    "rig-setup": "rig",
    "gamepad-calibration": "gamepad",
    "fmri-ses": "next-session",
    "session-logger": "record",
    "bids-from-logs": "parse-logs",
}


def main(argv: Sequence[str] | None = None, old_name: str | None = None) -> None:
    """Run the subcommand the old name became, with the rest of the command line.

    :param argv: the command line after the program's name; the process's by default.
    :param old_name: the old name; by default the one this process was started by.
    """
    old_name = Path(sys.argv[0]).stem if old_name is None else old_name
    if old_name not in OLD_NAMES:
        sys.exit(f"{cli.DISTRIBUTION_NAME}: {old_name!r} is not a command of before 0.2.0 "
                 f"({', '.join(OLD_NAMES)})")
    subcommand = OLD_NAMES[old_name]
    print(f"{old_name}: this command is now `nigym {subcommand}`, with the same options. The "
          f"old name still works, and a later version will remove it.", file=sys.stderr)
    cli.main([subcommand, *(sys.argv[1:] if argv is None else argv)])
