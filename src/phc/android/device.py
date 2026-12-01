from __future__ import annotations

from phc.core.device import Device, DeviceInfo, Platform


class AndroidDevice(Device):
    platform = Platform.ANDROID

    def __init__(self, adb_device) -> None:
        self._dev = adb_device  # adbutils.AdbDevice
        self.serial: str = adb_device.serial

    def shell(self, cmd: str) -> str:
        return self._dev.shell(cmd)

    def getprop(self, name: str) -> str:
        return self.shell(f"getprop {name}").strip()

    def read_file(self, path: str) -> str | None:
        """Read a file on the device; None if missing or not permitted."""
        out = self.shell(f"cat {path} 2>/dev/null").strip()
        return out or None

    def info(self) -> DeviceInfo:
        return DeviceInfo(
            platform=self.platform,
            serial=self.serial,
            model=f"{self.getprop('ro.product.manufacturer')} {self.getprop('ro.product.model')}".strip(),
            name=self.getprop("ro.product.device"),
            os_version=f"Android {self.getprop('ro.build.version.release')} "
            f"(SDK {self.getprop('ro.build.version.sdk')})",
            extra={
                "build": self.getprop("ro.build.display.id"),
                "security_patch": self.getprop("ro.build.version.security_patch"),
            },
        )


def list_android_devices() -> list[AndroidDevice]:
    from adbutils import adb

    return [AndroidDevice(d) for d in adb.device_list()]
