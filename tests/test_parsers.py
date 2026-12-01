import json
from pathlib import Path

from phc.android.parsers import parse_df, parse_dumpsys_battery, parse_meminfo
from phc.ios.parsers import parse_battery, parse_disk_usage

FIX = Path(__file__).parent / "fixtures"


def read(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


def test_android_battery():
    m = parse_dumpsys_battery(read("android_dumpsys_battery.txt"))
    assert m["level_pct"] == 85
    assert m["health"] == "good"
    assert m["status"] == "charging"
    assert m["temperature_c"] == 30.5
    assert m["voltage_mv"] == 4123
    assert m["usb_powered"] is True


def test_android_df():
    m = parse_df(read("android_df.txt"))
    assert m["used_pct"] == 54.1
    assert m["total_gb"] == 107.96


def test_android_df_garbage():
    assert parse_df("df: /data: Permission denied") is None


def test_android_meminfo():
    m = parse_meminfo(read("android_meminfo.txt"))
    assert m["total_gb"] == 7.29
    assert m["available_gb"] == 3.0


def test_ios_battery():
    m = parse_battery(json.loads(read("ios_battery.json")))
    assert m["cycle_count"] == 612
    assert m["health_pct"] == 83.0
    assert m["temperature_c"] == 31.5


def test_ios_disk_usage():
    m = parse_disk_usage({"TotalDiskCapacity": 128e9, "TotalDataCapacity": 110e9, "TotalDataAvailable": 22e9})
    assert m["used_pct"] == 80.0
    assert parse_disk_usage({}) is None
