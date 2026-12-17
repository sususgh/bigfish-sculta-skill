# BigFish TRELLIS Text-to-3D Service

This optional Linux/NVIDIA service accepts a natural-language prompt and generates a 3D GLB through Microsoft's official TRELLIS text-conditioned pipeline.

## Upstream facts

- Official repository: https://github.com/microsoft/TRELLIS
- Official example: https://github.com/microsoft/TRELLIS/blob/main/example_text.py
- Model choices include `microsoft/TRELLIS-text-base` (342M), `microsoft/TRELLIS-text-large` (1.1B), and `microsoft/TRELLIS-text-xlarge` (2.0B).
- The upstream project documents Linux and NVIDIA GPU requirements, with at least 16 GiB VRAM as the general minimum. Actual model choice and output resolution may require more.
- Upstream README recommends image-conditioned generation for better detail and creativity. Use TRELLIS.2 image-to-3D when a user supplies an image or when a separate text-to-image stage has produced a concept image.
- TRELLIS code/models are MIT according to upstream README; check submodule licenses independently.

## Install

Follow the official setup guide, including submodules and CUDA-compatible dependencies:

https://github.com/microsoft/TRELLIS

The service's API dependencies can be installed into the same Conda environment:

```bash
pip install -r backends/trellis-text-service/requirements.txt
```

## Start

```bash
export BIGFISH_BACKEND_TOKEN='replace-with-a-long-random-secret'
export BIGFISH_TRELLIS_TEXT_MODEL='microsoft/TRELLIS-text-base'
export BIGFISH_ALLOW_MODEL_DOWNLOAD=0
cd backends/trellis-text-service
uvicorn server:app --host 0.0.0.0 --port 8092
```

Weights are not downloaded automatically. After reviewing the model, license, disk requirements and hardware, explicitly set `BIGFISH_ALLOW_MODEL_DOWNLOAD=1` for the first approved run. Set it back to `0` after the model is cached.

## API

- `GET /health`: reports GPU, cache, model and token configuration.
- `POST /v1/text-to-3d`: JSON body with `prompt`, optional `seed`, `simplify`, and `texture_size`; returns a GLB.
- Protected generation requires `Authorization: Bearer <BIGFISH_BACKEND_TOKEN>`.

Keep the service on a trusted LAN/VPN or behind TLS and access controls. Do not expose it directly to the public internet.

## BigFish Runtime

Configure the BigFish MCP process:

```text
BIGFISH_TEXT3D_URL=http://GPU-HOST:8092
BIGFISH_TEXT3D_HEALTH_URL=http://GPU-HOST:8092/health
BIGFISH_TEXT3D_TOKEN=<same bearer token>
```
