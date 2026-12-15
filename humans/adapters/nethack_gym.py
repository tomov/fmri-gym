"""Native NetHackDS desktop port: up/right/down/left/confirm/back/commands/inventory (0..7).

Observations contain RGB pixels and native tile/glyph maps; actions are Discrete(8).
Supported env_kwargs: runtime, game_mode (classic/modern), initial_state (an encoded
immutable saved state), and render_mode (rgb_array only). Experiment runs
require isolated seeded episodes; persistent player_directory saves belong to the
standalone player. The engine is silent and reward is zero.

Constructor arguments live in env_kwargs. The environment owns all rendering,
menus and input translation, and ReplayState replays the controller actions.

One field of the phase is the adapter's, beside env_kwargs: ``view``. It is a field of the
phase and not of env_kwargs because it changes the picture and not the game: a run with
--resume carries on from a run played with another view, or with none (``view`` is one of
the curriculum's RESUMABLE_CHANGES).
The environment draws the whole 79 x 21 map at 16 px a tile on a 1280 x 720 picture,
which a 1024 x 768 projector shows at 0.8: tiles of 13 px and blurred text. With
``"view": {"size": [1024, 768], "tile_scale": 3}`` the adapter draws the picture itself
(:class:`_View`), at the display's own size so that nothing is rescaled: the part of
the map around the map cursor (the hero, or the place a prompt asks about) with each
tile ``tile_scale`` times its 16 px, and the same status lines, messages, menus,
documents and on-screen keyboard as the environment's picture, laid out for that
size. It reads the environment's session and controller and uses its tiles and font;
it changes nothing of the game, of its actions or of its saved states (the
environment's own files, whose hash a saved state holds, are untouched). Without
``view`` the picture is the environment's.
"""

from __future__ import annotations

import textwrap
from typing import Any

import gymnasium as gym
import numpy as np

from .base import EnvAdapter, FrameState

_TILE = 16          # a tile of the environment's atlas, in pixels
_MAP_COLS, _MAP_ROWS = 79, 21
_CHAR_W, _CHAR_H = 5, 12   # the environment's bitmap font, at scale 1
_TEXT = 2           # the scale of the text: 10 x 24 px a character
_LINE = _CHAR_H * _TEXT


