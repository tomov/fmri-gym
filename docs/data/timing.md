# Timing

Every time in a run's logs is on one clock, the run's, whose zero is the trigger. This page explains what is stamped when, how close each stamp is to the moment it marks, and how a run keeps its pace. The fields named here are described in [Output and data format](output.md).

## The run's clock

**Human time** is seconds since the trigger, on `perf_counter`: the operating system's monotonic, high-resolution clock, which every process on the machine shares until the machine restarts. The manifest keeps the trigger's `perf_counter` time (`trigger_perf`) and its wall time (`start_epoch`), and names the clock behind `perf_counter` under `platform`. **Engine time** is counted in steps: each `frame` line gives its index in the block and in the episode.

Fields named `run_time`, `flip_time` or `onset` hold human time. A run log line's `perf_time` is raw `perf_counter`, and becomes human time once `trigger_perf` is subtracted. `wall_time` is the wall-clock time. The [session recording](../sessions/recording.md) stamps its lines on the same `perf_counter` clock, which places it on every run's clock.

## What is stamped when

The figure follows a few frames of a block that steps at every refresh. A step is computed during the refresh before its flip. Its light appears `flip_to_photon` after the flip, its code goes out on the flip, and its sound starts the audio delay after the flip. A press is stamped by the operating system when it happens, and by the run when it reads it, at most one refresh later; it is given to the next step the run computes.

![A timeline of frames k-1 to k+2: each step computed before its flip, the photodiode's light after it, a code on each flip, each frame's sound after a set delay, and a press read at the next flip and given to step k+2.](../images/frame.svg)

| Event | When it is stamped | Where |
|---|---|---|
| a flip | right after the flip returns; when the display is vsync-locked, at the vertical blank where the new picture starts | the run log's `flip` lines; a game frame's `flip_time` on its `frame` line |
| a step | after the environment's step, before its frame is drawn | `run_time` on the `frame` line |
| a press or a release | when the run reads it off the event queue | the run log's `pygame_event` and `input_event` lines; `controls_pressed` of the step it was given to |
| the trigger | `wait`: when the run reads the scanner's key; `send`: after the start code and the rig's delay; `none`: when the run reads the experimenter's RETURN | the run log's `scanner_trigger` line; the manifest's `trigger_perf` and `start_epoch` |
| a code | as it goes out; a frame's code right after the flip that shows the frame | the run log's `trigger_sent` lines; `trigger` on the `frame` line; the start, stop and episode codes in the manifest's `triggers` |
| a frame's sound | queued to start a set delay after the frame's flip; stamped again when it reaches the sound card | `audio_chunk` on the `frame` line; `onset_chunk` and `onset_time` in `audio.h5` |
| a device's event, in the session recording | by the operating system, when the device's report arrives (on arrival, on Windows) | the recording's `device_event` lines |

## Flips and vsync

The run draws each picture off-screen, then shows it with a single flip that asks for a vsync-locked display: the flip then waits for the vertical blank, where the new picture starts to scan out, and the stamp taken right after it is the picture's onset. The run's codes for a frame go out at that moment. While nothing new is drawn, a vsync-locked display shows the same picture again at every refresh. Each of those flips is in the run log too, with the `kind` `repeat`.

Whether flips lock is measured when the window opens, not taken from the driver: a burst of flips is timed, and the display counts as locked only if they wait about a refresh each. Some drivers claim vsync and never wait. The manifest's `display` records the measured `vsync` and the `refresh_rate`. When flips do not lock, the console says so, and onsets are whatever each flip reported.

A frame is shown at the next refresh after its step. A frame rate that divides the refresh rate (30 or 60 on a 60 Hz screen) shows every frame for the same number of refreshes. Any other rate shows frames for unequal numbers of refreshes, and an onset can be up to one refresh late. `flip_time` records what happened either way. To check that a machine locks, run the rig measurement's display test ([Measuring the rig](../rig/measure-the-rig.md)), or on its own:

```bash
uv run python -m humans.outputs.display --fullscreen --monitor 0
```

