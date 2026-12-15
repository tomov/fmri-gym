# NetHack Gym curricula

The `nethack_gym` backend's curricula play NetHack 3.6.0 through the standalone `nethack-gym` Gymnasium environment, using the NetHackDS fork's native menus, character creation and tiles. `levels/modern.json` revives the character at a floor-entry checkpoint after death (recommended for DBP); `levels/classic.json` retains permadeath (not recommended for use with DBP). Each file contains one turn-based game phase, with a 1,800 s block. These are full adventures rather than individual navigation tasks.

The backend uses the same run loop, rig configuration, triggers and logger as the other games.

## Installation

The `nethack_gym` extra installs the standalone `nethack-gym` PyPI package. Its distribution includes the engine source, tiles and fonts; compile the engine explicitly before playing. Linux and macOS builds need `cc` and `make`; macOS builds need the Xcode command line tools. Note the game must be built before playing.

```bash
uv sync --extra nethack_gym
uv run nethack-gym-build
```

## Keys

The action space is `Discrete(8)`. Each value in the phase's `controls` is an action index including gameplay, native prompts and menu navigation:

| action | meaning | supplied keyboard binding | suggested GMPD3 binding |
|---|---|---|---|
| 0 | up | UP | left stick up |
| 1 | right | RIGHT | left stick right |
| 2 | down | DOWN | left stick down |
| 3 | left | LEFT | left stick left |
| 4 | confirm; pick up during gameplay | Z | A |
| 5 | cancel; search during gameplay | X | B |
| 6 | commands; press again for the on-screen keyboard | C | X |
| 7 | inventory during gameplay | V | Y |

Name entry, character selection and additional NetHack commands use the native prompts and on-screen keyboard. Directions select entries; Confirm activates them. The four movement actions are cardinal directions; a diagonal move can be entered through the on-screen keyboard. Keep instruction text consistent with the phase's bindings.

`is_turn_based: true` makes the game advance when a participant presses a mapped control. The participant may navigate a menu without consuming a dungeon turn.

The supplied Classic and Modern curricula use keyboard bindings. For GMPD3 play, use a rig whose inputs include `current_designs_gamepad3`, calibrate its stick using the same checkout, and `*-GMPD3-stick-nav.json` curricula.

## Start and resume

Start a new Modern adventure from the repository root:

```bash
uv run nigym play --subject sub-01 --ses 1 --run 1 \
  --rig configs/examples/rigs/laptop.json \
  --curriculum configs/curricula/nethack_gym/levels/modern.json \
  --dummy-trigger --duration 600
```

To continue an unfinished block, keep the same participant, curriculum and rig data root. Use the next run number and add `--resume`:

```bash
uv run nigym play --subject sub-01 --ses 1 --run 2 \
  --rig configs/examples/rigs/laptop.json \
  --curriculum configs/curricula/nethack_gym/levels/modern.json \
  --dummy-trigger --duration 600 --resume
```

Without `--resume`, a run starts a completely new game. With `--resume`, it restores the unfinished episode and retains the game phase's elapsed time and completed episode count. The command's `--duration` sets each run's time budget separately; it includes the rig's fixations. If the curriculum finishes (unlikely, as we estimate this would take 10+ hours), there is nothing left to resume; `--loop` restarts a finished curriculum with a new game.

The examples limit each run to 10 minutes within the longer game phase. Multiple resumed runs consume that phase's remaining time; they do not reset its timer. For acquisition, select the scanner's rig and omit `--dummy-trigger`.

## Save states

A checkpoint contains the episode's original random seed, reset options and complete controller-action history, together with the game mode and engine/frontend fingerprints. Restoration resets the environment with that seed and replays the actions internally, displaying the reconstructed final state. Longer histories take longer to restore, and compatible engine and frontend code must be retained for old checkpoints.

End the run through its time limit or the runner's quit control (`Ctrl` + `Esc`). The final `block_end` event records the exact saved state in `extra.state`. An unfinished episode is restored through the adapter's `restore` method when using `--resume`. NetHack has it's own internal save functionality, but this should be used with caution (or not used at all!): it will save and exit the game mid-run.

The checkpoint values are serialized data compressed with zlib and encoded as Base64. Their deserialization uses Python pickle, so load only trusted recordings.

## Levels
NetHack is one continuous adventure through a dungeon with multiple floors, rather than a series of separate levels. Your character, inventory, and progress carry between floors.

The files in levels/ select the game mode, not a particular dungeon floor:
- `modern.json` revives your character at a floor-entry checkpoint after death.
A run can end partway through the adventure. Using `--resume` in a later run restores an unfinished block where you left off.
- `classic.json` uses permanent death: dying ends the adventure and you must start over from the very beginning. (Not recommended)

## Curricula

| file | plays |
|---|---|
| `levels/modern.json` | full NetHack with floor-entry revival |
| `levels/classic.json` | full NetHack with permadeath |

Resume lookup is separate for each participant and curriculum task label. Saved states require the same game mode and compatible engine/frontend code.
