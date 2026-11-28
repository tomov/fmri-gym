"""Engine adapters. Construct one per game block via :func:`get_adapter`."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .base import EnvAdapter


def get_adapter(backend: str, spec: dict) -> EnvAdapter:
    """Construct the :class:`~.base.EnvAdapter` wrapper for one game block.

    A fresh instance is built for every game block (it wraps the underlying
    engine env), so per-block state never leaks between blocks. Lazy imports
    keep optional deps (ale_py, stable_retro, ...) from being required unless
    that backend is built.

    :param backend: backend id from the game phase (``"ale"``, ``"retro"``, ...).
    :param spec: the game-phase config dict, passed to the env's constructor.
    :return: a backend-specific :class:`~.base.EnvAdapter` wrapping a live env.
    :raises ValueError: if ``backend`` is unknown.
    """
    if backend == "ale":
        from .ale import ALEAdapter
        return ALEAdapter(spec)
    if backend == "boardgames":
        from .boardgames import BoardGamesAdapter
        return BoardGamesAdapter(spec)
    if backend == "retro":
        from .retro import RetroAdapter
        return RetroAdapter(spec)
    if backend == "gym":
        from .default import DefaultAdapter
        return DefaultAdapter(spec)
    if backend == "vgdl":
        from .vgdl import VGDLAdapter
        return VGDLAdapter(spec)
    if backend == "crafter":
        from .crafter import CrafterAdapter
        return CrafterAdapter(spec)
    if backend == "minihack":
        from .minihack import MiniHackAdapter
        return MiniHackAdapter(spec)
    if backend == "stk":
        from .stk import STKAdapter
        return STKAdapter(spec)
    if backend == "rushhour":
        from .rushhour import RushHourAdapter
        return RushHourAdapter(spec)
    if backend == "baba":
        from .baba import BabaAdapter
        return BabaAdapter(spec)
    if backend == "baba_auto":
        from .baba_auto import BabaAutoAdapter
        return BabaAutoAdapter(spec)
    if backend == "arc3":
        from .arc3 import Arc3Adapter
        return Arc3Adapter(spec)
    if backend == "vizdoom":
        from .vizdoom import VizDoomAdapter
        return VizDoomAdapter(spec)
    if backend == "coom":
        from .coom import COOMAdapter
        return COOMAdapter(spec)
    if backend == "nethack":
        from .nethack import NetHackAdapter
        return NetHackAdapter(spec)
    if backend == "nethack_gym":
        from .nethack_gym import NetHackGymAdapter
        return NetHackGymAdapter(spec)
    if backend == "soccar":
        from .soccar import SoccarAdapter
        return SoccarAdapter(spec)
    if backend in ("aigamestore", "p5"):
        from .aigamestore import AIGameStoreAdapter
        return AIGameStoreAdapter(spec)
    raise ValueError(f"unknown backend: {backend!r}")