class _View:
    """The picture of a NetHack frame at a given size, the map zoomed around its cursor."""

    def __init__(self, size: tuple[int, int], tile_scale: int, button_labels: dict | None) -> None:
        self.width, self.height = int(size[0]), int(size[1])
        self.tile = _TILE * int(tile_scale)
        if int(tile_scale) < 1 or self.width < 640 or self.height < 480:
            raise ValueError("view: a size of at least 640 x 480 and a tile_scale of 1 or more")
        self.margin = 16
        self.chars = (self.width - 2 * self.margin) // (_CHAR_W * _TEXT)   # characters in a line
        self.footer_y = self.height - _LINE
        # With a map: 2 status lines, the map, 2 message lines, the title, then at least
        # 4 menu rows (32 px each) above the footer. The map takes the rows that are left.
        fixed = 8 + 2 * _LINE + 8 + 8 + 2 * _LINE + 8 + _LINE + 8 + 4 * 32 + _LINE
        self.rows = min(_MAP_ROWS, max(3, (self.height - fixed) // self.tile))
        self.cols = min(_MAP_COLS, self.width // self.tile)
        self.map_x = (self.width - self.cols * self.tile) // 2
        self.map_y = 8 + 2 * _LINE + 8
        self.centre = (_MAP_COLS // 2, _MAP_ROWS // 2)
        self.labels = {"confirm": "Z", "back": "X", "commands": "C", "inventory": "V",
                       "directions": "Arrows", **(button_labels or {})}
        self._tiles: dict[int, Any] = {}

    def _text(self, canvas, font, text: str, x: int, y: int, color=(235, 235, 235),
              scale: int = _TEXT) -> None:
        from PIL import Image, ImageDraw
        text = text.encode("latin-1", errors="replace").decode("latin-1")
        image = Image.new("RGBA", (max(1, len(text) * _CHAR_W), _CHAR_H))
        ImageDraw.Draw(image).text((0, 0), text, font=font, fill=(*color, 255))
        image = image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)
        canvas.paste(image, (x, y), image)

    def _tile_image(self, renderer, index: int):
        from PIL import Image
        if index not in self._tiles:
            self._tiles[index] = renderer._tile(index).resize((self.tile, self.tile),
                                                              Image.Resampling.NEAREST)
        return self._tiles[index]

    def draw(self, session, controller, renderer) -> np.ndarray:
        """The frame for the session's and the controller's present state."""
        from PIL import Image, ImageDraw
        canvas = Image.new("RGB", (self.width, self.height))
        font = renderer.font
        pen = ImageDraw.Draw(canvas)
        has_map = any(tile >= 0 for row in session.tiles for tile in row)
        if has_map:
            statuses = [w for w in session.windows.values() if w["type"] == 2]
            for row, line in enumerate((statuses[0]["lines"] if statuses else [])[:2]):
                self._text(canvas, font, line[:self.chars], self.margin, 8 + row * _LINE)
            cursor = None
            for window in session.windows.values():
                x, y = window.get("column", 0), window["row"]
                if window["type"] == 3 and 1 <= x <= _MAP_COLS and 0 <= y < _MAP_ROWS:
                    cursor = (x - 1, y)
            if cursor is not None:
                self.centre = cursor
            left = min(max(self.centre[0] - self.cols // 2, 0), _MAP_COLS - self.cols)
            top = min(max(self.centre[1] - self.rows // 2, 0), _MAP_ROWS - self.rows)
            for y in range(top, top + self.rows):
                for x in range(left, left + self.cols):
                    tile = session.tiles[y][x]
                    if tile >= 0:
                        canvas.paste(self._tile_image(renderer, tile),
                                     (self.map_x + (x - left) * self.tile,
                                      self.map_y + (y - top) * self.tile))
            if cursor is not None:
                cx = self.map_x + (cursor[0] - left) * self.tile
                cy = self.map_y + (cursor[1] - top) * self.tile
                pen.rectangle((cx, cy, cx + self.tile - 1, cy + self.tile - 1),
                              outline=(255, 255, 255))
            y = self.map_y + self.rows * self.tile + 8
            message = " ".join(session.messages[-2:])
            for row, line in enumerate(textwrap.wrap(message, self.chars)[:2]):
                self._text(canvas, font, line, self.margin, y + row * _LINE)
            title_y = y + 2 * _LINE + 8
        else:
            self._text(canvas, font, "NetHack 3.6.0", self.margin, 16, scale=3)
            title_y = 70
        self._text(canvas, font, controller.title[:self.chars], self.margin, title_y, (190, 220, 255))
        body_y = title_y + _LINE + 8
        room = self.footer_y - 4 - body_y
        if controller.kind in ("text", "keyboard"):
            self._keyboard(canvas, pen, font, controller, body_y)
        elif controller.kind == "ack" or session.request.get("how") == 0:
            lines = controller.document_lines
            rows = max(1, room // _LINE)
            for index, line in enumerate(lines[controller.scroll:controller.scroll + rows]):
                self._text(canvas, font, line[:self.chars], self.margin + 4, body_y + index * _LINE)
        else:
            self._menu(canvas, pen, font, controller, body_y, max(1, room // 32))
        labels = self.labels
        footer = (f"{labels['directions']}: move/select  {labels['confirm']}: confirm/pick up  "
                  f"{labels['back']}: cancel/search  {labels['commands']}: commands/keys  "
                  f"{labels['inventory']}: inventory")
        self._text(canvas, font, footer[:self.chars], self.margin, self.footer_y)
        return np.array(canvas, dtype=np.uint8)

    def _menu(self, canvas, pen, font, controller, y: int, rows: int) -> None:
        entries = controller.entries()
        if not entries:
            return
        columns = 3 if controller.kind == "direction" else 1
        capacity = rows * columns
        start = controller.cursor // capacity * capacity
        span = self.width - 2 * self.margin - 8
        width = span // columns
        for index in range(start, min(start + capacity, len(entries))):
            row, column = divmod(index - start, columns)
            x, top = self.margin + 4 + column * width, y + row * 32
            if index == controller.cursor:
                pen.rectangle((x - 4, top, x + width - 12, top + 27), fill=(28, 60, 105))
            entry = entries[index]
            prefix = "+ " if entry.value in controller.selected else ""
            self._text(canvas, font, (prefix + entry.label)[:width // (_CHAR_W * _TEXT) - 2], x, top + 2,
                       (235, 235, 235) if entry.enabled else (160, 160, 160))
        count = f"{controller.cursor + 1}/{len(entries)}"
        self._text(canvas, font, count, self.width - self.margin - len(count) * _CHAR_W * _TEXT,
                   self.footer_y)

    def _keyboard(self, canvas, pen, font, controller, y: int) -> None:
        self._text(canvas, font, controller.typed[-(self.chars - 2):], self.margin + 4, y, (255, 225, 130))
        y += _LINE
        span = self.width - 2 * self.margin - 8
        index = 0
        for row, keys in enumerate(controller.keyboard_rows()):
            pitch = span / sum(key.width for key in keys)
            x = float(self.margin + 4)
            for key in keys:
                width = key.width * pitch
                top = y + row * _LINE
                if index == controller.cursor:
                    pen.rectangle((int(x), top, int(x + width - 3), top + _LINE - 1), fill=(28, 60, 105))
                self._text(canvas, font, key.label, int(x + 3), top)
                x += width
                index += 1
        modes = [name for name in ("shift", "caps", "ctrl", "alt") if getattr(controller, name)]
        text = " ".join(modes)   # beside the typed text, at the right: the rows fill the space to the footer
        self._text(canvas, font, text, self.width - self.margin - len(text) * _CHAR_W * _TEXT, y - _LINE,
                   (160, 190, 210))


class NetHackGymAdapter(EnvAdapter):
    name = "nethack_gym"

    def _make(self, spec: dict) -> gym.Env:
        kwargs = spec.get("env_kwargs", {})
        if kwargs.get("player_directory") is not None:
            raise ValueError("fMRI recordings require isolated seeded episodes; omit player_directory")
        view = spec.get("view")
        self._view = None if view is None else _View(
            view["size"], view.get("tile_scale", 2), kwargs.get("button_labels"))
        return gym.make(spec["game"], **kwargs)

    def render(self) -> np.ndarray:
        if self._view is None:
            return self.env.render()
        get = self.env.get_wrapper_attr
        return self._view.draw(get("session"), get("controller"), get("renderer"))

    def capture(self, obs: Any, info: dict, want_blob: bool = True) -> FrameState:
        variables = {key: np.asarray(value).copy() for key, value in obs.items()
                     if key != "pixels"}
        state = self.env.get_wrapper_attr("get_state")() if want_blob else None
        return FrameState(blob=state, variables={**variables, **info})

    def restore(self, blob: bytes) -> None:
        _, self.last_info = self.env.get_wrapper_attr("set_state")(blob)
        self.last_reward = 0.0

    def block_extra(self) -> dict:
        return {"state": self.env.get_wrapper_attr("get_state")()}
