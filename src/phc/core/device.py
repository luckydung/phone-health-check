from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Platform(str, Enum):
    ANDROID = "android"
    IOS = "ios"


@dataclass
class DeviceInfo:
    platform: Platform
    serial: str
    model: str = "unknown"
    name: str = ""
    os_version: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


class Device(ABC):
    """A phone connected over USB."""

    platform: Platform

    @abstractmethod
    def info(self) -> DeviceInfo: ...
