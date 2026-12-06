"""Versioned internal Plugin API for NEXUS Studio 3.0."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class PluginMetadata:
    plugin_id: str
    name: str
    version: str
    vendor: str
    supported_ids: List[str] = field(default_factory=list)
    permissions: List[str] = field(default_factory=list)
    trusted_builtin: bool = True


class NexusPlugin(ABC):
    @property
    @abstractmethod
    def metadata(self) -> PluginMetadata:
        ...

    @abstractmethod
    def initialize(self) -> bool:
        ...

    @abstractmethod
    def read_state(self) -> Dict[str, object]:
        ...

    @abstractmethod
    def shutdown(self) -> None:
        ...


class PluginRegistry:
    """Safe registry that only loads explicitly registered trusted plugins."""

    def __init__(self):
        self._plugins: Dict[str, NexusPlugin] = {}

    def register(self, plugin: NexusPlugin) -> None:
        meta = plugin.metadata
        if not meta.trusted_builtin:
            raise PermissionError(f"External untrusted plugin blocked: {meta.plugin_id}")
        self._plugins[meta.plugin_id] = plugin

    def list_metadata(self) -> List[PluginMetadata]:
        return [p.metadata for p in self._plugins.values()]

    def shutdown_all(self) -> None:
        for p in self._plugins.values():
            try:
                p.shutdown()
            except Exception:
                pass
