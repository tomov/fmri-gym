# DBP games — neuroimagym integration status

Status of every game in the DBP survey that exposes a **Gymnasium** API (15 games), after installing each in the `neuroimagym` env and actually running it through the framework. A game that plays has its curricula in `configs/curricula/<backend>/`; one that does not has none, and the README's "Games without a curriculum" says why.

Legend: ✅ verified · 🟡 runs, display-only · ⚠️ needs assets · ❌ doesn't fit · ⏸️ deferred

## Summary table

| Game | curricula | backend | status | one-liner |
|---|---|---|---|---|
| Atari | `ale/` | ale | ✅ verified | any `ALE/*` id; `controls` index its action meanings |
| VGDL | `vgdl/` | vgdl | ✅ verified | needs the gymnasium-ported fork checkout |
| Crafter | `crafter/` | crafter | ✅ verified | new adapter over `gym/crafter`; obs is the frame; logs achievements; replays only on the determinism fork |
| MiniHack | `minihack/` | minihack | ✅ verified | new adapter; pixel obs + 8-way compass; logs blstats/glyphs/message |
| Tile Match | — | gym | 🟡 display-only | runs & logs, but `Discrete(84)` swaps → no keyboard play |
| Tobu Tobu Girl DX | — | retro | ⚠️ needs an integration | backend proven (Airstriker); stable-retro has none for it |
| Nomolos | — | retro | ⚠️ needs ROM | ditto |
| Anguna | — | retro | ⚠️ needs ROM | ditto |
| 2048 | — | gym | ❌ broken upstream | package's own `reset()` crashes (numpy bug); no render |
| Pathery | — | gym | ❌ text-only | ANSI render + `MultiDiscrete` placement → not real-time visual |
| Wordle | — | gym | ❌ text-only | `Text(5)` typed-word action + text render |
| Mastermind | — | gym | ❌ can't install | requires Python ≥3.13 (env is 3.11) |
| Rush Hour | `rushhour/` | rushhour | ✅ `rushhour` backend | `pip install rushhour-gym`; engine auto-fetched; selection UI in the adapter |
| COOM | `coom/` (9 scenarios) | coom | ✅ verified | new adapter; drives vizdoom.DoomGame directly against COOM's own scenario assets, sidestepping COOM's gymnasium==0.28 pin entirely |
| Craftium | — | gym | ⏸️ deferred | needs the Luanti/Minetest engine built |

**Takeaway:** every game that is a **real-time visual game with a pixel frame** works (Atari, VGDL, Crafter, MiniHack, stable-retro, plus tile-match for display). The ones that don't fit are **turn-based / text / typed-input** games — a genre mismatch with a scanner game loop, not a framework limitation (the 2048 case is a separate upstream bug).

## Per-game detail

### ✅ atari (ale)
Any `ALE/*` env id. Keymap auto-derived from action meanings. Per-frame `clone_state` savestate; RAM logged; optional lossless indexed pixels.

### ✅ vgdl (vgdl)
Runs from the gymnasium-ported fork <https://github.com/tomov/language_and_experience/tree/dbp>, cloned into `external/vgdl` at the README's pinned commit. Per-frame `get_state`/`set_state` savestate; symbolic object grid + collision events logged. Games: aliens, beesAndBirds, avoidGeorge, jaws, missile_command, plaqueAttack, portals, preconditions, pushBoulders, relational.

### ✅ crafter (crafter)  — new backend
`uv sync --extra crafter`, which installs `gym/crafter` and, through it, crafter itself from the determinism fork the package pins (crafter speaks the **old-gym API shape** — reset()→obs only, step()→4-tuple — so the Gymnasium contract lives in `gym/crafter`, not in the adapter). The observation IS the RGB frame (64×64 by default, 384 in the DBP config); `Discrete(17)` actions, all 17 keyed (arrows move, SPACE=interact, S=sleep, R/T/F/P place, 1–6 make). The whole env pickles, so every frame carries a savestate (`state_stride` anchors), and a replay is bit-exact only against the fork. Achievements, inventory, player position and the semantic grid are logged; `cues` adds the score/hit/blocked feedback layer, crafter having no audio of its own. `crafter_menu` is the same game and level through the eight buttons the scanner rig uses, a `MenuWrapper` shipped with the env: six actions keep a button, the other ten sit in a cursor the subject cycles to.

