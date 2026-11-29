# NetHack curricula

`score.json` plays base NetHack (`NetHackScore-v0`) rather than one of the `minihack` backend's tasks. The backend renders the terminal's TTY grid to pixels. The arrow keys move (vi-keys N/E/S/W), and SPACE sends ENTER, which confirms prompts.

**Installation.** `uv sync --extra nethack` installs nle, which needs setuptools<81.
