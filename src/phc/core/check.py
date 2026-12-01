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
    AUTO = "auto"      # tool tự đo
    MANUAL = "manual"  # người kiểm tra xác nhận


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
    """Mỗi bài kiểm tra là một class con. Thêm check mới = thêm 1 file + đăng ký trong registry."""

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
        # positional-only để metric tên "status"/"note" không đụng tham số
        return CheckResult(self.id, self.name, self.category, status, metrics, note)
