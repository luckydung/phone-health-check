# Phone Health Check (phc)

A desktop tool that checks the health of **Android and iOS phones over USB**, with nothing installed on the phone.

- Android: via `adb` (`adbutils` library)
- iOS: via `pymobiledevice3` (reads battery cycle count and wear level, which an iOS app cannot)

## Installation

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[ios,dev]"
```

Requirements:
- **Android**: enable *Developer options → USB debugging*, plug in the phone and tap "Allow".
- **iOS (Windows)**: install *Apple Devices* or *iTunes* for the usbmux driver; unlock the iPhone and tap "Trust".

## Usage

```powershell
phc devices            # list connected phones
phc scan               # run automatic checks, write reports/*.json
phc scan --manual      # add the technician checklist (display, speakers, camera...)
phc scan --serial <SERIAL_OR_UDID> --out report.json
```

## Layout

```
src/phc/
├── cli.py                 # phc command (typer + rich)
├── core/
│   ├── check.py           # HealthCheck, CheckResult, Status
│   ├── device.py          # Device, DeviceInfo, Platform
│   ├── discovery.py       # find Android + iOS devices
│   ├── registry.py        # list of checks to run
│   ├── runner.py          # run checks, compute score
│   └── thresholds.py      # pass/warn/fail thresholds
├── android/               # device.py (adb), parsers.py, checks.py
├── ios/                   # device.py (pymobiledevice3), parsers.py, checks.py
├── manual/checklist.py    # manual inspection steps
└── report/json_report.py
tests/fixtures/            # sample adb / ioreg output
```

## Adding a check

1. Write a pure parser in `android/parsers.py` or `ios/parsers.py` and test it with a fixture.
2. Add a `HealthCheck` subclass in the matching `checks.py` that returns `self.result(Status..., **metrics)`.
3. Register an instance in `ANDROID_CHECKS` / `IOS_CHECKS`.

## Current checks

| Check | Android | iOS |
|---|---|---|
| Battery (level, temperature, health, cycles, wear) | ✅ (cycles/wear need sysfs access, blocked on many phones) | ✅ |
| Internal storage | ✅ | ✅ |
| RAM | ✅ | — |
| Root / bootloader | ✅ | — |
| Manual checklist | ✅ | ✅ |

## Roadmap

- [ ] iOS: read panic logs (`crash` service) to detect hardware faults
- [ ] Android: sensors (`dumpsys sensorservice`), Wi-Fi/BT/SIM, touch test via `getevent`
- [ ] HTML/PDF report + QR code
- [ ] Scan multiple devices in parallel
- [ ] UI (Textual or local web)

## Tests

```powershell
pytest
```
