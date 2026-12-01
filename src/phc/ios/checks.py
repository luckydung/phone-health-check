from __future__ import annotations

from phc.core import thresholds as T
from phc.core.check import Category, CheckResult, HealthCheck, Status
from phc.core.device import Platform
from phc.ios.device import IOSDevice
from phc.ios.parsers import parse_battery, parse_disk_usage

IOS = frozenset({Platform.IOS})


class IOSBatteryCheck(HealthCheck):
    id = "ios.battery"
    name = "Pin"
    category = Category.BATTERY
    platforms = IOS
    weight = 3.0

    def run(self, device: IOSDevice) -> CheckResult:
        raw = device.battery_registry()
        if not raw:
            return self.result(Status.UNSUPPORTED, "Không đọc được AppleSmartBattery")
        m = parse_battery(raw)

        problems, warnings = [], []
        grade = T.grade_battery_health(m["health_pct"])
        if grade == "fail":
            problems.append(f"chai pin {m['health_pct']}%")
        elif grade == "warn":
            warnings.append(f"pin còn {m['health_pct']}%")
        t = m["temperature_c"]
        if t is not None and t >= T.BATTERY_TEMP_FAIL:
            problems.append(f"nóng {t}°C")
        elif t is not None and t >= T.BATTERY_TEMP_WARN:
            warnings.append(f"ấm {t}°C")
        if m["cycle_count"] and m["cycle_count"] >= T.BATTERY_CYCLE_WARN:
            warnings.append(f"{m['cycle_count']} chu kỳ sạc")

        if problems:
            return self.result(Status.FAIL, "; ".join(problems + warnings), **m)
        if warnings:
            return self.result(Status.WARN, "; ".join(warnings), **m)
        return self.result(Status.PASS, **m)


class IOSStorageCheck(HealthCheck):
    id = "ios.storage"
    name = "Bộ nhớ trong"
    category = Category.STORAGE
    platforms = IOS

    def run(self, device: IOSDevice) -> CheckResult:
        m = parse_disk_usage(device.get_value(domain="com.apple.disk_usage") or {})
        if not m:
            return self.result(Status.UNSUPPORTED, "Không đọc được com.apple.disk_usage")
        if m["used_pct"] >= T.STORAGE_USED_FAIL:
            return self.result(Status.FAIL, "Bộ nhớ gần đầy", **m)
        if m["used_pct"] >= T.STORAGE_USED_WARN:
            return self.result(Status.WARN, "Bộ nhớ sắp đầy", **m)
        return self.result(Status.PASS, **m)


IOS_CHECKS: list[HealthCheck] = [
    IOSBatteryCheck(),
    IOSStorageCheck(),
]
