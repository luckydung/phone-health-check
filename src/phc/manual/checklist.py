"""Checklist cho người kiểm tra: những thứ không đo được qua USB (màn hình, loa, camera...)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from phc.core.check import Category, CheckResult, Status
from phc.core.device import Platform

BOTH = frozenset({Platform.ANDROID, Platform.IOS})


@dataclass(frozen=True)
class ManualStep:
    id: str
    name: str
    category: Category
    instruction: str
    platforms: frozenset[Platform] = BOTH


STEPS: list[ManualStep] = [
    ManualStep("manual.display", "Màn hình", Category.DISPLAY,
               "Mở ảnh nền trắng/đen toàn màn hình: có điểm chết, ám màu, burn-in không?"),
    ManualStep("manual.touch", "Cảm ứng", Category.DISPLAY,
               "Kéo một icon đi khắp 4 góc và cạnh màn hình: có vùng nào không nhận không?"),
    ManualStep("manual.speaker", "Loa ngoài + loa trong", Category.AUDIO,
               "Phát nhạc / gọi thử: âm thanh có rè, nhỏ bất thường không?"),
    ManualStep("manual.mic", "Micro", Category.AUDIO,
               "Ghi âm bằng app ghi âm rồi phát lại: có nghe rõ không?"),
    ManualStep("manual.camera", "Camera trước/sau + flash", Category.CAMERA,
               "Chụp thử từng camera, bật đèn flash: có lấy nét, có vết mờ không?"),
    ManualStep("manual.buttons", "Nút cứng", Category.SYSTEM,
               "Bấm nút nguồn, tăng/giảm âm lượng, gạt rung (iPhone): đều hoạt động?"),
    ManualStep("manual.vibration", "Rung", Category.SYSTEM, "Bật/tắt chế độ rung: máy có rung?"),
    ManualStep("manual.biometric", "Face ID / vân tay", Category.SECURITY,
               "Đăng ký thử khuôn mặt / vân tay: có thành công không?"),
    ManualStep("manual.charging", "Cổng sạc", Category.BATTERY,
               "Cắm sạc, lắc nhẹ dây: có bị chập chờn ngắt sạc không?"),
    ManualStep("manual.sim", "Sóng / SIM", Category.CONNECTIVITY,
               "Lắp SIM, gọi thử và vào 4G: có sóng, gọi được không?"),
    ManualStep("manual.truetone", "Thông báo linh kiện không chính hãng", Category.SYSTEM,
               "Cài đặt > Cài đặt chung > Giới thiệu: có mục 'Lịch sử bộ phận' / linh kiện không xác định?",
               frozenset({Platform.IOS})),
]


def steps_for(platform: Platform) -> list[ManualStep]:
    return [s for s in STEPS if platform in s.platforms]


AskFn = Callable[[ManualStep], tuple[Status, str]]


def run_checklist(platform: Platform, ask: AskFn) -> list[CheckResult]:
    """`ask` do UI cung cấp (CLI, web...) và trả (status, ghi chú)."""
    results = []
    for step in steps_for(platform):
        status, note = ask(step)
        results.append(CheckResult(step.id, step.name, step.category, status, {"mode": "manual"}, note))
    return results
