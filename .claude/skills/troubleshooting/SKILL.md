---
name: troubleshooting
description: What to do when neuroimagym play, neuroimagym rig, neuroimagym gamepad or a session script stops before the run starts, or neuroimagym record stops, or neuroimagym parse-logs writes nothing, with an error about the rig file, the curriculum, a controller or its calibration, the triggers, the audio output, a game that cannot start, --resume or --loop. Use when a run refuses to start, when asked what an neuroimagym error means, or how to fix one.
---

# When a run will not start

A run checks everything it can before the participant screen opens, and stops on the first thing that is wrong (AGENTS.md, Rule 4). Each message says what is wrong in the terms of the module that found it. Every message and its fix, grouped by stage (installing, the rig file, the curriculum, controllers, triggers, the session recording, during a run), are in [`docs/troubleshooting.md`](../../../docs/troubleshooting.md): that page is the one list, for people and agents alike.

How to work through one:

1. Read the whole message: its first words name the file, the field or the device, and the rest is the cause.
2. Find it in `docs/troubleshooting.md`, by its fixed words rather than the values in it, and apply the fix the page gives.
3. A message the page lacks: find where the code raises it (`git grep` its fixed words), fix the cause, and add the message and its fix to `docs/troubleshooting.md` in the same pull request, at the stage where it happens.
4. Never silence a check. Do not edit a rig file or a curriculum until the message goes away without saying what changed and why, and never pass `--dummy-trigger` or `--skip-load-games` to get past a check for an acquisition (`docs/overview/principles.md`).
