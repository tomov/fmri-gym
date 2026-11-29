"""Engine adapters. Construct one per game block via :func:`get_adapter`."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .base import EnvAdapter, Latency


def get_adapter(backend: str, spec: dict, latency: Latency | None = None) -> EnvAdapter:
    """Construct the :class:`~.base.EnvAdapter` wrapper for one game block.

    A fresh instance is built for every game block (it wraps the underlying
    engine env), so per-block state never leaks between blocks. Lazy imports
    keep optional deps (ale_py, stable_retro, ...) from being required unless
    that backend is built.

    :param backend: backend id from the game phase (``"ale"``, ``"retro"``, ...).
    :param spec: the game-phase config dict, passed to the env's constructor.
    :param latency: when the rig shows and sounds a frame, for a game that lines its
        play up with it; ``None`` when no rig plays the block.
    :return: a backend-specific :class:`~.base.EnvAdapter` wrapping a live env.
    :raises ValueError: if ``backend`` is unknown.
    """
    if backend == "ale":
        from .ale import ALEAdapter
        return ALEAdapter(spec, latency)
    if backend == "retro":
        from .retro import RetroAdapter
        return RetroAdapter(spec, latency)
    if backend == "gym":
        from .default import DefaultAdapter
        return DefaultAdapter(spec, latency)
    if backend == "vgdl":
        from .vgdl import VGDLAdapter
        return VGDLAdapter(spec, latency)
    if backend == "crafter":
        from .crafter import CrafterAdapter
        return CrafterAdapter(spec, latency)
    if backend == "minihack":
        from .minihack import MiniHackAdapter
        return MiniHackAdapter(spec, latency)
    if backend == "stk":
        from .stk import STKAdapter
        return STKAdapter(spec, latency)
    if backend == "rushhour":
        from .rushhour import RushHourAdapter
        return RushHourAdapter(spec, latency)
    if backend == "stepmania":
        from .stepmania import StepManiaAdapter
        return StepManiaAdapter(spec, latency)
    if backend == "baba":
        from .baba import BabaAdapter
        return BabaAdapter(spec, latency)
    if backend == "baba_auto":
        from .baba_auto import BabaAutoAdapter
        return BabaAutoAdapter(spec, latency)
    if backend == "arc3":
        from .arc3 import Arc3Adapter
        return Arc3Adapter(spec, latency)
    if backend == "vizdoom":
        from .vizdoom import VizDoomAdapter
        return VizDoomAdapter(spec, latency)
    if backend == "coom":
        from .coom import COOMAdapter
        return COOMAdapter(spec, latency)
    if backend == "nethack":
        from .nethack import NetHackAdapter
        return NetHackAdapter(spec, latency)
    if backend in ("aigamestore", "p5"):
        from .aigamestore import AIGameStoreAdapter
        return AIGameStoreAdapter(spec, latency)
    raise ValueError(f"unknown backend: {backend!r}")
