"""Shared grading thresholds. Tune them here instead of inside each check."""

BATTERY_HEALTH_WARN = 85.0   # % of design capacity remaining
BATTERY_HEALTH_FAIL = 75.0
BATTERY_TEMP_WARN = 40.0     # °C
BATTERY_TEMP_FAIL = 48.0
BATTERY_CYCLE_WARN = 500
STORAGE_USED_WARN = 90.0     # % used
STORAGE_USED_FAIL = 97.0


def grade_battery_health(pct: float | None) -> str:
    if pct is None:
        return "unknown"
    if pct < BATTERY_HEALTH_FAIL:
        return "fail"
    if pct < BATTERY_HEALTH_WARN:
        return "warn"
    return "pass"
