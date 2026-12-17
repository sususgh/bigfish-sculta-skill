# BigFish TRELLIS.2 GPU Service

This optional Linux service exposes Microsoft's TRELLIS.2 image-to-3D and mesh-texturing pipelines to BigFish Runtime.

## Hardware and upstream facts

- Linux with NVIDIA CUDA.
- At least 24 GiB GPU VRAM, per the upstream TRELLIS.2 installation requirements.
- Python 3.8+; upstream setup recommends CUDA 12.4 and Conda.
- Model: `microsoft/TRELLIS.2-4B`.
- Upstream code/model license: MIT; dependencies retain their own licenses.
- TRELLIS.2 supports image-to-3D with Base Color, Roughness, Metallic and Opacity attributes, and has a separate mesh-texturing pipeline.

Do not attempt to install this service on the user's 16 GB Windows desktop without a supported NVIDIA GPU. Use a separate GPU host.

## Install upstream TRELLIS.2

Follow the official setup instructions first:

https://github.com/microsoft/TRELLIS.2

The upstream setup currently documents Linux, NVIDIA GPU with at least 24 GB VRAM, CUDA 12.4, and its own `setup.sh` dependency installation. Install this service's small API dependencies inside the same Conda environment:

```bash
pip install -r backends/trellis2-service/requirements.txt
```

## Start the API

Set a strong random bearer token. Model weights are not downloaded unless explicitly allowed:

```bash
export BIGFISH_BACKEND_TOKEN='replace-with-a-long-random-secret'
export BIGFISH_ALLOW_MODEL_DOWNLOAD=0
cd backends/trellis2-service
uvicorn server:app --host 0.0.0.0 --port 8091
```

If weights are not already cached, first review the model license, disk requirements and source, then explicitly set `BIGFISH_ALLOW_MODEL_DOWNLOAD=1` for the first approved run. Once cached, set it back to `0`.

Health check:

```bash
curl http://127.0.0.1:8091/health
```

## API

- `POST /v1/image-to-3d`: multipart field `image`; returns a GLB.
- `POST /v1/mesh-texturing`: multipart fields `mesh` (PLY/OBJ) and `image`; returns a PBR-textured GLB.
- Protected endpoints require `Authorization: Bearer <BIGFISH_BACKEND_TOKEN>`.

This service serializes pipeline use and switches between image-to-3D and mesh-texturing pipelines. Switching modes unloads the prior pipeline and can take time.

## BigFish Runtime configuration

Set:

- `BIGFISH_AI3D_HEALTH_URL=http://GPU-HOST:8091/health`
- `BIGFISH_PBR_HEALTH_URL=http://GPU-HOST:8091/health`
- `BIGFISH_AI3D_TOKEN=<same bearer token>`
- `BIGFISH_PBR_TOKEN=<same bearer token>`

The BigFish Runtime tools upload files from its configured workspace and save returned GLB files back into that workspace. Keep the GPU service behind a trusted LAN, VPN or TLS reverse proxy; do not expose an unauthenticated GPU endpoint to the public internet.
