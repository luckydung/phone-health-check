from __future__ import annotations

from phc.core import thresholds as T
from phc.core.check import Category, CheckResult, HealthCheck, Status
from phc.core.device import Platform
from phc.ios.device import IOSDevice
from phc.ios.parsers import parse_battery, parse_disk_usage

IOS = frozenset({Platform.IOS})


class IOSBatteryCheck(HealthCheck):
    id = "ios.battery"
    name = "Battery"
    category = Category.BATTERY
    platforms = IOS
    weight = 3.0

    def run(self, device: IOSDevice) -> CheckResult:
        raw = device.battery_registry()
        if not raw:
            return self.result(Status.UNSUPPORTED, "Could not read AppleSmartBattery")
        m = parse_battery(raw)

        problems, warnings = [], []
        grade = T.grade_battery_health(m["health_pct"])
        if grade == "fail":
            problems.append(f"battery worn to {m['health_pct']}%")
        elif grade == "warn":
            warnings.append(f"battery at {m['health_pct']}% capacity")
        t = m["temperature_c"]
        if t is not None and t >= T.BATTERY_TEMP_FAIL:
            problems.append(f"hot {t}°C")
        elif t is not None and t >= T.BATTERY_TEMP_WARN:
            warnings.append(f"warm {t}°C")
        if m["cycle_count"] and m["cycle_count"] >= T.BATTERY_CYCLE_WARN:
            warnings.append(f"{m['cycle_count']} charge cycles")

        if problems:
            return self.result(Status.FAIL, "; ".join(problems + warnings), **m)
        if warnings:
            return self.result(Status.WARN, "; ".join(warnings), **m)
        return self.result(Status.PASS, **m)


class IOSStorageCheck(HealthCheck):
    id = "ios.storage"
    name = "Internal storage"
    category = Category.STORAGE
    platforms = IOS

    def run(self, device: IOSDevice) -> CheckResult:
        m = parse_disk_usage(device.get_value(domain="com.apple.disk_usage") or {})
        if not m:
            return self.result(Status.UNSUPPORTED, "Could not read com.apple.disk_usage")
        if m["used_pct"] >= T.STORAGE_USED_FAIL:
            return self.result(Status.FAIL, "Storage almost full", **m)
        if m["used_pct"] >= T.STORAGE_USED_WARN:
            return self.result(Status.WARN, "Storage nearly full", **m)
        return self.result(Status.PASS, **m)


IOS_CHECKS: list[HealthCheck] = [
    IOSBatteryCheck(),
    IOSStorageCheck(),
]
