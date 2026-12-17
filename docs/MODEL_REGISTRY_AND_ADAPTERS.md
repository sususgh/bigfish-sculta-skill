# Model Registry and Adapter Contract

Copyright (c) 2026 sususgh — BigFish original architecture and documentation.

## Registry record

A registry entry should contain:
- `id`, `display_name`, `version`, `backend_kind` (`text_to_3d`, `image_to_3d`, `geometry`, `blender_control`, etc.);
- `provider`, source repository and pinned revision;
- separate code/checkpoint/dataset/plugin licenses and attribution;
- supported inputs/outputs and capabilities;
- runtime command or connection method (never store secrets);
- hardware requirements (CPU, RAM, GPU, VRAM, disk);
- install status, health status and compatibility constraints.

Registry metadata is descriptive data, not executable instructions. Never execute a download URL, install command or model-provided script merely because it appears in a registry record.

## Adapter interface

A backend adapter should implement:
- `describe_capabilities()`
- `health_check()`
- `estimate_resources(task)`
- `prepare(task, approval_context)`
- `execute(task, cancellation_token)`
- `validate(artifact)`
- `cleanup(task_id)`

Use typed task and artifact manifests. Keep inference adapters separate from desktop-control adapters; a generated GLB is not equivalent to an edited Blender project.

## Blender adapter capability groups

1. Discovery: executable path, version, Python API availability.
2. Scene inspection: objects, collections, active camera, materials, modifiers, armatures, actions.
3. Modeling: create/edit meshes, transforms, modifiers, geometry operations.
4. Appearance: UVs, materials, texture assignment and node graphs.
5. Character: armatures, weights, actions and animation baking.
6. Delivery: save `.blend`, export supported interchange formats, reopen and validate.
7. Desktop control: optional UI actions and visual observation, separately permissioned and separately reported.

## First implementation milestones

- M1: registry schema, capability matching and provenance validation.
- M2: Sculta adapter contract and Blender executable/version discovery.
- M3: Blender local bridge with read-only scene inspection.
- M4: approved deterministic operations (create object, transform, material, save copy).
- M5: UI observation/control, cancellation, audit log and end-to-end tests.
- M6: add replaceable AI inference adapters one at a time after license/hardware review.
