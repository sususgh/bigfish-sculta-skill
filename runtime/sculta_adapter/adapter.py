# Copyright (c) 2026 sususgh — BigFish original integration code.
# Independent adapter; does not contain or modify Sculta internals.
"""Safe executable integration with Sculta CLI and stdio MCP."""
from __future__ import annotations
import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


class ScultaError(RuntimeError):
    """Raised when Sculta cannot be discovered or an operation fails."""


@dataclass(frozen=True)
class ScultaConfig:
    workspace: Path
    executable: Optional[str] = None
    mcp_executable: Optional[str] = None
    npm_command: str = "npx"
    use_npm_fallback: bool = True
    timeout_seconds: int = 120
    package_version: str = "0.4.7"

    def __post_init__(self):
        object.__setattr__(self, "workspace", Path(self.workspace).expanduser().resolve())
        if not 1 <= self.timeout_seconds <= 3600:
            raise ValueError("timeout_seconds must be between 1 and 3600")


class ScultaAdapter:
    backend_id = "sculta.geometry"
    display_name = "Sculta Geometry Engine"
    upstream = "https://github.com/wrong-nebula/sculta"
    upstream_license = "GPL-3.0"

    def __init__(self, config: ScultaConfig):
        self.config = config
        self.config.workspace.mkdir(parents=True, exist_ok=True)
        self._cli = self._resolve_cli()

    def _resolve_cli(self) -> List[str]:
        if self.config.executable:
            candidate = str(Path(self.config.executable).expanduser())
            found = str(Path(candidate).resolve()) if Path(candidate).exists() else shutil.which(candidate)
            if not found:
                raise ScultaError("Configured Sculta executable was not found: " + candidate)
            return [found]
        found = shutil.which("sculta")
        if found:
            return [found]
        if self.config.use_npm_fallback:
            npm = shutil.which(self.config.npm_command)
            if npm:
                return [npm, "-y", "sculta-3d@" + self.config.package_version]
        raise ScultaError("Sculta CLI not found. Install the native binary or Node.js + npx.")

    def _workspace_path(self, value) -> Path:
        raw = Path(value).expanduser()
        target = (self.config.workspace / raw).resolve() if not raw.is_absolute() else raw.resolve()
        try:
            target.relative_to(self.config.workspace)
        except ValueError as exc:
            raise ScultaError("Path must stay inside the configured BigFish workspace") from exc
        return target

    def _run(self, args: Sequence[str], source: Optional[str] = None,
             timeout: Optional[int] = None) -> subprocess.CompletedProcess:
        try:
            result = subprocess.run(
                [*self._cli, *args], input=source, text=True,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                cwd=str(self.config.workspace),
                timeout=timeout or self.config.timeout_seconds,
                shell=False, check=False)
        except subprocess.TimeoutExpired as exc:
            raise ScultaError("Sculta command timed out") from exc
        except OSError as exc:
            raise ScultaError("Could not start Sculta: " + str(exc)) from exc
        if result.returncode:
            raise ScultaError("Sculta exited with code %d: %s" %
                              (result.returncode, (result.stderr or result.stdout).strip()[-4000:]))
        return result

    def describe_capabilities(self) -> Dict[str, Any]:
        return {
            "id": self.backend_id, "kind": "geometry",
            "tasks": ["geometry.create", "geometry.evaluate",
                      "geometry.lint", "geometry.render", "geometry.draw", "geometry.export"] +
                     (["geometry.inspect"] if len(self._cli) == 1 else []),
            "inputs": ["sculta-pipe"],
            "outputs": [".glb", ".obj", ".stl", ".3mf", ".step", ".svg", ".png"],
            "limitations": ["Not a neural text-to-3D or image-to-3D checkpoint.",
                            "Does not replace Blender GUI control, rigging, skinning, or animation."],
            "upstream": self.upstream, "license": self.upstream_license}

    def health_check(self) -> Dict[str, Any]:
        result = self._run(["--version"], timeout=15)
        return {"ok": True, "backend": self.backend_id,
                "version": (result.stdout or result.stderr).strip(), "command": self._cli[0]}

    def evaluate(self, pipe: str, output: str = "artifacts/sculta-output.glb",
                 strict: bool = True, render: Optional[str] = None,
                 draw: Optional[str] = None, unit: Optional[str] = None) -> Dict[str, Any]:
        if not isinstance(pipe, str) or not pipe.strip():
            raise ScultaError("Sculta-Pipe source must be a non-empty string")
        out_path = self._workspace_path(output)
        if out_path.exists():
            raise ScultaError("Refusing to overwrite existing output: " + str(out_path))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        args = ["eval", "--json", "--out", str(out_path), "--strict" if strict else "--no-strict"]
        if unit:
            if unit not in {"m", "cm", "mm", "um", "in", "ft"}:
                raise ScultaError("Unsupported unit: " + unit)
            args.extend(["--unit", unit])
        render_path = self._workspace_path(render) if render else None
        draw_path = self._workspace_path(draw) if draw else None
        for path, flag in ((render_path, "--render"), (draw_path, "--draw")):
            if path:
                path.parent.mkdir(parents=True, exist_ok=True)
                args.extend([flag, str(path)])
        args.append("-")
        result = self._run(args, source=pipe)
        if not out_path.is_file():
            raise ScultaError("Sculta returned success but requested output is missing")
        artifacts = [self._artifact(out_path)]
        for path in (render_path, draw_path):
            if path:
                if not path.is_file():
                    raise ScultaError("Sculta returned success but auxiliary output is missing: " + str(path))
                artifacts.append(self._artifact(path))
        try:
            observation = json.loads(result.stdout)
        except json.JSONDecodeError:
            observation = {"text": result.stdout.strip()}
        return {"ok": True, "backend": self.backend_id, "observation": observation,
                "artifacts": artifacts, "stderr": result.stderr.strip()}

    def lint(self, pipe: str) -> Dict[str, Any]:
        if not isinstance(pipe, str) or not pipe.strip():
            raise ScultaError("Sculta-Pipe source must be a non-empty string")
        result = self._run(["lint", "--json", "-"], source=pipe)
        try:
            report = json.loads(result.stdout)
        except json.JSONDecodeError:
            report = {"text": result.stdout.strip()}
        return {"ok": True, "backend": self.backend_id, "report": report}

    def inspect(self, mesh_file: str) -> Dict[str, Any]:
        if len(self._cli) != 1:
            raise ScultaError("The npm/WASM CLI does not expose inspect; connect the upstream Sculta MCP server and call its inspect tool, or use the native CLI.")
        path = self._workspace_path(mesh_file)
        if not path.is_file():
            raise ScultaError("Mesh file does not exist: " + str(path))
        result = self._run(["inspect", str(path)])
        return {"ok": True, "backend": self.backend_id, "report": result.stdout.strip()}

    def render(self, pipe: str, output: str = "artifacts/preview.png",
               view: str = "quad", size: int = 512) -> Dict[str, Any]:
        if view not in {"quad", "front", "back", "right", "left", "top", "iso"}:
            raise ScultaError("Unsupported render view")
        if not 1 <= int(size) <= 2048:
            raise ScultaError("Render size must be between 1 and 2048")
        path = self._workspace_path(output)
        if path.exists():
            raise ScultaError("Refusing to overwrite existing output: " + str(path))
        path.parent.mkdir(parents=True, exist_ok=True)
        self._run(["render", "--view", view, "--size", str(int(size)),
                   "--out", str(path), "-"], source=pipe)
        if not path.is_file():
            raise ScultaError("Render completed without producing the requested PNG")
        return {"ok": True, "backend": self.backend_id, "artifact": self._artifact(path)}

    def draw(self, pipe: str, output: str = "artifacts/blueprint.svg") -> Dict[str, Any]:
        path = self._workspace_path(output)
        if path.exists():
            raise ScultaError("Refusing to overwrite existing output: " + str(path))
        path.parent.mkdir(parents=True, exist_ok=True)
        self._run(["draw", "--out", str(path), "-"], source=pipe)
        if not path.is_file():
            raise ScultaError("Drawing completed without producing the requested SVG")
        return {"ok": True, "backend": self.backend_id, "artifact": self._artifact(path)}

    def _artifact(self, path: Path) -> Dict[str, Any]:
        return {"path": str(path), "name": path.name, "size_bytes": path.stat().st_size,
                "format": path.suffix.lower().lstrip("."), "verified_exists": True}

    def mcp_server_config(self) -> Dict[str, Any]:
        """Build a stdio MCP config restricted to the configured workspace."""
        root = str(self.config.workspace)
        if self.config.mcp_executable:
            raw_command = str(Path(self.config.mcp_executable).expanduser())
            command = str(Path(raw_command).resolve()) if Path(raw_command).exists() else raw_command
            if not Path(command).exists() and not shutil.which(command):
                raise ScultaError("Configured Sculta MCP executable was not found: " + command)
            args = ["--root", root]
        else:
            npm = shutil.which(self.config.npm_command)
            if not npm:
                raise ScultaError("npx is required for npm MCP server fallback")
            command = npm
            args = ["-y", "-p", "sculta-3d@" + self.config.package_version, "sculta-mcp", "--root", root]
        return {"command": command, "args": args}

    def registry_record(self) -> Dict[str, Any]:
        return {"id": self.backend_id, "display_name": self.display_name,
                "backend_kind": "geometry_engine", "provider": "wrong-nebula",
                "source_repository": self.upstream, "version": self.config.package_version,
                "code_license": "GPL-3.0", "model_weights": None,
                "attribution": "Sculta contributors (upstream); BigFish adapter authored separately.",
                "capabilities": self.describe_capabilities()["tasks"],
                "runtime": "Sculta CLI + optional stdio MCP", "installed": bool(self._cli)}
