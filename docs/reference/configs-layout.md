# The configs folder

`configs/` holds three kinds of file, kept apart because each is shared differently. A **curriculum** is the same for every participant of every team, a **rig file** is the same for every run on one rig, and a **session script** is one participant's visit. The curricula in `configs/curricula/` are everyone's, while each team keeps its rigs, its sessions and its own curricula in a folder of its own.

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

There is one folder per backend, named as the backend its game phases name, and `demos/` for runs that span backends. A curriculum of one level sits in the backend's `levels/` folder (`minihack/levels/room5x5.json`), and one that plays several sits in the backend's folder itself (`vgdl/all.json`, `rushhour/all.json`). The file's name says the level, because the folder says the backend. What a backend's curricula share (a game's controls, instructions and settings) is written once in `common/<name>.json`, which each phase includes before it states what differs ([Shared phases](curriculum.md#shared-phases-__include)). The include's path is `"../common/<name>.json"` from `levels/`, and `"common/<name>.json"` from the backend's folder. A `common/` folder holds no curricula; its `README.md` is the backend's documentation.

The test suite validates every curriculum under `configs/curricula/` against its example rig and, with `--thorough`, plays each one, so a curriculum that does not play does not stay ([Tests and CI](../contributing/testing.md)). A team's own curricula are only checked for being there: each run of a committed session script must name files that exist.

## Task labels

A curriculum's path after `curricula/` is the BIDS task label of every run that plays it, written in camelCase because BIDS allows only letters and digits: `curricula/minihack/levels/room5x5.json` is `task-minihackLevelsRoom5x5`, and `curricula/vgdl/all.json` is `task-vgdlAll`. A curriculum and its controller variant share one task label: `curricula/vizdoom/all-GMPD3-stick-nav.json` is `task-vizdoomAll`, the same as `curricula/vizdoom/all.json`. A team's curriculum is labelled from its own `curricula/` folder the same way, and a curriculum outside any `curricula/` folder is labelled from its file's name alone.

Moving or renaming a curriculum renames its task, which is part of each run's name, and a run derives its seeds from that name. A curriculum that has been recorded therefore keeps its path.

## Team folders

A team's folder is named after its PI's initials (`configs/MT/`). `nigym rig` makes it with the team's first rig, when *New rig...* asks for the team and the rig's name ([Making a rig file](../rig/make-a-rig.md)).

- **`rigs/`**: one rig file per rig, committed ([The rig file](../rig/rig-file.md)). The folder that holds `rigs/` is the rig's `site`, and the file's name is its `rig`, the two names the data and the pooled rig measurements use. A rig file that writes either must say the same. A team with several places names each rig after its place (`mgh-prisma.json`, `mit-desk.json`).
- **`rigs/measured/`**: what each rig measurement measured on this computer, one file per measurement. It describes one machine, so git ignores it ([Measuring the rig](../rig/measure-the-rig.md)).
- **`subjects/sub-<label>/ses-<NNN>/`**: the session scripts, laid out as BIDS lays out the data they record ([Session scripts](../sessions/session-scripts.md)).
- **`curricula/`** and **`images/`**: curricula of the team's own, in the layout of `configs/curricula/`, and the controls images they show. An image line's path is from `configs/`, so a team's image line names `<team>/images/controls/<backend>/<name>.png`.
