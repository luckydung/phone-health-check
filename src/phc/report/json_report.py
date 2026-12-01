from __future__ import annotations

import json
from dataclasses import asdict
from enum import Enum
from pathlib import Path

from phc import __version__
from phc.core.runner import ScanReport


def _default(obj):
    if isinstance(obj, Enum):
        return obj.value
    raise TypeError(f"Cannot serialize {type(obj)}")


def to_dict(report: ScanReport) -> dict:
    return {
        "tool_version": __version__,
        "started_at": report.started_at,
        "score": report.score,
        "device": asdict(report.device),
        "results": [asdict(r) for r in report.results],
    }


def write_json(report: ScanReport, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(to_dict(report), default=_default, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return path
