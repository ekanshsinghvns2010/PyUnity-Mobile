from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List

from engine.ecs import Scene, ScriptComponent


@dataclass
class PluginInfo:
    name: str
    version: str
    on_load: Callable[[Any], None]
    enabled: bool = True


class PluginRegistry:
    def __init__(self) -> None:
        self._plugins: Dict[str, PluginInfo] = {}

    def register(self, plugin: PluginInfo) -> None:
        self._plugins[plugin.name] = plugin

    def load_all(self, host: Any) -> List[str]:
        loaded: List[str] = []
        for name, p in self._plugins.items():
            if p.enabled:
                p.on_load(host)
                loaded.append(name)
        return loaded


@dataclass
class ValidationReport:
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


def validate_scene(scene: Scene) -> ValidationReport:
    report = ValidationReport()
    seen_ids: set[str] = set()
    for ent in scene.entities:
        if ent.id in seen_ids:
            report.errors.append(f"Duplicate entity id '{ent.id}' on '{ent.name}'.")
        seen_ids.add(ent.id)
        if not ent.name.strip():
            report.warnings.append(f"Entity '{ent.id}' has an empty name.")
        sc = ent.get_component(ScriptComponent)
        if sc and sc.code.strip():
            try:
                compile(sc.code, f"<script:{ent.name}>", "exec")
            except SyntaxError as exc:
                report.errors.append(f"SyntaxError in '{ent.name}' script: {exc}")
    return report


def clear_compiled_scripts(scene: Scene) -> int:
    count = 0
    for ent in scene.entities:
        sc = ent.get_component(ScriptComponent)
        if sc and sc._compiled is not None:
            sc._compiled = None
            count += 1
    return count
