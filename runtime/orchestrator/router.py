# Copyright (c) 2026 sususgh — BigFish original orchestration code.
"""Deterministic capability router shared by Sculta and Blender."""
from typing import Optional
from .registry import BackendRegistry, BackendRecord


class RoutingError(RuntimeError):
    pass


class TaskRouter:
    def __init__(self, registry: Optional[BackendRegistry] = None):
        self.registry = registry or BackendRegistry.with_core_backends()

    def route(self, capability: str, preferred_backend: Optional[str] = None) -> BackendRecord:
        if preferred_backend:
            record = self.registry.get(preferred_backend)
            if not record:
                raise RoutingError("Unknown backend: " + preferred_backend)
            if capability not in record.capabilities:
                raise RoutingError("Backend %s does not support %s" % (preferred_backend, capability))
            if not record.installed or record.health != "ok":
                raise RoutingError("Backend %s is not installed and healthy" % preferred_backend)
            return record
        candidates = self.registry.find(capability)
        ready = [r for r in candidates if r.installed and r.health in {"ok", "unknown"}]
        if not ready:
            raise RoutingError("No registered backend is ready for capability: " + capability)
        if len(ready) > 1:
            raise RoutingError("Ambiguous route for %s; specify preferred_backend" % capability)
        return ready[0]

    def route_geometry(self, capability: str = "geometry.create") -> BackendRecord:
        return self.route(capability, "sculta.geometry")

    def route_blender(self, capability: str = "blender.model.create") -> BackendRecord:
        return self.route(capability, "blender.controller")

    def route_task(self, task: dict) -> BackendRecord:
        """Route a typed task using its declared capability; never infer shell commands."""
        if not isinstance(task, dict) or not isinstance(task.get("capability"), str):
            raise RoutingError("Task must provide a string capability")
        preferred = task.get("preferred_backend")
        return self.route(task["capability"], preferred)
