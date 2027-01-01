"""``bids-from-block-logs``: the events tables of runs that kept no log of their own, read from
their manifest and their blocks' logs alone.

Such a run logged no flips and nothing read outside a game, so its table has no text screens and
no presses outside a game, and some cells are ``n/a``: each value written is the one the run's
own log would have given, except a block's onset and end, which are its phase's in the manifest.
The sidecar says so column by column. The tables go where ``bids-from-logs`` puts them; a run
that has a log of its own is left to that tool.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

from ..config.rig import RigConfig
from ..save.logging import EVENTS_FILENAME, RUN_EVENTS_FILENAME, read_lines
from .bids_from_logs import find_run_attempts
from .events_table import write_events_table
from .run_timeline import Block, Episode, Press, Screen, Timeline

#: What the sidecar adds to a column's description.
SIDECAR_NOTES = {
    "onset": "Read from the run's blocks' logs alone (it kept no log of its own): a block's onset "
             "is its phase's, from the manifest; text screens and presses outside a game were "
             "not logged and have no rows.",
    "duration": "n/a for a fixation and an episode, whose ends were not logged; a block's is its "
                "phase's, from the manifest.",
    "episode": "n/a for a press after its episode's last frame, whose end was not logged.",
    "frame": "n/a: the frames did not log which controls they were given.",
}


def main(argv: list[str] | None = None) -> None:
    """``bids-from-block-logs --rig <rig file> [--subject sub-..] [--out folder]``.

    :param argv: the command line; ``None`` reads the process's.
    """
    parser = argparse.ArgumentParser(description="Write the events table of each run that kept "
                                     "no log of its own, from its manifest and its blocks' logs.")
    parser.add_argument("--rig", required=True, help="the rig file: its data root holds the runs")
    parser.add_argument("--subject", help="convert this subject's runs only")
    parser.add_argument("--out", help="the dataset's folder (default: <data root>/bids)")
    args = parser.parse_args(argv)
    data_root = RigConfig.open(args.rig).data_root
    dataset_folder = args.out or os.path.join(data_root, "bids")
    written = 0
    for attempt in find_run_attempts(data_root, args.subject):
        if not attempt.has_started:
            print(f"skipped, never reached its trigger: {attempt.folder}", file=sys.stderr)
        elif has_run_log(attempt.folder):
            print(f"skipped, has a log of its own: {attempt.folder}", file=sys.stderr)
        else:
            write_block_logs_table(attempt.folder, os.path.join(
                dataset_folder, attempt.subject, attempt.session, "beh"))
            written += 1
    print(f"runs written: {written}, to {dataset_folder}")


def has_run_log(folder: str) -> bool:
    """Whether the run in ``folder`` kept a log of its own."""
    return any(os.path.exists(os.path.join(folder, name))
               for name in (RUN_EVENTS_FILENAME, EVENTS_FILENAME))


def write_block_logs_table(folder: str, table_folder: str) -> str:
    """Write the events table of the run in ``folder`` and its sidecar, with the notes.

    :param folder: the run's folder: its manifest and its blocks' logs, no log of its own.
    :param table_folder: the folder the two files go in, made if missing.
    :return: the table's path.
    """
    table = write_events_table(block_logs_timeline(folder), table_folder)
    sidecar_path = table[:-len(".tsv")] + ".json"
    sidecar = json.loads(Path(sidecar_path).read_text())
    for column, note in SIDECAR_NOTES.items():
        sidecar[column]["Description"] += " " + note
    Path(sidecar_path).write_text(json.dumps(sidecar, indent=2))
    return table


def block_logs_timeline(folder: str) -> Timeline:
    """The timeline of the run in ``folder``, from its manifest and its blocks' logs.

    :param folder: the run's folder: its ``manifest.json`` and ``block-*/events.jsonl``.
    :return: its timeline in seconds from the trigger: fixations and episodes without duration,
        the presses read in a game without frame, no text screens, marks or checks.
    """
    manifest = json.loads(Path(folder, "manifest.json").read_text())
    sync = manifest["rig"]["triggers"]["sync"]
    scanner_key = sync["key"] if sync["mode"] == "wait" else None
    block_lines = {Path(path).parent.name: read_lines(path) for path in
                   sorted(glob.glob(os.path.join(folder, "block-*", EVENTS_FILENAME)))}
    screens = [Screen(phase["onset"], None, "fixation", None, None)
               for phase in manifest["phases"] if phase["type"] == "fixation"]
    blocks, episodes, presses = [], [], []
    for phase in manifest["phases"]:
        lines = block_lines.get(phase.get("data_dir") or "")
        if phase["type"] != "game" or lines is None:
            continue
        has_ended = any(line["type"] == "block_end" for line in lines)
        blocks.append(Block(phase["data_dir"], phase["onset"],
                            phase["offset"] - phase["onset"] if has_ended else None,
                            phase["backend"], phase["game"],
                            sum(line["type"] == "frame" for line in lines), has_ended))
        block_episodes = _episodes(phase["data_dir"], lines)
        episodes += block_episodes
        presses += _presses(phase["data_dir"], lines, block_episodes, scanner_key)
    times = [line["run_time"] for lines in block_lines.values() for line in lines
             if "run_time" in line]
    times += [phase["offset"] for phase in manifest["phases"] if phase.get("offset") is not None]
    return Timeline(manifest["run"]["label"], max(times, default=0.0), screens, blocks,
                    episodes, presses, [])


def _episodes(block: str, lines: list[dict[str, Any]]) -> list[Episode]:
    """The block's episodes, each from its first frame's flip; their ends were not timed."""
    ends = {line["episode_id"]: line for line in lines if line["type"] == "episode_end"}
    return [Episode(block, line["episode_id"], line["flip_time"], None,
                    ends.get(line["episode_id"], {}).get("outcome"),
                    ends.get(line["episode_id"], {}).get("score"))
            for line in lines if line["type"] == "episode_start"]


def _presses(block: str, lines: list[dict[str, Any]], episodes: list[Episode],
             scanner_key: str | None) -> list[Press]:
    """The block's presses, each held until it was let go within the block."""
    last_frame_time = {line["episode_id"]: line["run_time"] for line in lines
                       if line["type"] == "frame"}
    presses: list[Press] = []
    open_presses: dict[str, int] = {}
    for line in lines:
        if line["type"] != "input_event":
            continue
        time = line["run_time"]
        if not line["down"]:
            if line["name"] in open_presses:
                index = open_presses.pop(line["name"])
                presses[index] = replace(presses[index], duration=time - presses[index].read_time)
            continue
        open_presses[line["name"]] = len(presses)
        presses.append(Press(line["name"], time, time, None, None, block,
                             _certain_episode_at(episodes, last_frame_time, time), None,
                             line["name"] == scanner_key))
    return presses


def _certain_episode_at(episodes: list[Episode], last_frame_time: dict[int, float],
                        time: float) -> int | None:
    """The episode playing at ``time`` when that is certain: between its first flip and its
    last frame. After its last frame its end, which was not timed, may have come first."""
    for episode in episodes:
        if episode.onset <= time <= last_frame_time.get(episode.episode, -1.0):
            return episode.episode
    return None
