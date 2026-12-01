# Phone Health Check (phc)

Tool chạy trên máy tính, kiểm tra sức khỏe điện thoại **Android và iOS qua cáp USB**, không cần cài app lên máy.

- Android: dùng `adb` (thư viện `adbutils`)
- iOS: dùng `pymobiledevice3` (đọc được cycle count + độ chai pin mà app iOS không đọc được)

## Cài đặt

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[ios,dev]"
```

Yêu cầu:
- **Android**: bật *Tùy chọn nhà phát triển → Gỡ lỗi USB*, cắm máy, bấm "Cho phép".
- **iOS (Windows)**: cài *Apple Devices* hoặc *iTunes* để có driver usbmux; mở khóa iPhone và bấm "Tin cậy".

## Sử dụng

```powershell
phc devices            # liệt kê máy đang cắm
phc scan               # chạy check tự động, xuất reports/*.json
phc scan --manual      # thêm checklist cho người kiểm tra (màn hình, loa, camera...)
phc scan --serial <SERIAL_HOẶC_UDID> --out report.json
```

## Cấu trúc

```
src/phc/
├── cli.py                 # lệnh phc (typer + rich)
├── core/
│   ├── check.py           # HealthCheck, CheckResult, Status
│   ├── device.py          # Device, DeviceInfo, Platform
│   ├── discovery.py       # tìm máy Android + iOS
│   ├── registry.py        # danh sách check được chạy
│   ├── runner.py          # chạy check, tính điểm
│   └── thresholds.py      # ngưỡng pass/warn/fail
├── android/               # device.py (adb), parsers.py, checks.py
├── ios/                   # device.py (pymobiledevice3), parsers.py, checks.py
├── manual/checklist.py    # các bước kiểm tra thủ công
└── report/json_report.py
tests/fixtures/            # output adb / ioreg mẫu
```

## Thêm một check mới

1. Viết parser thuần trong `android/parsers.py` hoặc `ios/parsers.py` và test bằng fixture.
2. Tạo class kế thừa `HealthCheck` trong `checks.py` tương ứng, trả `self.result(Status..., **metrics)`.
3. Thêm instance vào `ANDROID_CHECKS` / `IOS_CHECKS`.

## Check hiện có

| Check | Android | iOS |
|---|---|---|
| Pin (%, nhiệt độ, health, cycle, độ chai) | ✅ (cycle/độ chai cần sysfs, nhiều máy chặn) | ✅ |
| Bộ nhớ trong | ✅ | ✅ |
| RAM | ✅ | — |
| Root / bootloader | ✅ | — |
| Checklist thủ công | ✅ | ✅ |

## Roadmap

- [ ] iOS: đọc panic log (`crash` service) để phát hiện lỗi phần cứng
- [ ] Android: cảm biến (`dumpsys sensorservice`), Wi-Fi/BT/SIM, test cảm ứng bằng `getevent`
- [ ] Report HTML/PDF + mã QR
- [ ] Quét nhiều máy song song
- [ ] Giao diện (Textual hoặc web local)

## Test

```powershell
pytest
```
