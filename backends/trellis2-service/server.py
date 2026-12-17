from __future__ import annotations

import gc
import os
import secrets
import shutil
import tempfile
import threading
from pathlib import Path
from typing import Literal

import torch
import trimesh
from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from starlette.background import BackgroundTask
from PIL import Image
from huggingface_hub import snapshot_download
from trellis2.pipelines import Trellis2ImageTo3DPipeline, Trellis2TexturingPipeline

MODEL_ID = os.getenv("BIGFISH_TRELLIS2_MODEL", "microsoft/TRELLIS.2-4B")
MODEL_DOWNLOAD_ALLOWED = os.getenv("BIGFISH_ALLOW_MODEL_DOWNLOAD", "0") == "1"
API_TOKEN = os.getenv("BIGFISH_BACKEND_TOKEN", "")
MAX_UPLOAD_BYTES = int(os.getenv("BIGFISH_MAX_UPLOAD_MB", "24")) * 1024 * 1024
MIN_VRAM_BYTES = 24 * 1024**3

app = FastAPI(title="BigFish TRELLIS.2 Backend", version="0.1.0")
_pipeline = None
_pipeline_mode: str | None = None
_pipeline_lock = threading.Lock()


def require_token(authorization: str) -> None:
    if not API_TOKEN:
        raise HTTPException(status_code=503, detail="BIGFISH_BACKEND_TOKEN is not configured.")
    expected = f"Bearer {API_TOKEN}"
    if not secrets.compare_digest(authorization, expected):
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


def ensure_model_cache() -> None:
    try:
        snapshot_download(repo_id=MODEL_ID, local_files_only=True)
    except Exception as exc:
        if not MODEL_DOWNLOAD_ALLOWED:
            raise HTTPException(
                status_code=503,
                detail="TRELLIS.2 weights are not fully cached. Set BIGFISH_ALLOW_MODEL_DOWNLOAD=1 only after approving the model download and license.",
            ) from exc


def load_pipeline(mode: Literal["image-to-3d", "mesh-texturing"]):
    global _pipeline, _pipeline_mode
    with _pipeline_lock:
        gpu = gpu_status()
        if not gpu["available"]:
            raise HTTPException(status_code=503, detail=gpu["reason"])
        if not gpu["meets_minimum"]:
            raise HTTPException(status_code=503, detail=f"At least 24 GiB VRAM is required; detected {gpu['vram_gib']} GiB.")
        if _pipeline is not None and _pipeline_mode == mode:
            return _pipeline
        if _pipeline is not None:
            del _pipeline
            _pipeline = None
            _pipeline_mode = None
            gc.collect()
            torch.cuda.empty_cache()
        ensure_model_cache()
        try:
            if mode == "image-to-3d":
                _pipeline = Trellis2ImageTo3DPipeline.from_pretrained(MODEL_ID)
            else:
                _pipeline = Trellis2TexturingPipeline.from_pretrained(
                    MODEL_ID, config_file="texturing_pipeline.json"
                )
            _pipeline.cuda()
            _pipeline_mode = mode
            return _pipeline
        except Exception as exc:
            _pipeline = None
            _pipeline_mode = None
            gc.collect()
            torch.cuda.empty_cache()
            raise HTTPException(status_code=500, detail=f"Failed to load TRELLIS.2 {mode} pipeline: {exc}") from exc


async def save_upload(upload: UploadFile, destination: Path, allowed: set[str]) -> None:
    suffix = Path(upload.filename or "").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(status_code=415, detail=f"Unsupported file extension: {suffix or '(none)'}")
    data = await upload.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"Upload exceeds {MAX_UPLOAD_BYTES // (1024 * 1024)} MiB.")
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    destination.write_bytes(data)


def verify_image(path: Path) -> Image.Image:
    try:
        with Image.open(path) as check:
            check.verify()
        return Image.open(path).convert("RGB")
    except Exception as exc:
        raise HTTPException(status_code=415, detail="Uploaded image could not be decoded.") from exc


