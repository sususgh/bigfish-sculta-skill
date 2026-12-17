# BigFish Shared Orchestrator

Copyright (c) 2026 sususgh — original BigFish orchestration code.

The registry and router are shared by both workflows:

- Route A: sculta.geometry — Sculta CLI/MCP geometry backend.
- Route B: blender.controller — BigFish's local Blender controller.

The registry stores metadata and capabilities, not executable instructions or
secrets. The router selects by capability and explicit backend preference.
This initial version is deterministic and intentionally does not claim
automatic hardware optimization or full desktop GUI control.
