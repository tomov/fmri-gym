"""Make the documentation's figures and screenshots, in ``docs/images/``.

    uv run python tools/docs_images.py figures   # docs/images/src/<name>.tex -> docs/images/<name>.svg
    uv run python tools/docs_images.py screens   # what the participant sees, and the rig form

A figure is drawn in TikZ, in ``docs/images/src/<name>.tex``, which inputs the look every figure
shares (``style.tex``); making it needs Tectonic and Poppler's ``pdftocairo``. A screenshot is drawn
by neuroimagym itself: a curriculum played headless with the test suite's key script, a team
curriculum's instructions and pause menu, and the steps of the rig form filled from an example rig
(the ``gui`` and ``crafter`` extras). Rerun the part whose source changed, look at what it wrote, and commit it.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))  # the suite's key script, tests/headless.py
# Before pygame is imported: the screens are drawn in a window that is never shown.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

IMAGES = REPO / "docs" / "images"
FIGURE_SOURCES = IMAGES / "src"
SCREENS = IMAGES / "screens"
#: The participant's screen in every screenshot: the default rig's canvas.
SCREEN_SIZE = "1024x768"
#: The run whose screens are shown, and the game frame kept from it.
RUN_CURRICULUM = "configs/curricula/crafter/levels/L1.json"
GAME_FRAME_SHOWN = 40
#: The phase whose instructions and pause menu are shown: its instructions hold a controls image.
POPUP_CURRICULUM = "configs/BC/curricula/vizdoom/all-GMPD3-stick-nav.json"
#: The width a single screen is saved at, which a page shows whole.
SCREEN_SHOWN_WIDTH = 640
#: The rig the form is filled from, where the form says it is, the monitor it lists (the same on
#: every machine), and the steps the documentation shows.
FORM_RIG = "configs/examples/rigs/meg.json"
FORM_RIG_SHOWN_AS = "configs/mylab/rigs/meg.json"
FORM_MONITORS = [(1024, 768, 60)]
FORM_STEPS_SHOWN = (2, 4, 6)


def figures() -> None:
    """Each ``docs/images/src/<name>.tex`` but the shared style, as ``docs/images/<name>.svg``."""
    with tempfile.TemporaryDirectory() as build:
        for source in sorted(FIGURE_SOURCES.glob("*.tex")):
            if source.name == "style.tex":
                continue
            subprocess.run(["tectonic", "-X", "compile", "--outdir", build, source.name],
                           cwd=FIGURE_SOURCES, check=True, capture_output=True)
            svg = IMAGES / f"{source.stem}.svg"
            subprocess.run(["pdftocairo", "-svg", str(Path(build, f"{source.stem}.pdf")), str(svg)],
                           check=True)
            # Hundredths of a point are finer than any screen: a quarter of the file goes.
            svg.write_text(re.sub(r"(\d+\.\d{2})\d+", r"\1", svg.read_text()))
            print(f"wrote {svg.relative_to(REPO)}")


def screens() -> None:
    """The run's screens, the instructions and the pause menu, and the rig form's steps, as PNG."""
    SCREENS.mkdir(parents=True, exist_ok=True)
    _run_screens()
    _instructions_and_menu()
    _rig_form_steps()


def _run_screens() -> None:
    """Play the run's curriculum headless, keep what the participant saw, and lay it out in a row.

    The screens kept: the screen before the trigger, the first fixation, the instructions, a game
    frame with its status strip, and the last fixation.
    """
    import pygame

    from humans import play
    from humans.config import rig
    from humans.outputs import display
    from tests.headless import script_for

    shown: dict[str, list[pygame.Surface]] = {"text": [], "fixation": [], "game_frame": []}
    present = display.Display._present

    def present_and_keep(self: display.Display, kind: str = "repeat",
                         text: str | None = None) -> float:
        flip_time = present(self, kind, text)
        if kind in shown and (kind != "game_frame" or len(shown[kind]) < GAME_FRAME_SHOWN):
            shown[kind].append(self.screen.copy())
        return flip_time

    display.Display._present = present_and_keep
    folder = tempfile.mkdtemp(prefix="docs-images-")
    rig_path = os.path.join(folder, "docs", "rigs", "screens.json")
    rig.save({**{k: "docs" for k in rig.FIELDS}, "site": "docs", "rig": "screens", "pi": "TT",
              "modality": "behav", "notes": "",
              "screen": {"size": SCREEN_SIZE, "is_fullscreen": False, "monitor": 0,
                         "has_vsync": False,
                         "geometry": {"width_cm": 40.0, "height_cm": 30.0, "distance_cm": 60.0}},
              "inputs": ["keyboard"], "has_audio": False, "data_root": os.path.join(folder, "data"),
              "start_fixation": 1.0, "end_fixation": 1.0}, rig_path)
    script = script_for(str(REPO / RUN_CURRICULUM), rate=6.0, seed=0)
    script.start()
    try:
        play.main(["--curriculum", str(REPO / RUN_CURRICULUM), "--subject", "sub-01", "--ses", "1",
                   "--run", "1", "--rig", rig_path, "--dummy-trigger", "--duration", "20"],
                  prog="neuroimagym play")
    finally:
        script.stop()
        display.Display._present = present
        shutil.rmtree(folder, ignore_errors=True)
    ready, instructions = shown["text"][0], shown["text"][1]
    game = shown["game_frame"][-1]
    _save(game, "game", SCREEN_SHOWN_WIDTH)
    _save(_row([ready, shown["fixation"][0], instructions, game, shown["fixation"][-1]],
               ["before the trigger", "fixation", "instructions", "the game", "fixation"]), "run")


def _instructions_and_menu() -> None:
    """The popup curriculum's first game phase: its instructions, and its pause menu."""
    from humans.config.curriculum import Curriculum
    from humans.config.phases import GamePhase
    from humans.outputs.display import Display
    from humans.popup import Menu

    phase = next(p for p in Curriculum.load(str(REPO / POPUP_CURRICULUM)).phases
                 if isinstance(p, GamePhase))
    width, height = (int(n) for n in SCREEN_SIZE.split("x"))
    screen = Display(size=(width, height), fullscreen=False)
    message = phase.instructions.message(resumed=False)
    screen.draw_text(message.text, align=message.align)
    _save(screen.screen, "instructions-controller", SCREEN_SHOWN_WIDTH)
    Menu(phase.spec["menu"], 0.0, frozenset)._draw(screen, 0)
    _save(screen.screen, "pause-menu", SCREEN_SHOWN_WIDTH)
    screen.close()


