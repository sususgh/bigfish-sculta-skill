# BigFish Runtime (MCP)

The runtime is a local tool gateway. It does not bundle Sculta, Blender, AI model weights, or a game engine.

## Requirements

- Node.js 18+
- Sculta is launched on demand through `npx -y sculta-3d`.
- Blender is optional and is detected through `BLENDER_BIN` or PATH.
- AI 3D/PBR services are optional remote/local HTTP endpoints.

## Install and run

```powershell
cd runtime
npm install
npm run build
npm start
```

Register the built server in the DSH MCP configuration (merge this entry; do not overwrite existing servers):

```json
{
  "mcpServers": {
    "bigfish": {
      "command": "node",
      "args": ["C:/absolute/path/to/bigfish-sculta-skill/runtime/dist/index.js"],
      "env": {
        "BIGFISH_WORKSPACE": "D:/BigFish-Workspace"
      }
    }
  }
}
```

Connect Sculta separately using its official MCP server:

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

The `bigfish` server provides orchestration and smoke-test tools. The `sculta` server provides the native geometry tools (`eval`, `inspect`, `tx`, `export`). Both entries are required for the intended DSH workflow.

## Tools exposed

- `bigfish_status`: runtime and configured backend discovery.
- `sculta_smoke_test`: create a known parametric solid using the official Sculta CLI and verify the exported GLB exists and is non-empty.
- `blender_status`: discover Blender and report its version.
- `blender_pipeline_test`: generate a test asset with UVs, base-color and roughness textures, a simple armature and keyframed motion; export GLB and verify the artifact.
- `text3d_backend_probe`: check the direct TRELLIS text-to-3D backend readiness.
- `ai3d_text_to_3d`: send a chat prompt to the TRELLIS text-conditioned backend and save a verified GLB.
- `ai3d_backend_probe`: check the TRELLIS.2 image-to-3D backend health URL.
- `ai3d_image_to_3d`: send a workspace image to TRELLIS.2 and save a verified GLB.
- `pbr_backend_probe`: check the TRELLIS.2 PBR texturing backend health URL.
- `pbr_mesh_texturing`: send a workspace mesh and reference image for PBR texturing.
- `artifact_list`: list files created under the configured workspace.

## Connect the direct text-to-3D service

A reference implementation is provided in `backends/trellis-text-service`. It uses Microsoft's official TRELLIS text-conditioned pipeline and accepts a natural-language prompt.

Set these MCP server environment variables:

```text
BIGFISH_TEXT3D_URL=http://GPU-HOST:8092
BIGFISH_TEXT3D_HEALTH_URL=http://GPU-HOST:8092/health
BIGFISH_TEXT3D_TOKEN=<bearer-token>
```

See `backends/trellis-text-service/README.md` for model selection and deployment. The upstream project documents Linux and NVIDIA GPU requirements (16 GiB VRAM general minimum); larger text checkpoints may need more. The text-conditioned model is direct prompt-to-3D, but upstream recommends image-conditioned generation for better detail and creativity. The service defaults to refusing weight downloads.

## Connect the TRELLIS.2 GPU service

A reference implementation is provided in `backends/trellis2-service`. It exposes image-to-3D and mesh-texturing endpoints using Microsoft's upstream TRELLIS.2 pipelines. Deploy it on a separate Linux/NVIDIA host that meets the upstream 24 GiB VRAM requirement.

Set these MCP server environment variables:

```text
BIGFISH_AI3D_URL=http://GPU-HOST:8091
BIGFISH_AI3D_HEALTH_URL=http://GPU-HOST:8091/health
BIGFISH_AI3D_TOKEN=<bearer-token>

BIGFISH_PBR_URL=http://GPU-HOST:8091
BIGFISH_PBR_HEALTH_URL=http://GPU-HOST:8091/health
BIGFISH_PBR_TOKEN=<bearer-token>
```

The backend service requires the same bearer token via `BIGFISH_BACKEND_TOKEN`. Use a trusted LAN/VPN or TLS reverse proxy. Do not expose the inference service publicly without transport security and access controls.

The remote generation tools accept only files already inside `BIGFISH_WORKSPACE`; returned GLB files are checked for the binary glTF signature and written back into that workspace.

## Safety and truthfulness

- All generated paths are confined to `BIGFISH_WORKSPACE`.
- Commands have timeouts and bounded output.
- The runtime never downloads AI model weights.
- An HTTP health check proves connectivity only; it does not prove that a model can generate an asset.
- The Blender test proves a procedural PBR/UV/rig/animation/export pipeline, not AI-generated textures or AI-generated motion.
- AI 3D and AI PBR are marked unavailable until a real backend is configured and an actual inference artifact is verified.
