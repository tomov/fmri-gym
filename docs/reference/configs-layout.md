# The configs folder

`configs/` holds three kinds of file, kept apart because each is shared differently. A **curriculum** is the same for every participant of every team. A **rig file** is the same for every run on one rig. A **session script** is one participant's visit. The curricula in `configs/curricula/` are everyone's. Each team keeps its rigs, its sessions and its own curricula in a folder of its own.

```text
configs/
  curricula/<backend>/levels/<name>.json             a curriculum of one level
  curricula/<backend>/<name>.json                    a curriculum of several levels in a row
  curricula/<backend>/common/<name>.json             a game phase several curricula include
  curricula/<backend>/common/README.md               the backend's documentation
  curricula/demos/<name>.json                        runs across backends
  images/controllers/<name>.png                      controller drawings a screen's text can show
  images/controls/<backend>/<name>.png               one game's controls, each named by its action
  images/controls/labels.json                        those names, which tools/controls_images.py draws
  examples/rigs/<rig>.json                           example rigs, one per kind of setup
  examples/sessions/<name>.sh                        example session scripts
  <team>/rigs/<rig>.json                             how one of the team's setups plays every run
  <team>/rigs/measured/<rig>-<n>.json                what each rig measurement measured on this computer
  <team>/subjects/sub-<label>/ses-<NNN>/<name>.sh    one participant's session, as a script
  <team>/curricula/<backend>/...                     the team's own curricula, laid out as curricula/
  <team>/images/controls/...                         the controls images its curricula show
```

## Curricula

One folder per backend, named as the backend its game phases name, and `demos/` for runs that span backends. A curriculum of one level sits in the backend's `levels/` folder (`minihack/levels/room5x5.json`). A curriculum that plays several sits in the backend's folder itself (`vgdl/all.json`, `rushhour/all.json`). The file's name says the level, because the folder says the backend. What a backend's curricula share is written once in `common/<name>.json`: a game's controls, instructions and settings. Each phase includes that file before it states what differs ([Shared phases](curriculum.md#shared-phases-__include)). From `levels/`, the include's path is `"../common/<name>.json"`. From the backend's folder, it is `"common/<name>.json"`. A `common/` folder holds no curricula; its `README.md` is the backend's documentation.

The test suite validates every curriculum under `configs/curricula/` against its example rig. With `--thorough`, it also plays each one. So a curriculum that does not play does not stay ([Tests and CI](../contributing/testing.md)). The suite checks only that a team's own curricula exist. Each run of a committed session script must name files that exist.

## Task labels

A curriculum's path after `curricula/` is the BIDS task label of every run that plays it. The label is in camelCase, because BIDS allows only letters and digits. For example, `curricula/minihack/levels/room5x5.json` is `task-minihackLevelsRoom5x5`, and `curricula/vgdl/all.json` is `task-vgdlAll`. A team's curriculum is labelled from its own `curricula/` folder the same way: `configs/<team>/curricula/vizdoom/all-GMPD3-stick-nav.json` is `task-vizdoomAllGMPD3StickNav`. A curriculum outside any `curricula/` folder is labelled from its file's name alone.

Moving or renaming a curriculum renames its task. The task is part of the run's name, and the run derives its seeds from that name. So a curriculum that has been recorded keeps its path.

## Team folders

A team's folder is named after its PI's initials (`configs/MT/`). `nigym rig` makes it with the team's first rig. *New rig...* asks for the team and the rig's name ([Making a rig file](../rig/make-a-rig.md)).

- **`rigs/`**: one rig file per rig. The folder that holds `rigs/` is the rig's `site`, and the file's name is its `rig`. The data and the pooled rig measurements use both names. A rig file that writes either must say the same. A team with several places names each rig after its place (`mgh-prisma.json`, `mit-desk.json`). Rig files are committed ([The rig file](../rig/rig-file.md)).
- **`rigs/measured/`**: what each rig measurement measured on this computer, one file per measurement. It describes one machine, so git ignores it ([Measuring the rig](../rig/measure-the-rig.md)).
- **`subjects/sub-<label>/ses-<NNN>/`**: the session scripts, laid out as BIDS lays out the data they record ([Session scripts](../sessions/session-scripts.md)).
- **`curricula/`** and **`images/`**: curricula of the team's own, in the layout of `configs/curricula/`, and the controls images they show. An image line's path is from `configs/`, so a team's image line names `<team>/images/controls/<backend>/<name>.png`.
