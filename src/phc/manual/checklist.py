"""Technician checklist: things that cannot be measured over USB (display, speakers, camera...)."""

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
    ManualStep("manual.display", "Display", Category.DISPLAY,
               "Show a full-screen white/black image: any dead pixels, tint or burn-in?"),
    ManualStep("manual.touch", "Touch screen", Category.DISPLAY,
               "Drag an icon across all 4 corners and edges: any area that does not respond?"),
    ManualStep("manual.speaker", "Loudspeaker + earpiece", Category.AUDIO,
               "Play music / make a call: is the sound distorted or unusually quiet?"),
    ManualStep("manual.mic", "Microphone", Category.AUDIO,
               "Record with a voice recorder app and play it back: is it clear?"),
    ManualStep("manual.camera", "Front/rear cameras + flash", Category.CAMERA,
               "Take a photo with each camera and turn on the flash: does it focus, any blur spots?"),
    ManualStep("manual.buttons", "Hardware buttons", Category.SYSTEM,
               "Press power, volume up/down and the mute switch (iPhone): do they all work?"),
    ManualStep("manual.vibration", "Vibration", Category.SYSTEM, "Toggle vibrate mode: does the phone vibrate?"),
    ManualStep("manual.biometric", "Face ID / fingerprint", Category.SECURITY,
               "Try enrolling a face / fingerprint: does it succeed?"),
    ManualStep("manual.charging", "Charging port", Category.BATTERY,
               "Plug in the charger and wiggle the cable: does charging cut in and out?"),
    ManualStep("manual.sim", "Signal / SIM", Category.CONNECTIVITY,
               "Insert a SIM, make a call and use mobile data: is there signal, can you call?"),
    ManualStep("manual.parts", "Non-genuine parts warning", Category.SYSTEM,
               "Settings > General > About: any 'Parts and Service History' / unknown part entry?",
               frozenset({Platform.IOS})),
]


def steps_for(platform: Platform) -> list[ManualStep]:
    return [s for s in STEPS if platform in s.platforms]


AskFn = Callable[[ManualStep], tuple[Status, str]]


def run_checklist(platform: Platform, ask: AskFn) -> list[CheckResult]:
    """`ask` is supplied by the UI (CLI, web...) and returns (status, note)."""
    results = []
    for step in steps_for(platform):
        status, note = ask(step)
        results.append(CheckResult(step.id, step.name, step.category, status, {"mode": "manual"}, note))
    return results
