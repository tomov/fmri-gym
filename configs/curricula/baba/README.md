# Baba Is AI curricula

`make_win.json` plays Baba Is AI's `env/make_win`, a generated puzzle in the style of Baba Is You. In it, pushing word blocks rewrites the rules. The environment's other ids (`env/goto_win`, `env/you_win` and their distractor variants) play with the same phase and another `game`.

**Installation.** `uv sync --extra baba` installs `baba-gym` (`gym/baba/`). It pulls baba-is-ai from GitHub.

**Keys.** `BabaIsYouEnv.Actions` ([baba/grid.py](https://github.com/nacloos/baba-is-ai/blob/main/baba/grid.py)) lists the actions: 0=idle, 1=up, 2=right, 3=down, 4=left. Keep the instructions' Controls text in sync with `controls` by hand.

**Blocking, as Baba Is You is.** The block is the level, played until won (`mode` `episode`, `n_episodes` 1, `advance_on` `["won"]`). A loss (YOU destroyed, or no YOU left) restarts the same level, as the game itself does. `duration` caps the block at 300 s.

**Menu.** The moves can push a puzzle into a dead end. For this reason, holding X for 5 s pauses the game. The menu offers Restart / Give up / Resume (UP/DOWN to choose, SPACE to select; `humans/popup.py`). Give up is the way out of a level that the participant cannot solve.
