from __future__ import annotations

from phc.android.device import AndroidDevice
from phc.android.parsers import parse_df, parse_dumpsys_battery, parse_int, parse_meminfo
from phc.core import thresholds as T
from phc.core.check import Category, CheckResult, HealthCheck, Status
from phc.core.device import Platform

ANDROID = frozenset({Platform.ANDROID})
SYSFS_BATTERY = "/sys/class/power_supply/battery"


class AndroidBatteryCheck(HealthCheck):
    id = "android.battery"
    name = "Pin"
    category = Category.BATTERY
    platforms = ANDROID
    weight = 3.0

    def run(self, device: AndroidDevice) -> CheckResult:
        m = parse_dumpsys_battery(device.shell("dumpsys battery"))

        # Cycle count / dung lượng: nhiều máy chặn sysfs khi không root -> None
        m["cycle_count"] = parse_int(device.read_file(f"{SYSFS_BATTERY}/cycle_count"))
        full = parse_int(device.read_file(f"{SYSFS_BATTERY}/charge_full"))
        design = parse_int(device.read_file(f"{SYSFS_BATTERY}/charge_full_design"))
        m["health_pct"] = round(100 * full / design, 1) if full and design else None

        problems, warnings = [], []
        if m["health"] not in (None, "good", "unknown"):
            problems.append(f"health={m['health']}")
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
        note = "" if m["health_pct"] else "Không đọc được dung lượng thiết kế (cần root trên máy này)"
        return self.result(Status.PASS, note, **m)


class AndroidStorageCheck(HealthCheck):
    id = "android.storage"
    name = "Bộ nhớ trong"
    category = Category.STORAGE
    platforms = ANDROID

    def run(self, device: AndroidDevice) -> CheckResult:
        m = parse_df(device.shell("df -k /data"))
        if not m:
            return self.result(Status.UNSUPPORTED, "Không parse được df")
        if m["used_pct"] >= T.STORAGE_USED_FAIL:
            return self.result(Status.FAIL, "Bộ nhớ gần đầy", **m)
        if m["used_pct"] >= T.STORAGE_USED_WARN:
            return self.result(Status.WARN, "Bộ nhớ sắp đầy", **m)
        return self.result(Status.PASS, **m)


class AndroidMemoryCheck(HealthCheck):
    id = "android.memory"
    name = "RAM"
    category = Category.MEMORY
    platforms = ANDROID

    def run(self, device: AndroidDevice) -> CheckResult:
        m = parse_meminfo(device.shell("cat /proc/meminfo"))
        if not m["total_gb"]:
            return self.result(Status.UNSUPPORTED, "Không đọc được /proc/meminfo")
        return self.result(Status.PASS, **m)


class AndroidRootCheck(HealthCheck):
    id = "android.root"
    name = "Root / bootloader"
    category = Category.SECURITY
    platforms = ANDROID

    def run(self, device: AndroidDevice) -> CheckResult:
        su = device.shell("command -v su 2>/dev/null").strip()
        verified = device.getprop("ro.boot.verifiedbootstate")  # green = khóa, orange = đã mở
        m = {"su_binary": su or None, "verified_boot": verified or None}
        if su:
            return self.result(Status.FAIL, "Máy đã root", **m)
        if verified == "orange":
            return self.result(Status.WARN, "Bootloader đã mở khóa", **m)
        return self.result(Status.PASS, **m)


ANDROID_CHECKS: list[HealthCheck] = [
    AndroidBatteryCheck(),
    AndroidStorageCheck(),
    AndroidMemoryCheck(),
    AndroidRootCheck(),
]
