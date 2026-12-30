# BigFish Blender MCP bridge

This MCP server is the DSH-facing half of the integration. It preserves the existing `bigfish-sculta-skill`; it does not replace it.

## Requirements

- Python 3.10+
- Blender with the companion `dsh_blender_bridge` add-on enabled
- DSH host that supports local stdio MCP servers
- `mcp` Python package

Install the MCP server dependencies in a dedicated environment:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
python -m pip install -e .
```

Set environment variables for the MCP process:

- `DSH_BLENDER_URL=http://127.0.0.1:8765`
- `DSH_BLENDER_TOKEN=<the same random token configured in Blender add-on preferences>`

Example MCP stdio server entry (adapt the executable path to your Python environment):

```json
{
  "mcpServers": {
    "bigfish-blender": {
      "command": "C:\\path\\to\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\bigfish-sculta-skill\\blender_mcp\\server.py"],
      "env": {
        "DSH_BLENDER_URL": "http://127.0.0.1:8765",
        "DSH_BLENDER_TOKEN": "REPLACE_WITH_THE_SAME_LOCAL_TOKEN"
      }
    }
  }
}
```

Do not commit a real token to Git. Keep the token local to the user's machine.

## First connection test

1. Start Blender and click **Start DSH Bridge** in the add-on preferences.
2. Open `http://127.0.0.1:8765/health` in the same Windows computer; expect JSON with `"ok": true`.
3. Configure the MCP stdio server in DSH and restart/reload its MCP tools.
4. Call `blender_health`, then `blender_create_cube`, then `blender_inspect_scene`.
5. Assign a material with `blender_set_active_material_color`.

If step 2 fails, troubleshoot the Blender add-on. If step 2 works but DSH cannot list/call the tools, troubleshoot the DSH MCP registration. A Skill file alone does not register MCP tools.

The initial action set is deliberately allowlisted. It does not execute arbitrary Python, shell commands, or scripts sent by the model.


## Expanded modeling and animation tools (0.2)

The current development branch also exposes:
- Primitive mesh creation: plane, cone, torus and Suzanne.
- Exact-name object selection.
- Non-destructive modifier stack: bevel, subdivision surface, solidify, mirror, array, decimate and weighted normal.
- Explicit modifier application (destructive to the stack; use only when intended).
- Smooth polygon shading.
- Principled BSDF material creation with base color, metallic and roughness.
- Transform keyframes, named pose-bone keyframes, scene frame-range setup, and a basic armature builder that attempts automatic weights for the selected character mesh. Smart UV Project unwrap is also available.
- Still rendering to an explicit output path (requires a valid camera and render engine).

These are real Blender operations, but they are not a complete character sculpting, retopology, auto-rigging or motion-generation system. Those require dedicated tools and separate integration/testing. Rendering and file saving write files to disk; specify the destination deliberately.


Basic rigging accepts an explicit skeleton definition (bone names, head/tail coordinates and optional parent bone names). It attempts Blender automatic weights for the active mesh; this can fail on unsuitable topology and must be inspected manually. This is a starter rigging utility, not a production auto-rigging solution.


## Advanced modeling tools (Blender bridge 0.3.0)

The companion add-on now advertises additional allowlisted operations, and this MCP server exposes matching tools:

- Sculpt preparation: `blender_sculpt_refine_mesh`, `blender_clean_mesh_topology`, `blender_add_multires_sculpt_levels`.
- Character workflow: `blender_inspect_skin_weights`, `blender_repair_skin_weights`, `blender_generate_starter_action`, `blender_preview_character_action`.
- Materials and UV: `blender_create_procedural_pbr_material`, `blender_pack_uv_islands`, `blender_bake_pbr_texture`.

These are executable Blender operations, not claims of a complete neural sculpting or texture-generation model. Voxel remesh prepares topology but does not sculpt semantic facial features, hair or garment folds. Weight repair normalizes existing weights but cannot infer missing influences. Starter actions are deterministic templates, not motion capture. Procedural node materials and Cycles baking are not neural image-to-texture generation. Read `../scripts/addons/dsh_blender_bridge/ADVANCED_WORKFLOWS.md` for limits and validation.

Restart Blender after updating the add-on, restart/reload the MCP server in DSH, then call `blender_available_actions` to confirm that the installed bridge advertises the 0.3.0 actions.


## Windows quick setup

From PowerShell, run this script from the checked-out repository:

```powershell
cd .\blender_mcp
.\setup_windows.ps1
```

The script creates an isolated `.venv`, installs this MCP server, generates a fresh 256-bit local bearer token, and writes a DSH MCP server configuration to:

`%LOCALAPPDATA%\BigFish\BlenderBridge\dsh-mcp-config.json`

It stores the matching token at:

`%LOCALAPPDATA%\BigFish\BlenderBridge\bridge-token.txt`

Paste that token into the Blender add-on preferences. Then start the add-on and add the generated `mcpServers.bigfish-blender` entry to DSH's MCP settings. The script does not silently modify unknown DSH configuration files, install Blender, or install the separate Blender add-on.

To verify the bridge before configuring DSH, open `http://127.0.0.1:8765/health` after clicking **Start DSH Bridge**. Then reload DSH MCP tools and call `blender_health` and `blender_inspect_scene`.

The token is a local credential: never paste it into chat, commit it, or expose port 8765 outside the loopback interface.


## Install the Blender add-on on Windows

After starting Blender once (so it creates its user profile), run this from PowerShell in the `blender_mcp` directory:

```powershell
.\install_blender_addon.ps1
```

The installer downloads the two companion add-on source files from the pinned `feature/dsh-blender-control` branch and installs them into each detected Blender user profile under `%APPDATA%\Blender Foundation\Blender\<version>\scripts\addons\dsh_blender_bridge`. Existing copies are backed up with a timestamp. Restart Blender, enable **DSH Blender Control Bridge**, enter the token generated by `setup_windows.ps1`, and click **Start DSH Bridge**. The installer does not silently enable add-ons or start Blender.

If your Blender installation uses a custom user scripts directory, pass it with `-BlenderConfigRoot`. If Blender is running during installation, restart it before enabling the add-on.


## Non-destructive local smoke test

After the Blender add-on is enabled and **Start DSH Bridge** has been clicked, run:

```powershell
.\test_bridge.ps1
```

This checks the unauthenticated health endpoint, advertised actions, and an authenticated `inspect_scene` request. It does not create or modify scene objects. A passing local test verifies the Blender add-on HTTP bridge only; DSH MCP registration still needs its own `blender_health` and `blender_inspect_scene` calls.
