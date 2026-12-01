"""pymobiledevice3 wrapper. All pymobiledevice3 imports live here so library API changes stay contained."""

from __future__ import annotations

import asyncio
import inspect
from typing import Any

from phc.core.device import Device, DeviceInfo, Platform


def _resolve(value: Any) -> Any:
    """Newer pymobiledevice3 versions return coroutines; call synchronously either way."""
    if inspect.isawaitable(value):
        return asyncio.run(value)
    return value


class IOSDevice(Device):
    platform = Platform.IOS

    def __init__(self, udid: str) -> None:
        self.udid = udid
        self._lockdown = None

    @property
    def lockdown(self):
        if self._lockdown is None:
            from pymobiledevice3.lockdown import create_using_usbmux

            self._lockdown = _resolve(create_using_usbmux(serial=self.udid))
        return self._lockdown

    def get_value(self, domain: str | None = None, key: str | None = None) -> Any:
        return _resolve(self.lockdown.get_value(domain=domain, key=key))

    def battery_registry(self) -> dict:
        """Read AppleSmartBattery from the IORegistry via the diagnostics service."""
        from pymobiledevice3.services.diagnostics import DiagnosticsService

        return _resolve(DiagnosticsService(lockdown=self.lockdown).get_battery()) or {}

    def info(self) -> DeviceInfo:
        v = self.get_value() or {}
        return DeviceInfo(
            platform=self.platform,
            serial=v.get("SerialNumber", self.udid),
            model=v.get("ProductType", "unknown"),  # vd: iPhone15,2
            name=v.get("DeviceName", ""),
            os_version=f"iOS {v.get('ProductVersion', '?')} ({v.get('BuildVersion', '?')})",
            extra={
                "udid": self.udid,
                "imei": v.get("InternationalMobileEquipmentIdentity"),
                "model_number": v.get("ModelNumber"),
                "region": v.get("RegionInfo"),
                "activation_state": v.get("ActivationState"),
            },
        )


def list_ios_devices() -> list[IOSDevice]:
    from pymobiledevice3.usbmux import list_devices

    return [IOSDevice(d.serial) for d in _resolve(list_devices())]
