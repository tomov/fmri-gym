"""``neuroimagym next-session``: a subject's next free session number, the one command that
reads a number from the disk.

A session is a shell script with one ``neuroimagym play`` line per run, which any shell plays.
Its head takes the session number once, for all of its runs, so they land in one session: the
script's own argument, else ``SES=${1:-$(uv run neuroimagym next-session --subject "$SUBJECT"
--rig "$RIG")}``; giving the script a number resumes that session.
"""

from __future__ import annotations

import argparse
from typing import Sequence

from ..config.rig import RigConfig
from ..save import bids


def build_parser(prog: str | None = None) -> argparse.ArgumentParser:
    """The command line: whose session, and the rig whose data root holds the sessions."""
    p = argparse.ArgumentParser(
        prog=prog, description="Print a subject's next free BIDS session number (001, 002, ...).")
    p.add_argument("--subject", required=True, help="BIDS subject: sub-<letters/digits>")
    p.add_argument("--rig", required=True, help="the rig file whose data root holds the BIDS "
                   "tree, <root>/sub-XX/ses-NNN/")
    return p


def main(argv: Sequence[str] | None = None, prog: str | None = None) -> None:
    """Print the subject's next free session number under the rig's data root.

    :param argv: the command line; the process's by default.
    :param prog: the command's name in its usage line and errors.
    """
    args = build_parser(prog).parse_args(argv)
    root = RigConfig.open(args.rig).data_root
    print(f"{bids.next_session(root, bids.subject_label(args.subject)):03d}")
