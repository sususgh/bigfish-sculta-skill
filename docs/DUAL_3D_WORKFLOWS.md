# BigFish Dual 3D Workflows

Copyright (c) 2026 sususgh — BigFish integration design and original implementation.
Third-party software, models, weights, plugins, and assets retain their own authorship and licenses.

BigFish exposes two separate 3D production routes behind one orchestration layer. They share task descriptions, capability discovery, asset metadata, provenance, validation, and delivery reporting, but they must not be conflated.

## Route A — AI-generated 3D assets

Purpose: generate a mesh/asset from text, one or more images, or structured prompts using a replaceable inference backend.

Pipeline:
1. Parse brief and target constraints (asset type, style, dimensions, topology/quality budget, output format).
2. Query the model registry for compatible text-to-3D or image-to-3D backends.
3. Check model code license, weight license, source, version, runtime, hardware, disk and VRAM requirements.
4. Ask before downloading large weights or running installers.
5. Run inference through a backend adapter; preserve model/version/config provenance.
6. Validate mesh, scale, normals, topology, textures/material channels and export.
7. Optionally pass the generated asset to Route B / Blender for cleanup, UVs, rigging, animation or scene assembly.

Candidate backends are optional, not bundled or assumed installed: TRELLIS.2, Step1X-3D, TripoSR and future compatible models. Each code repository, checkpoint, dataset and dependency needs its own license review.

## Route B — AI controls the installed Blender application

Purpose: BigFish operates Blender on the user's computer to create and edit a real project, not merely return a generated mesh.

Blender is the required target application for this route. The integration should:
- discover Blender executable, version, installation path and supported Python API;
- connect through a local, authenticated, permission-scoped bridge/add-on;
- use Blender's Python API (`bpy`) for deterministic scene/object/mesh/material/UV/rig/animation operations;
- use desktop/UI automation only where actual GUI interaction or visual inspection is needed;
- observe application state and capture evidence (scene inventory, operation result, render/viewport screenshot when supported);
- save editable `.blend` projects and export requested formats;
- verify the saved file by reopening or running a separate validation pass.

The system must distinguish headless scripting from GUI control. Headless Blender is suitable for deterministic batch operations; it does not mean the visible desktop was controlled. GUI automation is a separate capability and must report exactly what it did.

### Safety and user control

- Require explicit user approval before installing Blender, add-ons, model weights, scripts, or dependencies.
- Show planned file writes, output directory, and overwrite behavior; never overwrite user assets without approval.
- Bind desktop control to the user's authorized local session. Do not bypass OS permissions, login, UAC, or security prompts.
- Provide pause, cancel, and emergency stop.
- Use least privilege; no arbitrary shell commands from model output.
- Treat imported files, scene text, add-ons, and external assets as untrusted input.
- Keep a task log and allow undo/rollback where possible.

## Shared architecture

```text
BigFish Skill / Host LLM
        |
Task Planner + Capability Router
        |
Shared Model Registry + Provenance + Policy Gate
        |
        +-- Route A: 3D Inference Adapter Interface
        |       +-- TRELLIS.2 adapter (optional)
        |       +-- Step1X-3D adapter (optional)
        |       +-- TripoSR adapter (optional)
        |       +-- future adapters
        |
        +-- Route B: Blender Control Adapter
                +-- Blender discovery/version probe
                +-- local authenticated bridge / add-on
                +-- bpy operation executor
                +-- optional desktop UI controller
        |
Sculta Geometry Adapter (optional, independent backend)
        |
Shared Validation, Export, Asset Manifest and Delivery Report
```

## Replaceable adapter contract

Each backend advertises:
- stable backend ID and version;
- supported task types and input/output formats;
- install/runtime status;
- hardware and dependency requirements;
- code, weights, plugin and asset license references;
- capability limits and known constraints;
- health-check and validation methods.

The router selects a backend by capability match, user preference, hardware fit, availability and license policy. No backend is hard-coded as the only implementation.

## Delivery states

Use explicit states: planned, backend-ready, executing, generated, exported, validated, tested, failed, cancelled. A file is not "exported" until it exists; a Blender scene is not "tested" until a real open/reopen or validation operation succeeds. A screenshot is not proof of successful file export by itself.

## Attribution and licensing

BigFish's original adapter, orchestration, registry, workflows and documentation carry the BigFish project copyright and repository license. Blender remains Blender, with its own GPL license and upstream notices. Do not relicense Blender or imply BigFish owns Blender. Keep third-party notices and model-weight licenses separate. Review distribution boundaries before bundling Blender Python scripts/add-ons or distributing combined artifacts.
