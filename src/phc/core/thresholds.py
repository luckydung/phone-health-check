"""Ngưỡng đánh giá dùng chung. Chỉnh ở đây thay vì rải trong từng check."""

BATTERY_HEALTH_WARN = 85.0   # % dung lượng còn lại so với thiết kế
BATTERY_HEALTH_FAIL = 75.0
BATTERY_TEMP_WARN = 40.0     # °C
BATTERY_TEMP_FAIL = 48.0
BATTERY_CYCLE_WARN = 500
STORAGE_USED_WARN = 90.0     # % đã dùng
STORAGE_USED_FAIL = 97.0


def grade_battery_health(pct: float | None) -> str:
    if pct is None:
        return "unknown"
    if pct < BATTERY_HEALTH_FAIL:
        return "fail"
    if pct < BATTERY_HEALTH_WARN:
        return "warn"
    return "pass"
