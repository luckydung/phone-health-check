from __future__ import annotations


def parse_battery(raw: dict) -> dict:
    """Normalize the AppleSmartBattery (IORegistry) dict into metrics."""
    design = raw.get("DesignCapacity")
    # NominalChargeCapacity is closer to "Battery Health" in Settings than AppleRawMaxCapacity
    full = raw.get("NominalChargeCapacity") or raw.get("AppleRawMaxCapacity")
    temp = raw.get("Temperature")  # units of 1/100 °C
    return {
        "level_pct": raw.get("CurrentCapacity"),
        "cycle_count": raw.get("CycleCount"),
        "design_capacity_mah": design,
        "full_charge_capacity_mah": full,
        "health_pct": round(100 * full / design, 1) if full and design else None,
        "temperature_c": round(temp / 100, 1) if temp is not None else None,
        "voltage_mv": raw.get("Voltage"),
        "is_charging": raw.get("IsCharging"),
        "external_connected": raw.get("ExternalConnected"),
    }


def parse_disk_usage(raw: dict) -> dict | None:
    total = raw.get("TotalDataCapacity")
    avail = raw.get("TotalDataAvailable") or raw.get("AmountDataAvailable")
    if not total or avail is None:
        return None
    gb = 1000**3  # Apple uses decimal GB
    return {
        "disk_total_gb": round(raw.get("TotalDiskCapacity", 0) / gb, 1) or None,
        "total_gb": round(total / gb, 2),
        "available_gb": round(avail / gb, 2),
        "used_pct": round(100 * (total - avail) / total, 1),
    }
