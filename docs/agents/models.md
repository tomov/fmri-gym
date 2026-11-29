# Playing with a model

Two programs in `agents/` put an agent where a participant is. `agents/agent_play.py` plays a curriculum's game blocks with a policy: a random one or a vision-language model. It logs them as a run logs a participant's. At the end you have a folder of blocks an agent played. `agents/agent_replay.py` shows a vision-language model the frames of a block already logged, one at a time. It prints what the model makes of them.

## Play a curriculum with a policy

The random policy, which needs nothing but the curriculum's backends installed:

```bash
uv run python agents/agent_play.py --curriculum configs/curricula/crafter/levels/L4.json --policy random --outdir data/model-random --n-episodes 2 --max-frames 60
```

A vision-language model, through Anthropic's Messages API:

```bash
export ANTHROPIC_API_KEY=<your key>
uv run python agents/agent_play.py --curriculum configs/curricula/crafter/levels/L4.json --policy vlm --model claude-sonnet-5 --history 4 --max-frames 60
```

It plays each game phase of the curriculum in order. It prints each episode's frames, outcome and score. It ends with the path of the manifest. Run it from the repository's root, as a file: it imports its policies from `agents/`.

| option | default | what it says |
|---|---|---|
| `--curriculum` | required | the curriculum whose game phases are played; its other phases are skipped |
| `--policy` | `random` | `random`, or `vlm` |
| `--model` | `claude-sonnet-5` | the model a `vlm` policy asks |
| `--history` | `4` | how many recent frames, and past button presses, a `vlm` policy sees |
| `--n-episodes` | `1` | the episodes of each block |
| `--max-frames` | `1000` | the frames of each episode, at most |
| `--policy-seed` | `0` | the random policy's seed, so that it draws the same choices again |
| `--subject` | `model` | the participant label the manifest records |
| `--outdir` | `data/<subject>_<date>-<time>` | the folder it writes |

The **random policy** draws one action at every frame. It draws from the actions that the curriculum's controls send alone (no combination). When the phase has an action of no control held, it can draw that too. It is the pipeline's test, not a baseline. It runs the adapter, the savestates and the log at full speed, without network.

The **VLM policy** sends the model the last `--history` frames and the controls it may press. It also sends its own last button presses, and the lines a participant reads beside the frame. It then asks for one control. It reads `ANTHROPIC_API_KEY` before the first frame and refuses to start without it. Its prompt calls the game an open-world survival game, which is Crafter's description. For another game, change it in `agents/policies.py`. Fix `--history` before the comparison and report it. It is the one difference between an agent's view and a participant's continuous stream.

## What a model shares with a participant, and what it does not

`agent_play.py` shares what defines the task. It loads and checks the curriculum as `nigym play` does. It builds each block with the same adapter. It offers the policy the actions of the curriculum's controls. It writes each block with the same logger and format: `game_events.jsonl` and `frames.h5`. It also writes the sound in `audio.h5`, though nobody hears it. A policy gets the frame the screen would have shown. It also gets the text a participant could read beside it. It gets nothing of the engine's state. A game can tell the participant something by a sound. An agent has no ears, so the adapter writes it as a line of text instead (its `cue_overlay`).

It shares none of what exists for a participant at a screen:

- No rig, no window, no trigger and no clock. A block steps as fast as the policy answers. Every frame's `flip_time` is `NaN`.
- No instructions, messages, fixations or surveys, no pause menu or hint, and no rewind. A rewind is the session's choice, not a rule of the game.
- A block lasts `--n-episodes` episodes of at most `--max-frames` frames, whatever its phase's `mode`, `duration`, `n_episodes` and `advance_on`.
- The folder is not a run's: no run's log, no BIDS name.

Each block's `block_end` line, and its entry in the manifest, add the `policy` and the `policy_model`. They also count the frames a policy wasted. `skipped_frames` counts turn-based frames with no control chosen, which step nothing. `invalid_replies` counts replies that named no control, including calls that never came back. `dropped_calls` counts calls that never came back. A wasted frame of a fixed-rate phase sends the action of no control held.

## The same worlds

A participant's run derives each game phase's seed from the run's label, unless the curriculum pins a `"seed"`. `agent_play.py` has no run label. It seeds a phase that pins none with 1000 plus the phase's index. So an agent meets the episodes a participant met only when the curriculum pins its seeds. Pin them in every curriculum that participants and agents must share ([Principles](../overview/principles.md)). The seeds each run played are in its manifest ([Output and data format](../data/output.md)).

You can start an agent from a participant's own state, not from a seed. To do so, restore a savestate of their block ([Replay and savestates](../data/replay.md)). Nothing in `agents/` does it.

## Read a logged block with a model

`agents/agent_replay.py` shows a vision-language model a logged block's frames (its `frames.h5`), one per turn. It prints the short note the model writes about each. The notes the model wrote are all it remembers between turns. Past frames are not shown again. Nothing plays the game, and nothing is written.

```bash
export OPENROUTER_API_KEY=<your key>
uv run python agents/agent_replay.py --block data/sub-01/ses-001/beh/<run>/<block> --backend openrouter --model <model id> --every 8 --max-steps 50
```

| option | default | what it says |
|---|---|---|
| `--block` | required | a logged block's folder |
| `--backend` | required | `transformers`: a Hugging Face vision-language checkpoint, run on this machine; `openrouter`: any model OpenRouter serves, by its API |
| `--model` | required | the checkpoint, or OpenRouter's model id |
| `--every` | `1` | show every this-th recorded frame |
| `--max-steps` | the whole block | stop after this many frames |
| `--token-budget` | `8000` | the notes' size cap, in estimated tokens: past it the oldest are dropped, the last ten kept; `0` keeps them all |

Each backend needs packages beyond NeuroimaGym's, listed in `agents/vlm/backends/requirements.txt`. Install them with `uv pip install`. They are not in the lock file, so the next `uv sync` removes them.

## When it fails

- **`a vlm policy needs ANTHROPIC_API_KEY in the environment`**: export the key before the command.
- **`vlm policy: call failed (...); this frame is a noop`**: the API did not answer. The block goes on, and counts each such frame in `dropped_calls`.
- **`ModuleNotFoundError: No module named 'PIL'`**: the VLM policy draws the frames it sends with Pillow. The `crafter` and `aigamestore` extras bring Pillow. Add one of them to your `uv sync` line, or run `uv pip install pillow`.
- **`the openrouter backend needs OPENROUTER_API_KEY`**: export the key, from [OpenRouter](https://openrouter.ai/keys).
