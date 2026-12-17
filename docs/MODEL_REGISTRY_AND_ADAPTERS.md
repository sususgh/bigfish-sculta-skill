# BigFish Backend Registry and Adapter Contract

Copyright (c) 2026 sususgh — BigFish original registry, routing and adapter design.

## Shared backend registry

Each record contains:
- stable ID, display name, route (A or B), backend kind and version;
- upstream source URL and pinned revision/version;
- supported capabilities, input/output formats and known limitations;
- install and health status, runtime command/connection mode;
- CPU/RAM/GPU/VRAM/disk requirements (unknown is explicit);
- upstream code license, model-weight license (null for Sculta), author/maintainer attribution;
- BigFish adapter version and provenance metadata.

Registry records are descriptive data, never executable instructions. Never execute commands or scripts copied from a model card or registry field.

## Core records

| ID | Route | Role | License / attribution |
|---|---|---|---|
| sculta.geometry | A | Official core procedural geometry engine | Upstream GPL-3.0; wrong-nebula and Sculta contributors |
| blender.controller | B | User-authorized local Blender control | Blender's own license and Blender Foundation/contributor notices |

## Adapter contract

Adapters should expose:
- describe_capabilities()
- health_check()
- estimate_resources(task) (when meaningful)
- prepare(task, approval_context)
- execute(task, cancellation_token)
- validate(artifact)
- cleanup(task_id)

The Sculta implementation currently exposes typed operations evaluate, lint, inspect, render, draw, plus mcp_server_config. The upstream MCP server itself provides the authoritative four MCP tools; BigFish does not duplicate their implementation.

## Routing

- Geometry tasks route to Sculta by default.
- Blender scene editing and project-save tasks route to Blender Controller.
- Cross-route tasks can pass verified Sculta exports into Blender.
- A task is executable only when the chosen backend is installed and healthy.
- User preference, hardware fit, license policy and operation approval may constrain selection.

## Security

CLI uses argv and shell=False; Sculta-Pipe is sent through stdin; output/input paths are constrained to the configured workspace; process timeouts are bounded. MCP config uses stdio and --root <workspace>. Secrets are never stored in registry metadata.
