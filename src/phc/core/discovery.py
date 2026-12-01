"""Find phones connected over USB. A platform whose library is missing is skipped."""

from __future__ import annotations

from phc.core.device import Device


def discover() -> tuple[list[Device], list[str]]:
    devices: list[Device] = []
    warnings: list[str] = []

    try:
        from phc.android.device import list_android_devices

        devices += list_android_devices()
    except Exception as exc:
        warnings.append(f"Android: {exc}")

    try:
        from phc.ios.device import list_ios_devices

        devices += list_ios_devices()
    except ImportError:
        warnings.append("iOS: pymobiledevice3 not installed (pip install -e .[ios])")
    except Exception as exc:
        warnings.append(f"iOS: {exc}")

    return devices, warnings