@app.get("/health")
def health():
    gpu = gpu_status()
    try:
        snapshot_download(repo_id=MODEL_ID, local_files_only=True)
        weights_cached = True
    except Exception:
        weights_cached = False
    ready = bool(API_TOKEN) and bool(gpu["available"]) and bool(gpu.get("meets_minimum")) and (weights_cached or MODEL_DOWNLOAD_ALLOWED)
    payload = {
        "service": "bigfish-trellis2",
        "status": "ready" if ready else "not-ready",
        "model": MODEL_ID,
        "weights_cached": weights_cached,
        "weights_download_allowed": MODEL_DOWNLOAD_ALLOWED,
        "pipeline_loaded": _pipeline_mode,
        "gpu": gpu,
        "endpoints": ["/v1/image-to-3d", "/v1/mesh-texturing"],
    }
    return JSONResponse(status_code=200 if ready else 503, content=payload)


@app.post("/v1/image-to-3d")
async def image_to_3d(
    image: UploadFile = File(...),
    authorization: str = Header(default=""),
):
    require_token(authorization)
    temp = tempfile.mkdtemp(prefix="bigfish-trellis2-")
    root = Path(temp)
    try:
        image_path = root / "input.png"
        await save_upload(image, image_path, {".png", ".jpg", ".jpeg", ".webp"})
        source_image = verify_image(image_path)
        pipeline = load_pipeline("image-to-3d")
        try:
            generated = pipeline.run(source_image)[0]
            generated.simplify(16_777_216)
            import o_voxel
            glb = o_voxel.postprocess.to_glb(
                vertices=generated.vertices,
                faces=generated.faces,
                attr_volume=generated.attrs,
                coords=generated.coords,
                attr_layout=generated.layout,
                voxel_size=generated.voxel_size,
                aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
                decimation_target=1_000_000,
                texture_size=4096,
                remesh=True,
                remesh_band=1,
                remesh_project=0,
                verbose=True,
            )
            output_path = root / "generated.glb"
            glb.export(str(output_path), extension_webp=True)
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"TRELLIS.2 image-to-3D inference failed: {exc}") from exc
        if not output_path.exists() or output_path.stat().st_size < 100:
            raise HTTPException(status_code=500, detail="TRELLIS.2 did not produce a valid GLB artifact.")
        return FileResponse(
            path=str(output_path),
            media_type="model/gltf-binary",
            filename="bigfish-generated.glb",
            background=BackgroundTask(shutil.rmtree, temp, ignore_errors=True),
        )
    except Exception:
        shutil.rmtree(temp, ignore_errors=True)
        raise


@app.post("/v1/mesh-texturing")
async def mesh_texturing(
    mesh: UploadFile = File(...),
    image: UploadFile = File(...),
    authorization: str = Header(default=""),
):
    require_token(authorization)
    temp = tempfile.mkdtemp(prefix="bigfish-trellis2-")
    root = Path(temp)
    try:
        mesh_path = root / ("input" + Path(mesh.filename or "").suffix.lower())
        image_path = root / "reference.png"
        await save_upload(mesh, mesh_path, {".ply", ".obj"})
        await save_upload(image, image_path, {".png", ".jpg", ".jpeg", ".webp"})
        source_image = verify_image(image_path)
        try:
            source_mesh = trimesh.load(str(mesh_path))
            pipeline = load_pipeline("mesh-texturing")
            textured = pipeline.run(source_mesh, source_image)
            output_path = root / "textured.glb"
            textured.export(str(output_path), extension_webp=True)
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"TRELLIS.2 PBR texturing failed: {exc}") from exc
        if not output_path.exists() or output_path.stat().st_size < 100:
            raise HTTPException(status_code=500, detail="TRELLIS.2 did not produce a textured GLB artifact.")
        return FileResponse(
            path=str(output_path),
            media_type="model/gltf-binary",
            filename="bigfish-textured.glb",
            background=BackgroundTask(shutil.rmtree, temp, ignore_errors=True),
        )
    except Exception:
        shutil.rmtree(temp, ignore_errors=True)
        raise
