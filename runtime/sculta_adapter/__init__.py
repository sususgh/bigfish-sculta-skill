# Copyright (c) 2026 sususgh — BigFish original integration code.
# Sculta is an independent third-party project; see THIRD_PARTY_NOTICES.md.
"""BigFish adapter for the upstream Sculta CLI and stdio MCP server."""
from .adapter import ScultaAdapter, ScultaConfig, ScultaError
__all__ = ["ScultaAdapter", "ScultaConfig", "ScultaError"]
