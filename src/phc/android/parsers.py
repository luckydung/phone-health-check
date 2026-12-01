"""Pure functions that parse adb output. Tested with fixtures, no real device needed."""

from __future__ import annotations

import re

BATTERY_HEALTH = {
    1: "unknown",
    2: "good",
    3: "overheat",
    4: "dead",
    5: "over_voltage",
    6: "unspecified_failure",
    7: "cold",
}

BATTERY_STATUS = {1: "unknown", 2: "charging", 3: "discharging", 4: "not_charging", 5: "full"}


def parse_key_values(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if key and value:
            out[key] = value
    return out


def parse_dumpsys_battery(text: str) -> dict:
    kv = parse_key_values(text)

    def num(key: str) -> int | None:
        try:
            return int(kv[key])
        except (KeyError, ValueError):
            return None

    level, scale = num("level"), num("scale") or 100
    temp = num("temperature")
    health = num("health")
    status = num("status")
    return {
        "level_pct": round(level * 100 / scale) if level is not None else None,
        "status": BATTERY_STATUS.get(status, "unknown") if status is not None else None,
        "health": BATTERY_HEALTH.get(health, "unknown") if health is not None else None,
        "temperature_c": temp / 10 if temp is not None else None,
        "voltage_mv": num("voltage"),
        "technology": kv.get("technology"),
        "ac_powered": kv.get("AC powered") == "true",
        "usb_powered": kv.get("USB powered") == "true",
    }


def parse_df(text: str) -> dict | None:
    """Parse `df -k <path>`; uses the last data line."""
    lines = [l for l in text.strip().splitlines() if l.strip()]
    if len(lines) < 2:
        return None
    parts = lines[-1].split()
    try:
        total_kb, used_kb, avail_kb = int(parts[1]), int(parts[2]), int(parts[3])
    except (IndexError, ValueError):
        return None
    return {
        "total_gb": round(total_kb / 1024**2, 2),
        "used_gb": round(used_kb / 1024**2, 2),
        "available_gb": round(avail_kb / 1024**2, 2),
        "used_pct": round(100 * used_kb / total_kb, 1) if total_kb else None,
    }


def parse_meminfo(text: str) -> dict:
    vals = {}
    for m in re.finditer(r"^(\w+):\s+(\d+)\s*kB", text, re.MULTILINE):
        vals[m.group(1)] = int(m.group(2))
    total = vals.get("MemTotal")
    avail = vals.get("MemAvailable")
    return {
        "total_gb": round(total / 1024**2, 2) if total else None,
        "available_gb": round(avail / 1024**2, 2) if avail else None,
    }


def parse_int(text: str | None) -> int | None:
    try:
        return int(text.strip()) if text else None
    except ValueError:
        return None
