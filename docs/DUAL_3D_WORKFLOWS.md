# BigFish Dual 3D Workflows

Copyright (c) 2026 sususgh — original BigFish orchestration and adapter work.
Sculta and Blender remain independent third-party projects with their own authors and licenses.

## Route A — Sculta is the official core geometry engine

Upstream: https://github.com/wrong-nebula/sculta

BigFish delegates geometry construction and validation to Sculta rather than recreating its kernel. The integration surface is:

- Native/WASM CLI for deterministic Sculta-Pipe evaluation, strict checks, lint, inspect, render, draw and export.
- Upstream stdio MCP server (sculta-mcp) exposing eval, inspect, tx, and export.
- BigFish adapter for process lifecycle, version probing, typed inputs, workspace confinement, timeouts, error propagation, output verification and provenance.

Sculta is a procedural geometry engine, not a neural text/image-to-3D checkpoint. Do not list model weights for it. Do not duplicate its boolean kernel, bevel, shell, loft, sweep, mesh processing, lint, renderer or exporters.

## Route B — Blender Controller

Retain runtime/blender_controller as a separate user-authorized local application controller. Its current prototype exposes limited operations through an authenticated loopback bridge. It is not yet a full visible desktop GUI automation system. Report headless bpy operations and visible GUI control as different capabilities.

## Shared architecture

    User / Host LLM
          |
    BigFish Task Planner + Policy Gate
          |
    Shared Backend Registry + Provenance
          |
    Capability Router / Task Scheduler
          |
          +-- Route A: Sculta Adapter
          |      +-- Sculta CLI
          |      +-- Sculta stdio MCP (upstream tools)
          |
          +-- Route B: Blender Controller
                 +-- local authenticated bridge
                 +-- bpy operations
                 +-- future visual desktop automation
          |
    Shared validation, artifact manifest, audit log and delivery report

## Task routing policy

- geometry.* tasks default to sculta.geometry.
- blender.* scene/project operations route to blender.controller.
- Cross-route workflows may create geometry with Sculta, then import/inspect/refine it in Blender.
- A backend must be installed and healthy before execution; registry metadata alone is not proof of availability.
- Ambiguous tasks require an explicit route decision rather than silently invoking a different tool.

## Security boundaries

Sculta CLI execution uses argv without a shell, stdin for Sculta-Pipe, a configured working directory, bounded timeouts and workspace path checks. The MCP server is a host-launched stdio process configured with Sculta's --root restriction. Blender remains loopback-only and authenticated. Neither route may execute arbitrary shell commands derived from model-generated text.

## Status semantics

A committed adapter is not an installed engine. A generated artifact is not a validated artifact. MCP config generation is not proof the host connected. A background Blender script is not visible desktop control. Report each milestone separately.

## Licensing and attribution

Sculta's upstream code is GPL-3.0. Preserve wrong-nebula and contributor notices and the complete upstream license when redistributing covered Sculta material. BigFish-authored integration code is independently identified and governed by the BigFish repository's own license where legally applicable. If distributing a combined or derivative work, review and satisfy GPL-3.0 obligations; separate folders do not automatically make combined distribution independent.
