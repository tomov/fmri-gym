# StepMania curricula

The `stepmania` backend's curricula: `levels/`, one per song. Each includes `common/song.json` and names its `song` and title ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)). `common/song.json` sets the Medium dance-single chart, scroll speed M250 and no failing. It also sets Simply Love's ITG timing windows and 854x480 at 60 fps. It plays one episode of at most 240 s.

## Installation

`uv sync --extra stepmania` installs itgmania-gym. The game is a build of the fork [hyruuk/itgmania](https://github.com/hyruuk/itgmania) (branch `gym`). On first use, the package fetches it as a pack from that fork's GitHub release. The pack is 257 MB on macOS arm64 and 155 MB on Linux x86_64. `ITGMANIA_GYM_BIN` names a build of your own (`ITGmania.app/Contents/MacOS/ITGmania` on macOS, `itgmania` on Linux). To make one, run `cmake -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j` in a checkout of the fork. The game needs an OpenGL display. It renders into a hidden window. It reads back every frame, and NeuroimaGym shows it. Run under `xvfb-run` on a headless Linux machine.

## Songs

The songs are the three in ITGmania's `Songs/StepMania 5` folder, licensed CC-NC. They are Springtime (Kommisar, 181.685 BPM, MP3), Mecha-Tribe Assault (Kommisar, 180 BPM) and Goin' Under (NegaRen, 210 BPM). Each has dance-single charts from Beginner to Challenge. `env_kwargs.difficulty` picks one. To play another song, set `env_kwargs.song` to `"Group/Folder"`. Set `env_kwargs.songs_dir` to a folder of song groups (`<songs_dir>/<Group>/<Folder>/`).

## Controls

The environment's action is MultiBinary(4) over the dance buttons, in dance-single's column order: 0=left, 1=down, 2=up, 3=right. Held controls combine (a jump is two). A control held over several frames holds a hold arrow. `song.json` maps the keys Z X C V to the dance buttons. A curriculum for a controller maps the controller's controls instead, such as `CONTROLLER_BUTTON_A` ([Controllers and calibration](https://github.com/hyruuk/neuroimagym/blob/main/docs/rig/controllers.md)). Keep each curriculum's Controls text in sync by hand.

## Timing

The game is lock-stepped: every step is exactly `1/fps` seconds of the song. Thus any `fps` plays the song at its own speed. The music also stays in step with the frames. A button press reaches the game in the middle of the frame in which it arrived. The game therefore judges it to within half a frame (8.3 ms at 60 fps). This is less than ITG's tightest window of 21.5 ms. `input_event` keeps the time of each button press to about a millisecond. Each episode starts a fresh game process, about half a second before the first frame. Measured on an M4 MacBook Air: about 1.5 ms per step, 2 ms at the 95th percentile, frame included. NeuroimaGym lines up the game with the rig automatically. The run tells each block when the rig shows and sounds a frame, as three delays. The first two are flip to light (photodiode) and sound card to ear (microphone). The rig's last rig measurement filed them beside the rig file (`nigym rig --measure`, [Measuring the rig](https://github.com/hyruuk/neuroimagym/blob/main/docs/rig/measure-the-rig.md)). The run's audio output chose the third: flip to sound card (30 ms on a MacBook Air). The adapter sets the game's `GlobalOffsetSeconds` and `VisualDelaySeconds` from these delays. Thus the beat heard, the arrow seen and a button press judged on time happen together (`humans/adapters/stepmania.py`, "Sync"). The block log's `block_end` holds the values of `GlobalOffsetSeconds` and `VisualDelaySeconds`. Its `block_start` holds the three delays the run told the block. On a rig never measured, or measured without a photodiode or microphone, what was not measured counts as 0. The console says so. The adapter still corrects for the run's own audio delay. Nothing measures the input device's own delay, so it counts as 0.

## Settings

`env_kwargs` are `itgmania_gym.ItgEnv`'s: `song`, `difficulty`, `speed`, `fail`, `music_rate`, `mods`, `theme`, `game_mode`, `prefs`, `songs_dir` and `screensize`. `speed` is a constant (`C400`), a maximum (`M250`) or a multiple of the BPM (`1.5x`). `fail` is `off`, `immediate`, `immediate_continue` or `end_of_song`. `mods` lists further modifiers by the game's names, for example `["clap"]`. `game_mode` is Simply Love's game mode: ITG, FA+ or Casual. `prefs` sets game preferences by name, except `GlobalOffsetSeconds` and `VisualDelaySeconds`, which the rig sets. A misspelled song, chart, modifier or preference stops the game before its first frame, with the reason.

## Logging

Per frame, the log holds the game's state after the step. Each entry of `judgments` has its column, and a `tap_note_score` (W1..W5 or Miss) or a `hold_note_score`. For a tap, the entry also has the note's `row` and `offset` in seconds, negative when early. `edges` has the button presses and releases given to the game, with their time. The state also has `held`, and the cumulative `tap_note_scores` and `hold_note_scores`. It has `combo`, `max_combo`, `score`, `actual_dance_points`, `possible_dance_points` and `percent_dance_points`. The rest are `life`, `failed`, `finished` and the song position (`music_seconds`, `song_beat`, `bps`). The reward is the change in dance points. The episode ends when the stage does. Its outcome is `won` when the song was cleared, and `lost` when the player failed. Audio is in `audio.h5` when the block plays sound. `frames.h5` keeps one frame in 60 (`frame_stride`, a second at 60 fps). A frame is about 425 KB, even compressed. Thus keeping every frame would write 1.5 GB a minute. A replay regenerates every frame and the sound bit for bit on the same machine.

## Curricula

| file | song | chart |
|---|---|---|
| `levels/springtime.json` | Springtime | Medium (6) |
| `levels/mechatribe.json` | Mecha-Tribe Assault | Medium (8) |
| `levels/goinunder.json` | Goin' Under | Medium (6) |
