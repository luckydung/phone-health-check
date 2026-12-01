"""Test checks + runner with fake devices, no phone needed."""

import json
from pathlib import Path

from phc.android.checks import AndroidBatteryCheck, AndroidRootCheck, AndroidStorageCheck
from phc.android.device import AndroidDevice
from phc.core.check import Status
from phc.core.registry import ALL_CHECKS
from phc.core.runner import run_checks
from phc.ios.checks import IOSBatteryCheck
from phc.ios.device import IOSDevice
from phc.report.json_report import to_dict

FIX = Path(__file__).parent / "fixtures"


class FakeAdb:
    serial = "FAKE123"

    def __init__(self, responses: dict[str, str]):
        self.responses = responses

    def shell(self, cmd: str) -> str:
        for prefix, out in self.responses.items():
            if cmd.startswith(prefix):
                return out
        return ""


def fake_android(**extra) -> AndroidDevice:
    responses = {
        "dumpsys battery": (FIX / "android_dumpsys_battery.txt").read_text(),
        "df -k /data": (FIX / "android_df.txt").read_text(),
        "cat /proc/meminfo": (FIX / "android_meminfo.txt").read_text(),
        "getprop ro.product.model": "Pixel 8",
        "getprop ro.boot.verifiedbootstate": "green",
        **extra,
    }
    return AndroidDevice(FakeAdb(responses))


class FakeIOS(IOSDevice):
    def __init__(self):
        super().__init__("UDID-FAKE")

    def battery_registry(self):
        return json.loads((FIX / "ios_battery.json").read_text())


def test_android_battery_pass_without_sysfs():
    r = AndroidBatteryCheck().run(fake_android())
    assert r.status == Status.PASS
    assert r.metrics["health_pct"] is None


def test_android_battery_worn():
    dev = fake_android(**{
        "cat /sys/class/power_supply/battery/charge_full_design": "4000000",
        "cat /sys/class/power_supply/battery/charge_full": "2800000",
    })
    r = AndroidBatteryCheck().run(dev)
    assert r.status == Status.FAIL
    assert r.metrics["health_pct"] == 70.0


def test_android_root_detected():
    r = AndroidRootCheck().run(fake_android(**{"command -v su": "/system/xbin/su"}))
    assert r.status == Status.FAIL


def test_android_storage():
    assert AndroidStorageCheck().run(fake_android()).status == Status.PASS


def test_ios_battery_warn():
    r = IOSBatteryCheck().run(FakeIOS())
    assert r.status == Status.WARN  # 83% + 612 cycles
    assert "612" in r.note


def test_runner_only_runs_supported_checks_and_survives_errors():
    dev = fake_android()
    report = run_checks(dev, ALL_CHECKS)
    ids = {r.check_id for r in report.results}
    assert ids and all(i.startswith("android.") for i in ids)
    assert report.score == 100.0
    assert to_dict(report)["device"]["platform"] == "android"