def _rig_form_steps() -> None:
    """The steps of the rig form the documentation shows, filled from the example rig."""
    from PySide6 import QtCore, QtWidgets

    from humans.standalone import widgets
    from humans.standalone.rig_setup import window

    window.list_monitors = lambda: FORM_MONITORS
    # Light, whatever this machine's appearance, so that every machine draws the same picture.
    widgets.app().styleHints().setColorScheme(QtCore.Qt.ColorScheme.Light)
    # The form shows the path it was given: a team's, in a folder of its own that is not the repo.
    folder, cwd = tempfile.mkdtemp(prefix="docs-images-"), os.getcwd()
    form = None
    try:
        os.chdir(folder)
        os.makedirs(os.path.dirname(FORM_RIG_SHOWN_AS))
        shutil.copy(REPO / FORM_RIG, FORM_RIG_SHOWN_AS)
        form = window._RigWindow(json.loads(Path(FORM_RIG_SHOWN_AS).read_text()), FORM_RIG_SHOWN_AS)
        form.resize(900, 760)
        for step in FORM_STEPS_SHOWN:
            form._show_step(step - 1)
            QtWidgets.QApplication.processEvents()
            image = form.grab().toImage()
            image.setDevicePixelRatio(1.0)
            image = image.scaledToWidth(form.width())
            target = SCREENS / f"rig-form-step-{step}.png"
            image.save(str(target))
            print(f"wrote {target.relative_to(REPO)}")
    finally:
        if form is not None:
            form.close()
        os.chdir(cwd)
        shutil.rmtree(folder, ignore_errors=True)


def _row(screens: list, labels: list[str]):
    """The screens side by side, scaled down, an arrow between two, each with its label under it."""
    import pygame

    pygame.font.init()
    thumb_w, gap, label_h = 300, 48, 48
    thumb_h = round(thumb_w * screens[0].get_height() / screens[0].get_width())
    row = pygame.Surface((len(screens) * (thumb_w + gap) - gap, thumb_h + label_h))
    row.fill((255, 255, 255))
    font = pygame.font.SysFont("roboto,helvetica,arial", 30)
    grey = (69, 90, 100)
    for i, (screen, label) in enumerate(zip(screens, labels)):
        x = i * (thumb_w + gap)
        row.blit(pygame.transform.smoothscale(screen, (thumb_w, thumb_h)), (x, 0))
        text = font.render(label, True, grey)
        row.blit(text, text.get_rect(midtop=(x + thumb_w // 2, thumb_h + 8)))
        if i:
            tip, y = x - 10, thumb_h // 2
            pygame.draw.line(row, grey, (x - gap + 10, y), (tip - 8, y), 4)
            pygame.draw.polygon(row, grey, [(tip, y), (tip - 14, y - 9), (tip - 14, y + 9)])
    return row


def _save(surface, name: str, width: int | None = None) -> None:
    """``docs/images/screens/<name>.png``, scaled down to ``width`` pixels if given."""
    import pygame

    if width is not None:
        height = round(width * surface.get_height() / surface.get_width())
        surface = pygame.transform.smoothscale(surface, (width, height))
    target = SCREENS / f"{name}.png"
    pygame.image.save(surface, str(target))
    print(f"wrote {target.relative_to(REPO)}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Make the documentation's figures and screenshots.")
    parser.add_argument("part", choices=["figures", "screens"])
    args = parser.parse_args(argv)
    {"figures": figures, "screens": screens}[args.part]()


if __name__ == "__main__":
    main()
