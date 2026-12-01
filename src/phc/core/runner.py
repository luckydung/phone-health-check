from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable, Iterable

from phc.core.check import CheckResult, HealthCheck, Status
from phc.core.device import Device, DeviceInfo

SCORE = {Status.PASS: 1.0, Status.WARN: 0.5, Status.FAIL: 0.0}


@dataclass
class ScanReport:
    device: DeviceInfo
    results: list[CheckResult] = field(default_factory=list)
    started_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def score(self) -> float | None:
        """Score 0-100, counting only checks that ended pass/warn/fail."""
        scored = [r for r in self.results if r.status in SCORE]
        if not scored:
            return None
        return round(100 * sum(SCORE[r.status] for r in scored) / len(scored), 1)


def run_checks(
    device: Device,
    checks: Iterable[HealthCheck],
    on_result: Callable[[CheckResult], None] | None = None,
) -> ScanReport:
    report = ScanReport(device=device.info())
    for check in checks:
        if not check.supports(device):
            continue
        try:
            res = check.run(device)
        except Exception as exc:  # one failing check must not break the whole scan
            res = check.result(Status.ERROR, f"{type(exc).__name__}: {exc}")
        report.results.append(res)
        if on_result:
            on_result(res)
    return report
