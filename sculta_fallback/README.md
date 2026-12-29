# Sculta fallback backend for DSH BigFish

This backend lets BigFish create and export geometry when Blender, the Blender bridge, or a separate AI modeling application is unavailable.

## What Sculta does (and does not do)

Sculta is a deterministic pure-Rust geometry engine, not an AI model and not a desktop sculpting application. BigFish remains the reasoning/model-authoring agent: it converts the user's request into Sculta-Pipe instructions. Sculta executes those instructions, checks geometric invariants, renders previews, and exports files.

Best fit:
- Parametric CAD and hard-surface parts: brackets, enclosures, gears, flanges, pipes, mechanical assemblies.
- Watertight mesh generation, boolean operations, bevel/shell/subdivision, patterns, lofts, threads and text.
- GLB, STEP, 3MF, STL, OBJ, PNG and SVG outputs.

Not a Blender replacement for:
- Organic sculpting, detailed character anatomy, production retopology, texture painting, full PBR texture authoring, character rigging or animation.
- Editing a live Blender scene or controlling desktop windows.

## Install options

### Option A — no Rust toolchain (recommended if Node.js 18+ exists)

Register a second stdio MCP server in the DSH MCP host:

\`\`\`json
{
  "mcpServers": {
    "sculta": {
      "command": "npx",
      "args": ["-y", "-p", "sculta-3d", "sculta-mcp"]
    }
  }
}
\`\`\`

On Windows, if the host cannot resolve \`npx\`, use the absolute path to \`npx.cmd\` as \`command\`. This npm/WASM route requires Node.js 18 or newer and network access for the first package download. It does not require Blender, a GPU, or Rust.

### Option B — build the user's own scultaT source

Repository: https://github.com/sususgh/scultaT

Requirements: Git and Rust/Cargo (workspace declares Rust 1.82). Build from a clone of the user's repository:

\`\`\`powershell
git clone https://github.com/sususgh/scultaT.git
cd scultaT
cargo build --release
\`\`\`

Register the resulting \`target/release/sculta-mcp.exe\` (Windows) or \`target/release/sculta-mcp\` (Linux/macOS) as a stdio MCP server. Use the actual absolute path. This builds the user's fork rather than silently substituting another repository.

Do not run an installer script from an unrelated repository or claim that a binary from another publisher was built from \`sususgh/scultaT\`.

## BigFish routing policy

At the start of every 3D task, check which backends are actually exposed by the DSH host:

1. If Blender MCP is connected and the task needs a live Blender scene, organic sculpting, Blender-specific modifiers, rigging, animation or rendering, use Blender.
2. If Blender is unavailable, the bridge is disconnected, or no separate AI modeling application is installed, but Sculta MCP is connected, use Sculta for supported parametric/hard-surface geometry. Do not stop at a text-only tutorial.
3. If both are connected, choose by task type. Use Sculta for fast parametric CAD and strict watertight geometry; use Blender for scene-centric and organic workflows. A Sculta GLB can be imported into Blender when Blender later becomes available.
4. If neither backend is connected, report the exact missing dependency and provide setup instructions. Never claim that a model was generated or saved when no tool executed.

Use the actual tool names exposed by the MCP host. The Sculta server exposes four tools: \`eval\`, \`inspect\`, \`tx\`, and \`export\` (the host may namespace them under the server name).

## Required generation workflow

1. Translate the request into a concise parametric design plan: dimensions, units, named parts, interfaces/clearances, material appearance, and required output formats. Ask only for dimensions that materially affect fit or function; otherwise state reasonable assumptions.
2. Read the current language reference using Sculta \`inspect\` (or \`spec\` via CLI) when an unfamiliar operator is needed. Use Z-up coordinates. Use \`units("mm")\` for mechanical/3D-printing work; otherwise select the output-appropriate unit.
3. Write one complete Sculta-Pipe script for the part or assembly. Prefer named parts and shared scalar parameters. Use boolean, pattern, loft, thread and modifier operators as appropriate.
4. Execute with strict validation. Never silently disable strict mode to make a failed model pass. If strict evaluation fails, inspect the error and revise the geometry.
5. Inspect the result. For a solid, verify \`WT=ok\`, \`NM=0\`, finite geometry and sensible bounding dimensions. Run \`inspect(lint=true)\` for the deterministic craftsmanship/contact checks when relevant.
6. Generate a preview (PNG; optionally SVG blueprint) and inspect it before delivery. For multi-part assemblies, export with \`scene: true\`.
7. Export the user's requested format, normally \`.glb\` for general 3D interchange, \`.step\` for CAD, \`.3mf\` for 3D printing, plus a \`.png\` preview. State exact output paths and validation results.

## Example request-to-model script

For a simple millimetre mounting plate with four clearance holes:

\`\`\`text
units("mm")
plate = box(80, 50, 6)
  | mat("anodized_aluminium", color=(0.55, 0.62, 0.70), metallic=0.85, roughness=0.28)
  | cut(cyl(3.2, 8, at=[(-30,-15,0), (-30,15,0), (30,-15,0), (30,15,0)]))
\`\`\`

Evaluate strictly and request outputs in the same MCP call where supported, or use the CLI:

\`\`\`powershell
npx -y sculta-3d eval --strict --unit mm --out bracket.glb --render bracket.png --draw bracket.svg bracket.sculta
\`\`\`

The example is illustrative; the agent must inspect the actual result and adapt the script to the user's dimensions.

## Output and safety boundaries

- Ask before overwriting an existing file or writing outside the user's chosen project/output folder.
- Do not use arbitrary shell execution as a substitute for the Sculta MCP API.
- Do not claim a GLB is a native Blender project. Sculta's \`.blend\` export is a separate optional Blender-dependent path; GLB/STEP/3MF/STL/OBJ/PNG/SVG are the standalone fallback outputs.
- Do not claim watertightness unless strict evaluation actually succeeds and reports it.
- Sculta's engine is not an AI model: BigFish must author the geometry script and Sculta executes it.
- Respect Sculta's GPL-3.0-or-later license and preserve notices when redistributing modified binaries or combined distributions. Review the current repository license before packaging.
