# Copyright (c) 2026 sususgh — BigFish original orchestration code.
"""Shared registry metadata for Route A (Sculta) and Route B (Blender)."""
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional


@dataclass
class BackendRecord:
    id: str
    display_name: str
    route: str
    capabilities: List[str]
    source_repository: str
    version: str = "unknown"
    code_license: str = "see-upstream"
    attribution: str = ""
    installed: bool = False
    health: str = "unknown"
    metadata: Dict[str, object] = field(default_factory=dict)


class BackendRegistry:
    def __init__(self):
        self._records: Dict[str, BackendRecord] = {}

    def register(self, record: BackendRecord) -> None:
        if not record.id or record.route not in {"A", "B"}:
            raise ValueError("Backend requires an id and route A or B")
        self._records[record.id] = record

    def get(self, backend_id: str) -> Optional[BackendRecord]:
        return self._records.get(backend_id)

    def find(self, capability: str, route: Optional[str] = None) -> List[BackendRecord]:
        return [r for r in self._records.values()
                if capability in r.capabilities and (route is None or r.route == route)]

    def to_dict(self) -> Dict[str, dict]:
        return {key: asdict(value) for key, value in self._records.items()}

    @classmethod
    def with_core_backends(cls) -> "BackendRegistry":
        registry = cls()
        registry.register(BackendRecord(
            id="sculta.geometry", display_name="Sculta Geometry Engine", route="A",
            capabilities=["geometry.create", "geometry.evaluate", "geometry.inspect",
                          "geometry.lint", "geometry.render", "geometry.draw", "geometry.export"],
            source_repository="https://github.com/wrong-nebula/sculta",
            version="0.4.7", code_license="GPL-3.0",
            attribution="Sculta upstream contributors; BigFish adapter is independent.",
            metadata={"integration": "CLI + stdio MCP", "weights": None}))
        registry.register(BackendRecord(
            id="blender.controller", display_name="Blender Local Controller", route="B",
            capabilities=["blender.scene.inspect", "blender.model.create",
                          "blender.project.save_copy"],
            source_repository="https://github.com/blender/blender",
            code_license="GPL-3.0-or-later (verify exact Blender release)",
            attribution="Blender Foundation and Blender contributors; BigFish controller is independent.",
            metadata={"integration": "runtime/blender_controller", "gui_control": "not yet implemented"}))
        return registry
