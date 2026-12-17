from __future__ import annotations

import os
import secrets
import shutil
import tempfile
import threading
from pathlib import Path

import torch
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from starlette.background import BackgroundTask
from pydantic import BaseModel, Field
from huggingface_hub import snapshot_download
from trellis.pipelines import TrellisTextTo3DPipeline
from trellis.utils import postprocessing_utils

MODEL_ID = os.getenv("BIGFISH_TRELLIS_TEXT_MODEL", "microsoft/TRELLIS-text-base")
MODEL_DOWNLOAD_ALLOWED = os.getenv("BIGFISH_ALLOW_MODEL_DOWNLOAD", "0") == "1"
API_TOKEN = os.getenv("BIGFISH_BACKEND_TOKEN", "")
MIN_VRAM_BYTES = int(os.getenv("BIGFISH_MIN_VRAM_GIB", "16")) * 1024**3

app = FastAPI(title="BigFish TRELLIS Text-to-3D Backend", version="0.1.0")
_pipeline = None
_pipeline_lock = threading.Lock()


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=8, max_length=2000)
    seed: int = Field(default=1, ge=0, le=2**31 - 1)
    simplify: float = Field(default=0.95, gt=0.0, le=1.0)
    texture_size: int = Field(default=1024, ge=256, le=4096)


def require_token(authorization: str) -> None:
    if not API_TOKEN:
        raise HTTPException(status_code=503, detail="BIGFISH_BACKEND_TOKEN is not configured.")
    if not secrets.compare_digest(authorization, f"Bearer {API_TOKEN}"):
        raise HTTPException(status_code=401, detail="Invalid bearer token.")


def gpu_status() -> dict:
    if not torch.cuda.is_available():
        return {"available": False, "reason": "CUDA/NVIDIA GPU is not available."}
    props = torch.cuda.get_device_properties(0)
    total = int(props.total_memory)
    return {
        "available": True,
        "device": props.name,
        "vram_bytes": total,
        "vram_gib": round(total / 1024**3, 2),
        "meets_minimum": total >= MIN_VRAM_BYTES,
    }


def weights_cached() -> bool:
    try:
        snapshot_download(repo_id=MODEL_ID, local_files_only=True)
        return True
    except Exception:
        return False


def load_pipeline():
    global _pipeline
    with _pipeline_lock:
        gpu = gpu_status()
        if not gpu["available"]:
            raise HTTPException(status_code=503, detail=gpu["reason"])
        if not gpu["meets_minimum"]:
            raise HTTPException(status_code=503, detail=f"At least {MIN_VRAM_BYTES // 1024**3} GiB VRAM is required; detected {gpu['vram_gib']} GiB.")
        if _pipeline is not None:
            return _pipeline
        if not weights_cached() and not MODEL_DOWNLOAD_ALLOWED:
            raise HTTPException(status_code=503, detail="TRELLIS text weights are not cached. Review the model license and disk requirements, then explicitly set BIGFISH_ALLOW_MODEL_DOWNLOAD=1.")
        try:
            _pipeline = TrellisTextTo3DPipeline.from_pretrained(MODEL_ID)
            _pipeline.cuda()
            return _pipeline
        except Exception as exc:
            _pipeline = None
            raise HTTPException(status_code=500, detail=f"Failed to load TRELLIS text pipeline: {exc}") from exc


@app.get("/health")
def health():
    gpu = gpu_status()
    cached = weights_cached()
    ready = bool(API_TOKEN) and bool(gpu["available"]) and bool(gpu.get("meets_minimum")) and (cached or MODEL_DOWNLOAD_ALLOWED)
    return JSONResponse(status_code=200 if ready else 503, content={
        "service": "bigfish-trellis-text",
        "status": "ready" if ready else "not-ready",
        "model": MODEL_ID,
        "weights_cached": cached,
        "weights_download_allowed": MODEL_DOWNLOAD_ALLOWED,
        "pipeline_loaded": _pipeline is not None,
        "gpu": gpu,
        "endpoint": "/v1/text-to-3d",
    })


@app.post("/v1/text-to-3d")
def text_to_3d(request: GenerateRequest, authorization: str = Header(default="")):
    require_token(authorization)
    pipeline = load_pipeline()
    temp = tempfile.mkdtemp(prefix="bigfish-trellis-text-")
    try:
        try:
            outputs = pipeline.run(request.prompt, seed=request.seed)
            if not outputs.get("mesh") or not outputs.get("gaussian"):
                raise RuntimeError("TRELLIS text pipeline returned no mesh or Gaussian representation.")
            glb = postprocessing_utils.to_glb(
                outputs["gaussian"][0],
                outputs["mesh"][0],
                simplify=request.simplify,
                texture_size=request.texture_size,
            )
            output_path = Path(temp) / "generated.glb"
            glb.export(str(output_path))
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"TRELLIS text-to-3D inference failed: {exc}") from exc
        if not output_path.exists() or output_path.stat().st_size < 100:
            raise HTTPException(status_code=500, detail="TRELLIS text pipeline did not produce a valid GLB.")
        return FileResponse(
            path=str(output_path),
            media_type="model/gltf-binary",
            filename="bigfish-text-generated.glb",
            background=BackgroundTask(shutil.rmtree, temp, ignore_errors=True),
        )
    except Exception:
        shutil.rmtree(temp, ignore_errors=True)
        raise
