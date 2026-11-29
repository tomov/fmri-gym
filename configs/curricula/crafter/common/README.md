# Crafter curricula

The `crafter` backend's curricula are the paradigm's four levels, one file each. All four include `common/crafter.json`, which holds what they share: the eight-button interface, the pacing, the HUD, the cues and the logging. Each file states only its level (`env_kwargs.level`), its instructions and, on level 1, the rewind. Everything below the level table applies to all four.

## Installation

`uv sync --extra crafter` installs `crafter-gym` (`gym/crafter/`), which pins crafter to the `chengfanbrain/crafter@deterministic` fork. The fork is crafter 1.8.3 with one change, so that a seed plus an action list replays exactly (see "State"). Plain PyPI crafter plays identically for a participant, but its blocks do not replay exactly, so an agent cannot be given the same episode.

## Levels

The levels are `crafter_gym.levels.LEVELS`, crafter-for-brain-scan's own table, applied as `gymnasium.Wrapper`s shipped with the environment, as the menu is (`gym/crafter/crafter_gym/menu.py`). A level that an adapter applied would stop participants and agents from playing the same game. On every level, health cannot regenerate from 0 and the view is tinted red while the avatar is dead. The task chain (`crafter_gym.tasks`) names one entry at a time above the game.

| file | level | |
|---|---|---|
| `L1.json` | 1, affordance | Nothing hostile; the four life stats are frozen at 9 and hidden, so only lava can kill. Eleven tasks. `rewind_on` `["lost"]` with `rewind_frames` 1 is crafter-for-brain-scan's rollback: a death sends the world back one move, and play goes on as a new episode from that state. It is a phase field rather than a level rule, so an agent that plays the same environment dies as the game says. |
| `L2.json` | 2, homeostasis | The homeostat runs and is shown; nothing hostile. Fifteen tasks, drink / eat / sleep among them once a stat first drops to 8 of 9. |
| `L3.json` | 3, predation | The homeostat runs, and zombies and skeletons spawn. Seventeen tasks: drink / eat / sleep once a stat first drops to 8 of 9, and defeating a zombie or a skeleton once one is on screen. |
| `L4.json` | 4, survival | Stock crafter, rule for rule, with no task chain: hostiles are on, health / food / drink / energy decay, death ends the episode and nothing is hidden from the HUD. |

## One interface

There is one crafter interface, `CrafterMenu-v0`, because the scanner has a button box and not a keyboard. Its eight buttons are those of crafter-for-brain-scan's frontend (v0.33, `core.py:ButtonMapper`, `frontend_pygame.py:KEYMAP`), so a participant who practised with crafter-for-brain-scan uses the same finger for each action. `crafter-gym` also registers `Crafter-v0`, crafter's seventeen actions with no menu, which `agents/` can be pointed at; `CrafterMenu-v0` is the same environment under `crafter_gym/menu.py`.

## Keys and menu

Crafter's action space is Discrete(17): 0=noop, 1=move_left, 2=move_right, 3=move_up, 4=move_down, 5=do, 6=sleep, 7=place_stone, 8=place_table, 9=place_furnace, 10=place_plant, 11=make_wood_pickaxe, 12=make_stone_pickaxe, 13=make_iron_pickaxe, 14=make_wood_sword, 15=make_stone_sword, 16=make_iron_sword. The menu wrapper's action space is Discrete(19): those 17, then cycle (17) and confirm (18).

The curriculum binds eight controls, crafter-for-brain-scan's own: the arrows move, SPACE does (interact / attack / collect), S sleeps, X cycles the menu and A performs the item under the cursor. Cycle and confirm are written as the literal ids 17 and 18, since they are not crafter actions and nothing else names them. There is no `""` entry, because `is_turn_based` steps only on a button press. The ten menu actions are not listed anywhere: they are whatever the action space has left over, so a crafter that gained an action would put it in the menu rather than drop it. Keep the instructions' Controls text in sync with `controls` by hand.

X advances the cursor and steps the environment with noop, and A performs the action the cursor is on; both draw the cursor over the avatar for that one frame. A look costs a turn, as it does in crafter-for-brain-scan, because a free cycle would make all ten menu actions reachable for one button press. The log records the button in `actions` and the engine's action in `env_action`, along with `menu_idx` and `menu_sel` as read after the button press. `action_names` covers all 19, so the button column decodes.

There are three deliberate differences from crafter-for-brain-scan. First, the cursor shows while the last button press was cycle or confirm, not for 3 wall-clock seconds (`--menu-s`), so the logged actions alone reconstruct the block. Second, every episode starts with the cursor on the first entry, not where the last one left it, so an episode replays from its own seed and actions. Third, the cursor sits at 3.5/9 of the frame height, the centre of the played area above crafter's own two HUD rows, as in crafter-for-brain-scan.

## Pacing

