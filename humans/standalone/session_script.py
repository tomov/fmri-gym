"""``fmri-ses``: a subject's next free session number, the one command that reads a number
from the disk.

A session is a shell script with one ``fmri-play`` line per run, which any shell plays.
Its head takes the session number once, for all of its runs, so they land in one
session: the script's own argument, else ``SES=${1:-$(uv run fmri-ses --subject
"$SUBJECT" --rig "$RIG")}``; giving the script a number resumes that session.
"""

from __future__ import annotations

import argparse

from ..config.rig import RigConfig
from ..save import bids


def fmri_ses_main() -> None:
    """``fmri-ses``: print the subject's next free session number under the rig's data root."""
    p = argparse.ArgumentParser(
        description="Print a subject's next free BIDS session number (001, 002, ...).")
    p.add_argument("--subject", required=True, help="BIDS subject: sub-<letters/digits>")
    p.add_argument("--rig", required=True, help="the rig file whose data root holds the BIDS "
                   "tree, <root>/sub-XX/ses-NNN/")
    args = p.parse_args()
    root = RigConfig.open(args.rig).data_root
    print(f"{bids.next_session(root, bids.subject_label(args.subject)):03d}")
