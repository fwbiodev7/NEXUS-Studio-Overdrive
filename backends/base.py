"""Abstract interfaces for NEXUS RGB backends and device controllers."""
from abc import ABC, abstractmethod
from typing import List, Optional
from core.capability_manager.models import ApplyResult, DeviceInfo, RgbColor


class DeviceController(ABC):
    @property
    @abstractmethod
    def info(self) -> DeviceInfo:
        ...

    @abstractmethod
    def connect(self) -> bool:
        ...

    @abstractmethod
    def disconnect(self) -> None:
        ...

    @abstractmethod
    def apply_color(self, color: RgbColor, brightness: int = 100) -> ApplyResult:
        ...

    @abstractmethod
    def apply_mode(self, mode_id: int, brightness: int = 100, speed: int = 50, color: Optional[RgbColor] = None) -> ApplyResult:
        ...

    @abstractmethod
    def turn_off_lighting(self) -> ApplyResult:
        ...


class BackendInterface(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @property
    @abstractmethod
    def status(self) -> str:
        ...

    @abstractmethod
    def discover(self) -> List[DeviceController]:
        ...

    @abstractmethod
    def shutdown(self) -> None:
        ...
