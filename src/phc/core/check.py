from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, ClassVar

from phc.core.device import Device, Platform


class Status(str, Enum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"
    SKIPPED = "skipped"
    UNSUPPORTED = "unsupported"
    ERROR = "error"


class Mode(str, Enum):
    AUTO = "auto"      # measured by the tool
    MANUAL = "manual"  # confirmed by the technician


class Category(str, Enum):
    BATTERY = "battery"
    STORAGE = "storage"
    MEMORY = "memory"
    DISPLAY = "display"
    AUDIO = "audio"
    CAMERA = "camera"
    CONNECTIVITY = "connectivity"
    SENSORS = "sensors"
    SECURITY = "security"
    SYSTEM = "system"


@dataclass
class CheckResult:
    check_id: str
    name: str
    category: Category
    status: Status
    metrics: dict[str, Any] = field(default_factory=dict)
    note: str = ""


class HealthCheck(ABC):
    """Each check is a subclass. Adding a check = one class + registering it in the registry."""

    id: ClassVar[str]
    name: ClassVar[str]
    category: ClassVar[Category]
    mode: ClassVar[Mode] = Mode.AUTO
    platforms: ClassVar[frozenset[Platform]]
    weight: ClassVar[float] = 1.0

    def supports(self, device: Device) -> bool:
        return device.platform in self.platforms

    @abstractmethod
    def run(self, device: Device) -> CheckResult: ...

    def result(self, status: Status, note: str = "", /, **metrics: Any) -> CheckResult:
        # positional-only so metrics named "status"/"note" do not clash with parameters
        return CheckResult(self.id, self.name, self.category, status, metrics, note)
