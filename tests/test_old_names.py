"""The commands' names from before 0.2.0 still run: each one the subcommand it became, with
the same command line, and with nothing added to what a script reads from it."""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import pytest

from humans.standalone import cli, old_names

REPO = Path(__file__).resolve().parent.parent
#: What the changelog says each command of before 0.2.0 became.
RENAMED = {"fmri-play": "play", "rig-setup": "rig", "gamepad-calibration": "gamepad",
           "fmri-ses": "next-session", "session-logger": "record", "bids-from-logs": "parse-logs"}


def test_every_old_name_is_an_installed_command_of_a_subcommand():
    scripts = tomllib.loads((REPO / "pyproject.toml").read_text())["project"]["scripts"]
    assert old_names.OLD_NAMES == RENAMED
    assert set(old_names.OLD_NAMES.values()) == set(cli.SUBCOMMANDS)
    for name in old_names.OLD_NAMES:
        assert scripts[name] == "humans.standalone.old_names:main"


@pytest.mark.parametrize("old_name, subcommand", RENAMED.items())
def test_an_old_name_runs_its_subcommand_with_the_same_command_line(
        old_name, subcommand, monkeypatch, capsys):
    ran = []
    monkeypatch.setattr(cli, "main", ran.append)
    monkeypatch.setattr(sys, "argv", [f"/venv/bin/{old_name}", "--subject", "sub-01", "x y"])
    old_names.main()
    assert ran == [[subcommand, "--subject", "sub-01", "x y"]]
    said = capsys.readouterr()
    assert said.out == ""                       # a script reads stdout: $(fmri-ses ...)
    assert f"nigym {subcommand}" in said.err


def test_fmri_ses_prints_only_the_session_number(tmp_path, capsys):
    """As a session script's first line reads it: ``SES=$(fmri-ses --subject ... --rig ...)``."""
    rig = tmp_path / "rig.json"
    rig.write_text('{"inputs": ["keyboard"], "data_root": "%s"}' % (tmp_path / "data").as_posix())
    old_names.main(["--subject", "sub-01", "--rig", str(rig)], old_name="fmri-ses")
    assert capsys.readouterr().out == "001\n"


def test_a_name_that_was_no_command_is_refused():
    with pytest.raises(SystemExit, match="session-editor"):
        old_names.main([], old_name="session-editor")
