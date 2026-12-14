# Replay and savestates

A block's log is enough to recreate the game the participant saw, frame by frame. [Output and data format](output.md) describes the files themselves.

## Three ways back to a frame

| Way | What it uses | Where it works |
|---|---|---|
| the pixels | `frames.h5`: the frames the environment rendered | every backend, for the frames kept (every `frame_stride`-th) |
| a savestate | a `frame` line's `state`: the exact state of the game at that frame | `ale`, `retro`, `crafter`, `vgdl` |
| the seed and the actions | an episode's `seed` (its `episode_start` line) and each frame's `action` | any deterministic environment |

The pixels need nothing else to be read: they open without the game, its engine or its version installed. A savestate and a replay rebuild the game itself, so that a participant or an agent can play on from any frame.

## Savestates in the frame lines

A **savestate** is a snapshot from which an environment is restored exactly. The backends whose engine offers one (`ale`, `retro`, `crafter`, `vgdl`) write it in their `frame` lines as `state`, compressed with zlib and then encoded in base64.

- `state_stride`, a field of the game phase, sets how often the backend writes a savestate: every `state_stride` frames of each episode (every frame by default), and always on the episode's first frame. These savestates are the replay anchors. To reach a frame between two anchors, restore the anchor before it and replay the logged actions.
- Set the stride with the disk in mind: a Genesis state is about 1 MB a frame. The backend logs its variables (`ram` and the like) on every frame, whatever the stride.
- `frame_stride` thins the pixels in `frames.h5` in the same way, and `0` keeps none ([Curriculum format](../reference/curriculum.md)).

## Savestates by replay

Most engines keep their state where Python cannot reach it, in a library loaded for each environment, a game process or a browser page, and offer no snapshot. Every one of them is deterministic, though, from its reset's seed and its actions. For those engines, `ReplayState`, from the package `replay_state_gym` in [`gym/replay_state/`](https://github.com/hyruuk/neuroimagym/blob/main/gym/replay_state/README.md), wraps the environment and records the episode's seed and every action. `get_state()` returns them as bytes, and `set_state()` resets with that seed and replays the actions.

A restore by replay costs one reset and one step per recorded action, and the state grows with the episode, so these backends write no savestate in their `frame` lines. They write one at the end of the block instead, in the `block_end` line's `extra.state`. If the run crashes inside such a block, the block has no savestate, but it still replays from its seeds and actions.

| Savestates | Backends |
|---|---|
| in the `frame` lines, every `state_stride` frames | `ale`, `retro`, `crafter`, `vgdl` |
| at the end of the block only, by replay | `gym`, `minihack`, `nethack`, `vizdoom`, `coom`, `rushhour`, `aigamestore`, `baba`, `baba_auto`, `arc3` |
| none | `stk` |

Every backend except `stk` writes the state the block ended in, in its `block_end` line's `extra.state`, and that is what `--resume` restores when the run stopped inside an episode. A run that stopped between two episodes starts the next episode from its reset.

A game can carry something from one episode to the next, as a `soccar` staircase carries its level. Its backend then gives each episode what it starts from besides its seed: the run restores it over the episode's reset and logs it as the episode's `initial_state`, so each episode still replays alone. The `block_end` line holds the same for the episode after the last one, in `extra.state_for_next_episode`, and `--resume` restores it when the run stopped between two episodes. SuperTuxKart (`stk`) keeps no savestate. A race restarted in the same process drifts from a freshly launched one, so the SuperTuxKart backend relaunches the game for every episode after the first. Each episode then replays exactly from its launch, its seed and its actions, but one that a run stopped cannot be carried on.

Crafter replays exactly only on the build its package installs, a fork that iterates over the world's objects in a fixed order. Stock crafter iterates over Python sets, so the same seed and the same actions play out differently in a process started with another `PYTHONHASHSEED`.

## Rebuild a frame or an episode

```python
from humans.adapters import get_adapter
from humans.save.logging import read_events, read_frame, read_state
from humans.save.replay import frame_arrays, reconstruct_episode

block = "data/sub-01/ses-001/beh/sub-01_ses-001_task-aleLevelsPong_run-001/block-02_ale_Pong-v5"
lines = read_events(block)                 # every line of game_events.jsonl, in order
start = lines[0]                           # block_start: the backend and the phase as played

columns = frame_arrays(block)              # the frame lines as arrays: columns["action"], columns["ram"], ...
picture = read_frame(block, 10)            # frame 10 as the environment rendered it, from frames.h5

# Replay episode 0 from its seed and its actions, on the block's own game
adapter = get_adapter(start["backend"], start["phase"])
adapter, plan = reconstruct_episode(block, episode_id=0, adapter=adapter)

# Bring the game back to frame 10, from its savestate, and play on with adapter.step
frames = [line for line in lines if line["type"] == "frame"]
adapter.restore(read_state(frames[10]["state"]))
adapter.close()
```

| Function | What it does |
|---|---|
| `humans.save.logging.read_events(block)` | every line of the block's log; a partial last line, from a crash, is left out |
| `humans.save.logging.read_frame(block, frame)`, `read_frames(block)` | one rendered frame (`None` if it was not kept), or all of them with their indices |
| `humans.save.replay.frame_arrays(block)` | the `frame` lines as parallel arrays, one per field, with the backend's `variables` as fields of their own |
| `humans.adapters.get_adapter(backend, phase)` | a fresh adapter for the block's game, built from its `block_start` line; it needs the backend installed, as a run does |
| `humans.save.replay.reconstruct_episode(block, episode_id, adapter=...)` | resets the episode with its seed (and restores its `initial_state`, when it has one), then steps every logged action, or only the first `n_actions`; returns the adapter, left at that frame, and the plan it followed; the caller closes the adapter |
| `humans.save.logging.read_state(text)`, then `adapter.restore(state)` | brings the game to a savestate: a frame's `state`, or the block's `extra.state` |

Judge a restore by the play after it, not by the picture at the moment of the restore. An emulator's screen shows the last frame it emulated until its next step.

## Bit-exact, checked in a second process

Whether an engine really is deterministic is measured, not assumed:

```bash
uv run python -m tests.verify_replay --curriculum configs/curricula/minihack/levels/room5x5.json --max-frames 200 --n-episodes 2
PYTHONHASHSEED=7 uv run python -m tests.verify_replay --check data/sub-01/ses-001/beh/<run>
```

The first form records the curriculum's game blocks with a random policy, without a window. Then a second process, under another `PYTHONHASHSEED`, rebuilds every frame from the log and compares, bit for bit, the pixels, the logged variables, the reward, the end of each episode and each frame's sound. It also restores every savestate anchor and plays on from it to the next, and restores the block's end state to compare it with the block's last frame. The second form checks a run folder that already exists. The exit status is 0 only when every frame and every anchor matched.

The check uses a second process because the usual cause of a divergence is hash order, which stays fixed for the life of one interpreter. A replay in the same process can therefore pass and still diverge in the next. The test suite runs the same check on every backend it selects ([Tests and CI](../contributing/testing.md)).