It prints the refresh rate, the flip intervals and a verdict. If flips are not locked, use a fullscreen window, turn off the desktop compositor, or check the graphics driver.

## Pacing

In a fixed-rate block, the steps are paced from the flip that shows each episode's first frame: one step every `1/fps` seconds. A flip that lands more than a frame behind schedule, after a stall, restarts the schedule from that flip. The lost time is not caught up with a burst of short frames, so the participant never sees the game run fast. Each restart is a `pacing_reset` line in the block's log, with how late the flip was, and `n_pacing_resets` counts them per episode and per block. A clean block has none. Why frames sometimes fall behind is still being investigated ([issue #43](https://github.com/hyruuk/neuroimagym/issues/43)).

A turn-based block steps once per press. While it waits, it shows the standing frame again a few times a second, so that the status strip's clock keeps up. These redraws are flips in the run log, but they are not steps: no `frame` line, no code, no sound.

A block's speed is its `fps` against the engine's own rate, for an engine that has one. The manifest's entry for the phase records `speed`, and the console says so when it is not 1.

## Input

The run stamps a press or a release when it reads the event queue, which it does between flips. On a vsync-locked display it reads once per refresh, so a press is stamped at most one refresh after it happened (11.8 ms at 85 Hz), and later when a frame runs late. Without vsync, it reads about every millisecond during a block, and every few milliseconds on other screens. The scanner's key is read the same way, so the run's zero comes up to one refresh (a few milliseconds without vsync) after the trigger box typed it. In a fixed-rate block, a step's action is what is held at the step plus what was pressed during the frame, so a tap shorter than a frame still counts. Each `frame` line names the presses its step was given and the controls held.

To get each event's own time, record the session ([The session recording](../sessions/recording.md)). The recorder reads every input device in a process of its own, which no run waits on. It writes each event at the time the operating system stamped it, when the device's report arrived: the kernel's time on Linux, IOKit's on macOS. The precision left is the device's own: how often it reports. Windows keeps no such time, so there a thread that does nothing else stamps each report when Windows hands it over, which adds that hand-over's delay. The recording's `stall` lines show when the machine made it longer.

`neuroimagym parse-logs` gives each key press (from a keyboard, or a box that types keys) its device's time, the scanner's pulses included, and its timeline says how much later the run read each one ([From the logs to BIDS](parse-logs.md)). A controller's presses keep the time the run read them.

## Sound

Each frame's sound is queued to start a constant delay after the flip that shows the frame: sound cannot start at the flip itself, because it exists only once the frame is computed, and the sound card needs time to play it. The delay is measured from the output device when the run starts, printed on the console (`audio:`), and kept in the manifest's `audio`, with the device's own delay. Each chunk is placed by the times the sound card reports, so the sound stays that far behind the picture however much the game loop and the sound card's clock drift. Consecutive chunks are resampled very slightly to follow the display's clock. After a stall, a chunk is placed at its own onset instead, with silence before it or its late samples cut.

`audio.h5` records when each chunk reached the sound card (`onset_chunk`, `onset_time`), the chunks resampled, and the corrections made (`resyncs`, `trimmed_samples`). A frame's sound starts at the onset of its `audio_chunk`, so that onset minus the frame's `flip_time` is the delay achieved. A game with sound has to step at its engine's own rate, or its sound cannot follow the picture, and the block stops with a message that says so.

## The photodiode

The run stamps each flip, but only a photodiode sees when the light changed. On a rig with a `photodiode_patch`, every run paints a square in one corner of the screen, under the diode: white and black in turn from one game frame to the next, so that each game frame's flip is an edge in the diode's signal, and black on every other screen. The run log's `flip` lines record whether the square was lit.

The delay from a flip to the light is constant for a given setup. The rig measurement measures it with the photodiode, together with the delays from a flip to the sound card and from the sound card to the ear, and files them next to the rig file, in `configs/<team>/rigs/measured/<rig>-<n>.json` ([Measuring the rig](../rig/measure-the-rig.md)). Add the flip-to-light delay (`flip_to_photon` in that file) to a `flip_time`, or to the time of a frame's code in the recording, to get when the frame's light appeared.
