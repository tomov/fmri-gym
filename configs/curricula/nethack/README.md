# NetHack curricula

`score.json` plays base NetHack (`NetHackScore-v0`). This differs from the tasks of the `minihack` backend. The backend renders the terminal's TTY grid to pixels. The arrow keys move (vi-keys N/E/S/W). SPACE sends ENTER, which confirms prompts.

**Installation.** `uv sync --extra nethack` installs nle. The nle package needs setuptools<81.
