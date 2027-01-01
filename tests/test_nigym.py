"""``nigym``, the command of version 0.2.0, runs this version's tools: each subcommand the tool
it names, with the same command line, and with nothing added to what a script reads from it."""

from __future__ import annotations

import importlib
import sys
import tomllib
from pathlib import Path

import pytest

from humans.standalone import nigym

REPO = Path(__file__).resolve().parent.parent
#: The subcommands of 0.2.0, and the command of this version each one is.
SUBCOMMANDS = {"play": "fmri-play", "rig": "rig-setup", "gamepad": "gamepad-calibration",
               "next-session": "fmri-ses", "record": "session-logger",
               "parse-logs": "bids-from-logs", "parse-block-logs": "bids-from-block-logs"}


def _rig(tmp_path) -> str:
    rig = tmp_path / "rig.json"
    rig.write_text('{"inputs": ["keyboard"], "data_root": "%s"}' % (tmp_path / "data").as_posix())
    return str(rig)


def test_both_names_of_the_command_are_installed():
    scripts = tomllib.loads((REPO / "pyproject.toml").read_text())["project"]["scripts"]
    for name in nigym.COMMAND_NAMES:
        assert scripts[name] == "humans.standalone.nigym:main"


def test_each_subcommand_is_the_tool_this_versions_command_runs():
    scripts = tomllib.loads((REPO / "pyproject.toml").read_text())["project"]["scripts"]
    assert {name: s.old_name for name, s in nigym.SUBCOMMANDS.items()} == SUBCOMMANDS
    for subcommand in nigym.SUBCOMMANDS.values():
        assert scripts[subcommand.old_name] == f"{subcommand.module}:{subcommand.function}"


@pytest.mark.parametrize("name", SUBCOMMANDS)
def test_a_subcommand_runs_its_tool_with_the_rest_of_the_command_line(name, monkeypatch, capsys):
    subcommand, ran = nigym.SUBCOMMANDS[name], []
    module = importlib.import_module(subcommand.module)
    monkeypatch.setattr(module, subcommand.function, lambda: ran.append(sys.argv[1:]))
    monkeypatch.setattr(sys, "argv", ["/venv/bin/nigym", name, "--subject", "sub-01", "x y"])
    nigym.main()
    assert ran == [["--subject", "sub-01", "x y"]]
    assert capsys.readouterr() == ("", "")      # a script reads stdout: $(nigym next-session ...)


def test_next_session_prints_only_the_session_number(tmp_path, monkeypatch, capsys):
    """As a session script's first line reads it: ``SES=$(nigym next-session --subject ...)``."""
    monkeypatch.setattr(sys, "argv", ["/venv/bin/nigym"])
    nigym.main(["next-session", "--subject", "sub-01", "--rig", _rig(tmp_path)])
    assert capsys.readouterr() == ("001\n", "")


@pytest.mark.parametrize("started_as", ["nigym", "neuroimagym"])
def test_a_tools_usage_and_errors_name_the_command_as_it_was_started(
        started_as, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", [f"/venv/bin/{started_as}", "play", "--no-such-option"])
    with pytest.raises(SystemExit) as stopped:
        nigym.main()
    assert stopped.value.code == 2
    assert f"usage: {started_as} play " in capsys.readouterr().err


def test_play_takes_the_options_a_scheduler_of_0_2_0_gives_it(monkeypatch):
    import fmri_play
    monkeypatch.setattr(sys, "argv", ["/venv/bin/nigym"])
    words = ["--curriculum", "configs/curricula/rushhour/all.json", "--subject", "sub-01",
             "--ses", "1", "--run", "2", "--rig", "rig.json", "--duration", "60", "--loop",
             "--resume", "--dummy-trigger", "--skip-load-games"]
    parsed = []
    monkeypatch.setattr(fmri_play, "main", lambda: parsed.append(fmri_play._parser().parse_args()))
    nigym.main(["play", *words])
    args = parsed[0]
    assert (args.ses, args.run, args.duration) == (1, 2, 60.0)
    assert args.loop and args.resume and args.dummy_trigger and args.skip_load_games


def test_the_command_alone_lists_its_subcommands(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["/venv/bin/nigym"])
    with pytest.raises(SystemExit) as stopped:
        nigym.main([])
    assert stopped.value.code == 2
    listed = capsys.readouterr().out
    assert all(f"  {name} " in listed for name in SUBCOMMANDS)
    with pytest.raises(SystemExit) as stopped:
        nigym.main(["--help"])
    assert stopped.value.code == 0


def test_a_name_that_is_no_subcommand_is_refused(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["/venv/bin/nigym"])
    with pytest.raises(SystemExit) as stopped:
        nigym.main(["session-editor"])
    assert stopped.value.code == 2
    assert "no subcommand 'session-editor'" in capsys.readouterr().err


def test_the_version_is_this_versions(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["/venv/bin/nigym"])
    nigym.main(["--version"])
    assert capsys.readouterr().out.startswith("fmri-gym 0.1")
