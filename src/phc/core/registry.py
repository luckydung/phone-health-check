from __future__ import annotations

from phc.android.checks import ANDROID_CHECKS
from phc.core.check import HealthCheck
from phc.ios.checks import IOS_CHECKS

ALL_CHECKS: list[HealthCheck] = [*ANDROID_CHECKS, *IOS_CHECKS]
