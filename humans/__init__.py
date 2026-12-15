"""neuroimagym: one experiment framework for any Gymnasium-compatible game, in fMRI, MEG, EEG
and behavioural sessions.

The experiment loop is engine-agnostic; each game engine is a small EnvAdapter
that wraps the underlying environment for one game block.
"""

from __future__ import annotations

import os

# pygame prints a banner on import, to stdout, which a command may use for its
# answer. Set here, before anything imports pygame, so it holds for every entry
# point. The versions it shows go in the manifest instead.
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
