# Playing with a model

Two programs in `agents/` put a model where a participant is. `agents/agent_play.py` plays a curriculum's game blocks with a policy, a random one or a vision-language model, and logs them as a run logs a participant's; at the end you have a folder of blocks a model played. `agents/agent_replay.py` shows a vision-language model the frames of a block already logged, one at a time, and prints what it makes of them.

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

It plays each game phase of the curriculum in order, prints each episode's frames, outcome and score, and ends with the path of the manifest. Run it from the repository's root, as a file: it imports its policies from `agents/`.

| option | default | what it says |
|---|---|---|
| `--curriculum` | required | the curriculum whose game phases are played; its other phases are skipped |
| `--policy` | `random` | `random`, or `vlm` |
| `--model` | `claude-sonnet-5` | the model a `vlm` policy asks |
| `--history` | `4` | how many recent frames, and past keys, a `vlm` policy sees |
| `--n-episodes` | `1` | the episodes of each block |
| `--max-frames` | `1000` | the frames of each episode, at most |
| `--policy-seed` | `0` | the random policy's seed, so that it draws the same choices again |
| `--subject` | `model` | the subject the manifest records |
| `--outdir` | `data/<subject>_<date>-<time>` | the folder it writes |

The **random policy** draws, at every frame, one of the actions the curriculum's controls send alone (no combination), or the action of no control held when the phase has one. It is the pipeline's test, not a baseline: it runs the adapter, the savestates and the log at full speed, without network.

The **VLM policy** sends the model the last `--history` frames, the controls it may press, its own last presses and the lines a participant reads beside the frame, and asks for one control. It reads `ANTHROPIC_API_KEY` before the first frame and refuses to start without it. Its prompt calls the game an open-world survival game, Crafter's description: change it in `agents/policies.py` for another game. Fix `--history` before the comparison and report it: it is the one difference between a model's view and a participant's continuous stream.

## What a model shares with a participant, and what it does not

`agent_play.py` shares what defines the task. It loads and checks the curriculum as `neuroimagym play` does, builds each block with the same adapter, offers the policy the actions of the curriculum's controls, and writes each block with the same logger, in the same format: `game_events.jsonl`, `frames.h5`, and the sound in `audio.h5`, though nobody hears it. A policy is given the frame the screen would have shown and the text a participant could read beside it, nothing of the engine's state. Where a game tells the participant something by a sound, the adapter writes it as a line of text instead (its `cue_overlay`), a model having no ears.

It shares none of what exists for a person at a screen:

- no rig, no window, no trigger and no clock: a block steps as fast as the policy answers, and every frame's `flip_time` is `NaN`;
- no instructions, messages, fixations or surveys, no pause menu or hint, and no rewind: a rewind is the session's choice, not a rule of the game;
- a block lasts `--n-episodes` episodes of at most `--max-frames` frames, whatever its phase's `mode`, `duration`, `n_episodes` and `advance_on`;
- the folder is not a run's: no run's log, no BIDS name.

Each block's `block_end` line, and its entry in the manifest, add the `policy` and the `policy_model`, and count the frames a policy wasted: `skipped_frames` (a turn-based frame with no control chosen, which steps nothing), `invalid_replies` (a reply that named no control, a call that never came back included) and `dropped_calls` (a call that never came back). A wasted frame of a real-time phase sends the action of no control held.

## The same worlds

A participant's run derives each game phase's seed from the run's label, unless the curriculum pins a `"seed"`. `agent_play.py` has no run label: it seeds a phase that pins none with 1000 plus the phase's index. So a model meets the episodes a participant met only when the curriculum pins its seeds: pin them in every curriculum people and models must share ([Principles](../overview/principles.md)). The seeds each run played are in its manifest ([Output and data format](../data/output.md)).

To start a model from a participant's own state rather than from a seed, restore a savestate of their block ([Replay and savestates](../data/replay.md)); nothing in `agents/` does it.

## Read a logged block with a model

`agents/agent_replay.py` shows a vision-language model a logged block's frames (its `frames.h5`), one per turn, and prints the short note it writes about each. The notes it wrote are all it remembers between turns: past frames are not shown again. Nothing plays the game, and nothing is written.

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

Each backend needs packages beyond NeuroimaGym's, listed in `agents/vlm/backends/requirements.txt`. Install them with `uv pip install`; they are not in the lock file, so the next `uv sync` removes them.

## When it fails

- **`a vlm policy needs ANTHROPIC_API_KEY in the environment`**: export the key before the command.
- **`vlm policy: call failed (...); this frame is a noop`**: the API did not answer; the block goes on, and counts each such frame in `dropped_calls`.
- **`ModuleNotFoundError: No module named 'PIL'`**: the VLM policy draws the frames it sends with Pillow, which the `crafter` and `aigamestore` extras bring; add one of them to your `uv sync` line, or `uv pip install pillow`.
- **`the openrouter backend needs OPENROUTER_API_KEY`**: export the key, from [OpenRouter](https://openrouter.ai/keys).