`is_turn_based` is true, and that is the one difference in pacing from crafter-for-brain-scan. Eight buttons cost more button presses per action than seventeen controls, so a fixed cadence would spend the survival clock on menu cycling. Here the world advances once per button press and never otherwise, so the participant paces the run and every step is a decision. `fps` 15 is then a polling rate, not a game speed: it bounds how long a button press waits to be seen (~67 ms), as in the other turn-based DBP curricula. The crafter-for-brain-scan frontend has no turn-based mode: it runs a fixed 5 Hz cadence at half speed (`frontend_pygame.py --cadence 5.0 --speed 0.5`, 2.5 steps/s). Between the two, the action sequences can be compared, but wall-clock times cannot.

## Sleep

Sleep is where `is_turn_based` and stock crafter meet, and the loop settles it rather than the rules, so the rules stay stock. Crafter takes no action from a sleeping avatar: `Player.update` overwrites the action with sleep until energy is full (`objects.py:99-131`). The step on which energy becomes full wakes the avatar and runs its action normally. Stock crafter charges eleven sleeping steps per point of energy, so going from three to a full nine takes sixty-six steps. In a block where a step costs a button press, that is sixty-six button presses, every one of them thrown away by the engine. Instead, the adapter's autoplay returns noop while `info['sleeping']` is set, and the loop steps at `fps` without waiting, so a sleep costs one button press and about four seconds.

Nothing about the game changes. The night passes at its own rate; hunger, thirst and health move at their sleeping rates; and a zombie still approaches, dealing 7 to a sleeper against 2 awake (`objects.py:305-308`). The run draws and logs these frames like any others, with action noop and a `sleeping` column that marks them. A blow clears sleeping (`_wake_up_when_hurt`, `objects.py:169-172`), so the picture stops on the frame with the zombie beside the avatar and the health bar already down. In 32 of 40 worlds asleep from step 150 (night, energy 0), a blow lands inside 66 steps: sleeping is a real decision.

## HUD

`show_achievements` makes the achievement count the score in the HUD strip above the frame; crafter's own HUD does not show it. Like any game's score, it can be hidden with `hud.show_score`. It covers no game pixel and reports only values already in `info['achievements']`, so the agent harness can be given the same scalar. An agent evaluated without it sees less than the participant did; state this difference when you report the results. The HUD shows the count rather than the block's cumulative reward, which is the same quantity written less legibly. Crafter pays +1 per first unlock and (health - last_health)/10 per step, and over an episode the health terms telescope to at most -0.9.

## Cues

`cues` turns on three synthesised sounds in the adapter, because crafter ships none. Without them, three outcomes are invisible in the bore: a blow that hits a creature without killing it, a button press the engine refused, and a button press crafter-for-brain-scan dropped. A zombie takes five bare-handed blows to kill, and the engine refuses a button press when, for example, there is no pickaxe for that rock or no table in reach. Priority is score > hit > blocked, and at most one cue plays a frame, since audio output queues rather than mixes.

The adapter decides the cue from the state the engine is about to act on, because a diff of the state afterwards cannot see a non-lethal blow. The decision is exact because the avatar updates first every step. To make it, the adapter reads crafter's own collect / place / make tables, touching neither the world nor its RNG. Collecting grass stays silent on purpose: `data.yaml` gives it probability 0.1, so a button press that yields nothing is a failed roll, not a refusal.

`cue_overlay` writes the same feedback as a field in the HUD strip, and it is off. The participant has already heard the cue, and a word appearing above the frame would draw the eyes away from it between button presses. The agent harness turns `cue_overlay` on for itself, since an agent cannot hear. The log has the columns `hit` / `no_effect` / `cue` / `target` with either flag on or off.

## State

`state_stride` 25 counts frames, and a frame is a button press, so anchors fall every 25 button presses. At `size` 384 a state is 2.3 MB and takes ~3 ms to write or read. Only 0.16 MB of it is the game; the rest is the observation space's constant bounds and the cached frame, and zlib compresses an anchor to ~57 KB. A 300 s block played in real time at 2.5 fps held 32 anchors, 76 MB raw and 1.8 MB compressed. Every one restored and then played its episode out frame for frame identically to the seed replay, which makes each anchor a branch point from which to roll out an agent. A turn-based block of the same duration has far fewer frames.

`frames.h5` keeps the displayed pixels too (per-frame zlib: 7.4 KB median in daylight, but a median 185 KB at night, when crafter mixes per-pixel noise into the view). The run keeps the frames even though the fork replays exactly, because they are a record that whoever opens the block can use without the fork installed.

On stock crafter, the frames are the only record. Every tenth step, stock crafter rebalances creatures by iterating a Python set, so the despawn choice follows object `id()` and two replays of the same seed and actions diverge. In a test on 2026-09-28, two replays under different `PYTHONHASHSEED`s diverged at step 30 of a 225-action episode: terrain is identical either way, but creatures are not.

## Size

`env_kwargs.size` 384 is an integer half of the 768-pixel display height, not crafter-for-brain-scan's `GAME_PX` 288. `display.draw_frame` scales unfiltered, so a fractional factor would smear crafter's pixel art, the counters in its bottom two tile rows first. Nothing about the game depends on it: crafter renders its 9x9 view at whatever size it is given. `length` 0 removes crafter's own 10000-step cap: the block is bounded by its duration, so every ending is a real death.
