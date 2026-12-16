# configs/

Three kinds of file, kept apart because each is shared differently: a curriculum is the same for every subject of every team, a rig is the same for every run on one setup, and a session is one subject's one visit. Curricula are shared by everyone; each team keeps its rigs and its sessions in a folder of its own, named after its PI's initials; the examples show both.

```text
configs/
  curricula/<backend>/levels/<name>.json            what one run plays: one level
  curricula/<backend>/<name>.json                   what one run plays: several levels in a row
  curricula/<backend>/common/<name>.json            a game phase several of them include
  curricula/<backend>/common/README.md              what they play, and how
  images/controllers/<name>.png                     controller layouts a screen's text can show (images/controllers/README.md)
  images/controls/<backend>/<name>.png              one game's controls, each named by its action, for its common/<name>.json
  images/controls/labels.json                       those names; tools/controls_images.py draws the images from it
  examples/rigs/<rig>.json                          example rigs, one per kind of setup (examples/rigs/README.md)
  examples/sessions/<name>.sh                       example sessions, subject and rig given when started
  <team>/rigs/<rig>.json                            how one of the team's setups plays every run
  <team>/subjects/sub-<label>/ses-<NNN>/<name>.sh   which runs one subject plays in one session
```

A team's folder is made the first time one of its rigs is made with `neuroimagym rig` (New rig... asks for the team and the rig's name). A team with several places names each rig after its place: `BC/rigs/mgh-prisma.json`, `BC/rigs/mit-desk.json`.

## curricula/

One folder per backend (the `backend` its game phases name), plus `demos/` (runs that span backends). A file is either one level, in the backend's `levels/` folder -- `minihack/levels/room5x5.json`, `vizdoom/levels/freedoom1_e1m1.json` -- or a sequence of levels, in the backend's folder itself -- `rushhour/all.json`, `vgdl/all.json`, `aigamestore/game1.json`, `aigamestore/all.json`. The name says the level, not the backend: the folder already does. What a backend's curricula share -- a game's keys, instructions and settings -- is written once, in `<backend>/common/<name>.json`, and each phase includes it (`"__include": "common/<name>.json"`, or `"../common/<name>.json"` from `levels/`) and states only what differs ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)); `common/` holds no curricula. `<backend>/common/README.md` is the backend's documentation: what each curriculum plays, setup, what the keys' indices mean, and what a level needs said. Comments in a curriculum (`"## ..."` keys) are few, for what is particular to that one file.

A curriculum's path after `curricula/`, in camelCase (BIDS labels are letters and digits only), is its BIDS task label: `curricula/minihack/levels/room5x5.json` is `task-minihackLevelsRoom5x5`, `curricula/vgdl/all.json` is `task-vgdlAll`. Moving or renaming a file renames the task, and the task keys the run's seeds, so a level that has been recorded keeps its file name.

Every file here is played by the test suite (`tests/test_configs.py` validates each one; `pytest --thorough` plays every game phase of each), so a curriculum that does not play does not stay. The games tried and left out are listed in [Games without a curriculum](https://github.com/hyruuk/neuroimagym/blob/main/docs/backends/index.md#games-without-a-curriculum).

## Rigs: `<team>/rigs/`

One file per rig, `<team>/rigs/<rig>.json`: the screen, how the participant responds, the sound, the data folder, the triggers, and the equipment its rig measurement measures with ([The rig file](https://github.com/hyruuk/neuroimagym/blob/main/docs/rig/rig-file.md)). Make and change them with `uv run neuroimagym rig`, and commit them. Every run names its rig file (`neuroimagym play --rig configs/<team>/rigs/<rig>.json`); the data records the team as the rig's site, and the file's name as the rig. Beside the rig files, `measured/<rig>-<n>.json` holds what each rig measurement measured on this computer; git ignores them. The example rigs are described in `examples/rigs/README.md`.

## Sessions: `<team>/subjects/`

One shell script per session, `<team>/subjects/sub-<label>/ses-<NNN>/<name>.sh`, as BIDS lays out the data it records: one `neuroimagym play` line per run, in order ([Session scripts](https://github.com/hyruuk/neuroimagym/blob/main/docs/sessions/session-scripts.md)). A script names its subject and rig at the top (`SUBJECT=`, `RIG=`), or leaves either to whoever starts it, and plays into the session its folder names (`SES=${1:-001}`); its own argument overrides that, which is how a session that stopped is resumed into a new one. Run it from the repo root with `sh <script>`. `examples/sessions/pilot.sh` is a GMPD3-ABXY-nav example: AI GameStore 1/4/7/8, Rush Hour, Baba Is You (`sh configs/examples/sessions/pilot.sh`). `examples/sessions/chess.sh` is a session of chess on the same controller, and `chess-laptop.sh` the same session on a keyboard.
