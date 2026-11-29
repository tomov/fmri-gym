# DBP final game list — integration status

The games settled on for the DBP study, and how each runs in **neuroimagym**. All 9 (excluding the `*` no-gymnasium ones) are verified working end-to-end — each renders a real frame and runs through the framework. (Zork has no Gymnasium interface; Overcooked's env is not a Gymnasium env.)

## Results

| Category | Game | Backend / how | Config | Status |
|---|---|---|---|---|
| Action/shooter | **COOM** | `vizdoom` (COOM's exact Doom engine) | `curricula/vizdoom/levels/defend_center.json` … (9 stock scenarios + 1 pair) | ✅ |
| Action/shooter, Puzzle | **AI GameStore** | `aigamestore` (p5.js via headless browser) | `curricula/aigamestore/game1.json` … | ✅ |
| Building/open-world | **Crafter** | `crafter` (crafter-gym, `gym/crafter/`, over crafter's old-gym env) | `curricula/crafter/levels/L4.json` | ✅ |
| Building/open-world | **Craftium** | `gym` + `import_module` (Luanti voxel) | none (see [Games without a curriculum](https://github.com/hyruuk/neuroimagym/blob/main/docs/backends/index.md#games-without-a-curriculum)) | ✅ |
| Puzzle | **Rush Hour** | `rushhour` (Go engine + colored board) | `curricula/rushhour/levels/easy.json` | ✅ |
| Language | **Baba Is Auto** (Baba Is You original levels) | `baba_auto` (baba-auto-gym, `gym/baba_auto/`, over baba-is-auto's C++ engine) | `curricula/baba_auto/levels/baba_is_you.json`, `all.json` | ✅ |
| Adventure | **MiniHack** | `minihack` | `curricula/minihack/levels/room5x5.json` | ✅ |
| Sports/racing | **SuperTuxKart** | `stk` (supertuxkart-gym's gym server, 3D) | `curricula/stk/levels/hacienda.json` (+ 4 more tracks) | ✅ |
| Motor/music | **ITGmania** | `itgmania` (itgmania-gym, the real game in lock step) | `curricula/itgmania/levels/springtime_beginner.json` (3 songs, 5 charts each) | ✅ |
| Interactive fiction | Zork* | — (no Gymnasium) | — | ⏭️ skipped |
| Social | Overcooked* | — (`overcooked_ai` is not a Gymnasium env) | — | ⏭️ skipped |

Each was verified to render a real frame (PNG spot-checks for the SuperTuxKart 3D view, the Rush Hour board, and Craftium) and to run end-to-end.

## The hard calls / honest notes

1. **COOM → ViZDoom.** Real COOM pins `gymnasium==0.28`, which breaks MiniHack/NetHack/retro (need 1.2). ViZDoom is the *identical Doom engine* COOM is built on, works with our gymnasium, and provides the action-shooter scenarios — so we use it for the DBP slot above. COOM's own continual-learning scenarios (pitfall, chainsaw, hide_and_seek, ...) are now also reachable without a separate env: the `coom` backend drives `vizdoom.DoomGame` directly against COOM's `conf.cfg`/`.wad` files from the pinned `external/coom` checkout, never importing the COOM package itself (see `curricula/coom/levels/pitfall.json`, etc.).

2. **SuperTuxKart needs a real GL display.** The frame *is* the game's own rendering, and Irrlicht needs a real GL context (works on `DISPLAY=:1`, **not** under headless `SDL_VIDEODRIVER=dummy`). Fine for the fMRI presentation machine. The `stk` backend's env serves the pixels and takes held keys directly (see [the SuperTuxKart curricula](../curricula/stk/common/README.md)).

3. **Rush Hour brings its own Go engine.** `rushhour-gym` (PyPI, the `rushhour` extra) downloads the matching `rushhour-env` binary into `~/.cache/rushhour-gym/` on first use; `RUSHHOUR_ENV_BIN` points at a build of your own (see [the Rush Hour curricula](../curricula/rushhour/common/README.md)).

4. **Craftium** pins `gymnasium 0.29` but runs fine on 1.2, so it stays in the one shared env via the `gym` backend + `import_module=craftium` (no new adapter). Installed from the prebuilt wheel on the mikelma/craftium releases.

5. **`vizdoom` swapped `pygame` → `pygame-ce`** (a drop-in replacement) — verified the display and all other backends still work.

6. **Slow-start backends.** aigamestore (browser launch) and SuperTuxKart (engine init) take several seconds to start; short `timeout`-killed test runs can miss the block save even though they work.

## Dependency reality

Everything above coexists in **one** `neuroimagym` env (gymnasium 1.2, numpy 1.26, setuptools<81; `vizdoom` brings pygame-ce). The only true conflicts were COOM (gymnasium 0.28) and, nominally, craftium (0.29 pin — but runs on 1.2). Non-PyPI installs: `baba_auto` (C++ engine compiled from the pinned `external/baba_auto` checkout; the `dbp` extra) and `craftium` (release wheel). See the extras in `pyproject.toml` for the full list and the per-config `_note` fields for game-specific setup.
