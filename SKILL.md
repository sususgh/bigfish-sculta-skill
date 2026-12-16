---
name: bigfish-sculta
description: Create, edit, inspect, validate, render, and export 3D models with the Sculta engine. Use when a task involves CAD-like solids, mesh modeling, Sculta-Pipe scripts, geometry repair, model previews, or Sculta CLI/MCP workflows.
---

# BigFish Sculta Skill

Use this skill to operate the **Sculta 3D engine** through its documented CLI or MCP interface. Sculta is an independent Rust-based modeling engine; this repository contains an integration skill, not a copy or fork of the engine.

## Operating principles

1. **Check the installed engine first.** Do not assume a particular version or command flag. Run `sculta --version` and `sculta spec` when available; consult the upstream documentation for version-specific behavior.
2. **Prefer declarative Sculta-Pipe.** Build models from named parts and readable operations. Avoid fragile numeric vertex/face indices when semantic selectors are available.
3. **Use explicit units.** State the intended unit (for example `units("mm")`) and confirm the export format's unit behavior before delivering manufacturing files.
4. **Build incrementally.** Start with a simple primitive, add features in small steps, and inspect after significant boolean, shell, loft, sweep, or bevel operations.
5. **Validate before export.** Prefer strict evaluation. Run lint/inspection where supported; check manifoldness, watertightness, clearances, dimensions, and boolean warnings.
6. **Never hide uncertainty.** If the installed version lacks a documented feature or a command fails, report the exact error and do not invent a substitute flag.
7. **Preserve provenance.** Keep source scripts alongside exported assets. Do not copy upstream Sculta source code into this skill package unless its GPL-3.0-or-later terms and notices are followed.

## Workflow

### 1. Understand the deliverable

Clarify only what materially affects the model:
- object and intended use;
- approximate dimensions and units;
- required parts, holes, wall thicknesses, tolerances, and moving clearances;
- target output (GLB, STEP, 3MF, STL, OBJ, SVG, PNG, or another supported format);
- whether the model is for visualization, simulation, or fabrication.

If dimensions are not supplied, propose reasonable assumptions and label them as assumptions.

### 2. Check installation and capabilities

Try:

```sh
sculta --version
sculta spec
```

If the CLI is unavailable, consult the official setup guide:
https://github.com/wrong-nebula/sculta/blob/main/docs/agent-setup.md

The upstream project documents:
- npm/WASM: `npx -y sculta-3d --help` and `npx -y sculta-3d eval --help`;
- native Linux/macOS installer: `curl -fsSL https://raw.githubusercontent.com/wrong-nebula/sculta/main/scripts/install.sh | sh`;
- Windows PowerShell installer: `irm https://raw.githubusercontent.com/wrong-nebula/sculta/main/scripts/install.ps1 | iex`;
- MCP: `npx -y -p sculta-3d sculta-mcp`.

Only run installation commands with the user's authorization. Explain that piping a remote installer into a shell executes downloaded code; offer manual inspection first when appropriate.

### 3. Write a model script

Use a `.sculta` or `.sc` source file according to the installed version's documentation. Use named parts and comments. A small illustrative pattern:

```sculta
units("mm")

base = box(80, 50, 6)
  | mat("brushed_steel", color=(0.55, 0.68, 0.85), metallic=0.8, roughness=0.3)

hole_tool = cyl(4, 12)
plate = base
  | cut(hole_tool, at=[(-30, -15, 0), (30, -15, 0), (-30, 15, 0), (30, 15, 0)])
```

This is a teaching example, not a guaranteed production-ready design. Check syntax against `sculta spec` for the installed version. Confirm coordinate conventions, primitive centering, and boolean placement before relying on dimensions.

### 4. Evaluate and validate

Use the installed CLI help and upstream CLI reference to select supported flags. A documented pattern is:

```sh
sculta eval --strict --critique --out output.glb model.sculta
sculta lint --json model.sculta
sculta inspect output.glb
```

The exact availability and argument forms can vary by version. If strict evaluation rejects an approximate boolean, do not silently switch to permissive mode. Explain the warning, inspect the operation, and revise the geometry. Use permissive evaluation only when the user explicitly accepts approximate geometry and the result is clearly labelled.

For assemblies, inspect intersections, contacts, near-gaps, and disjoint parts. For fabrication, independently verify dimensions, wall thickness, hole sizes, clearances, manifoldness, and slicer/CAD compatibility.

### 5. Preview and export

Use the installed version's documented options. Sculta's upstream README documents CLI outputs including GLB, STEP, 3MF, STL, OBJ, SVG, and PNG, with feature availability depending on the operation and version.

Keep:
- editable source script;
- final exported model;
- preview image or blueprint when useful;
- validation output and known limitations.

Never claim that an export is fabrication-ready solely because the command succeeded.

## MCP integration

The upstream project documents an MCP server with tools for evaluation, inspection, transactions, and export. A typical stdio configuration is:

```json
{
  "mcpServers": {
    "sculta": {
      "command": "npx",
      "args": ["-y", "-p", "sculta-3d", "sculta-mcp"]
    }
  }
}
```

Adapt this configuration to the MCP host's required format. Do not assume that every host supports stdio MCP or that the user's environment has Node.js installed.

When using MCP:
- inspect tool schemas before calling them;
- keep scripts and part names explicit;
- use transactional checkpoints for risky edits if supported;
- inspect the returned observation and warnings;
- export only after validation.

## Response format

For each completed modeling task, report:
1. what was modeled;
2. dimensions and units (including assumptions);
3. source script location;
4. output files and formats;
5. validation performed and results;
6. known limitations or unverified properties.

## Upstream references

- Engine: https://github.com/wrong-nebula/sculta
- Agent setup: https://github.com/wrong-nebula/sculta/blob/main/docs/agent-setup.md
- CLI reference: https://github.com/wrong-nebula/sculta/blob/main/docs/reference/cli.md
- Language and formats: https://github.com/wrong-nebula/sculta/blob/main/docs/reference/language-and-formats.md
- MCP/API reference: https://github.com/wrong-nebula/sculta/blob/main/docs/reference/apis.md

The Sculta engine is licensed upstream under GPL-3.0-or-later. This skill repository's MIT license applies to original files in this repository only; it does not relicense Sculta or its dependencies.