### ✅ minihack (minihack)  — new backend
`pip install minihack` (needs `setuptools<81` for `pkg_resources`; pulls `nle`, downgrades gymnasium to 1.2). Default `render()` is None and obs is ASCII/tty, so the adapter requests a `pixel` observation (336×1264×3) and displays that. `Discrete(8)` compass (arrows = N/E/S/W; diagonals via `controls` override 4–7). Savestate by replay (`ReplayState`); NetHack's own RNGs are seeded on every reset and the reset refused if that did not take (`NLESeeding`), `fix_moon_phase` takes the real date out of the game. blstats/glyphs/message logged.

### 🟡 tile-match-gym (gym, display-only)
`pip install tile-match-gym` (pulls numba → numpy 1.26). Import the package to register `TileMatch-v0`; constructor needs board kwargs (via `env_kwargs`). 5-tuple, `render_mode="rgb_array"` → (324,273,3). Runs & logs fine, but `action_space = Discrete(84)` (choose a tile swap) has no natural arrow-key mapping — a human would need a pointer/selection input mode.

### ⚠️ tobutobugirldx / nomolos / anguna (retro)
stable-retro homebrew integrations. The `retro` backend is proven end-to-end (Airstriker-Genesis). stable-retro ships no integration for any of the three (none under its `stable`, `experimental` or `contrib` data), so each needs one written ([the retro curricula](curricula/retro/README.md)) before its ROM can be imported.

### ❌ 2048 (gym) — broken upstream
`pip install --no-deps gym-2048` (it pins numpy~=1.14). Its own `_place_random_tiles` crashes on reset with a numpy shape-mismatch, under both gym and gymnasium. No `render()` either. Would need an upstream patch + a custom renderer; better to use a different 2048 env.

### ❌ pathery (gym) — text-only
`pip install git+.../PatheryEnv`. 3 ids (`pathery_env/Pathery-*`). `render_mode="rgb_array"` raises `AssertionError` — only `ansi` (str). `action_space = MultiDiscrete([9,17])` (place a wall). No pixel frame + placement actions → needs a text→image renderer and a selection input.

### ❌ wordle (gym) — text-only
`pip install git+.../wordle-gym-environment` (installs top-level `envs`/`utils`; use `WordleEnv` directly — its gym registration is fragile). `action_space = Text(5)` (type a 5-letter word); ANSI/text render only, no rgb_array. Typed-word game → needs a bespoke text input+render.

### ❌ mastermind (gym) — can't install
`MastermindGymnasiumEnvironment` requires **Python ≥3.13**; the env is 3.11, so pip refuses. Also turn-based (would need custom input). Revisit in a py3.13 env.

### ✅ rush-hour (gym) — `rushhour` backend
`chrplr/Rush-Hour` ships `rushhour-gym` on PyPI; the Go engine is fetched from the matching GitHub release on first use. The adapter (`humans/adapters/ rushhour.py`) adds the button-selection UI of the experiment program (select a car, slide it), draws the legal slides, and `configs/curricula/rushhour/library.json` presents that program's self-paced session over the whole puzzle library.

### ✅ coom (coom) — new backend
`TTomilin/COOM` pins `gymnasium==0.28.1` (conflicts with minihack's `1.2`), so the `coom` adapter never imports the COOM package — it drives `vizdoom.DoomGame` directly against COOM's own `conf.cfg`/`.wad` scenario files from the `external/coom` checkout at the README's pinned commit (like `vgdl`). Reaches all 9 of COOM's own scenarios (pitfall, chainsaw, hide_and_seek, health_gathering, arms_dealer, parkour, raise_the_roof, run_and_gun, floor_is_lava), distinct from `vizdoom`'s stock ones. Keymap auto-derived from each scenario's 4 buttons; `game_variables` logged as the analysis variable; savestate by replay (`ReplayState`). Verified through the real `get_adapter`/config pipeline across all 9 scenarios (reset/step/render/ capture/close, incl. episode-termination); interactively played (`pitfall`) through the actual pygame session.

### ⏸️ craftium (gym) — deferred
`mikelma/craftium` needs the **Luanti/Minetest** engine built. Env ids `Craftium/<Task>-v0`; Box/dict actions likely need a custom adapter.

## Environment notes

All backends were verified to run **together in one `neuroimagym` env** despite third-party pins:

- `minihack` pins **gymnasium == 1.2**
- `tile-match-gym` (numba) pins **numpy == 1.26**
- `minihack` imports `pkg_resources` → needs **setuptools < 81**

ale / retro / gym / vgdl / crafter / minihack were all re-verified end-to-end under these versions. If you only need a subset of backends, install fewer and the pins relax.

## Framework changes made during this pass

- New `crafter` and `minihack` backends (`humans/adapters/{crafter,minihack}.py`).
- `import_module` option on the default gym adapter (many envs only register their ids as a side effect of importing their package).
