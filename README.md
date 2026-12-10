# Project 20: PyQt5 Stopwatch

โปรแกรมจับเวลา (Start / Stop / Reset) แสดงผลระดับ 1/100 วินาที

## Features
- [x] พื้นฐาน: Start / Stop / Reset
- [x] Challenge 1: ปุ่ม Lap + รายการ split time (Reset แล้วล้างรายการ)
- [x] Challenge 2: บันทึกเวลานานที่สุดลง `record.json` (อ่านตอนเปิดโปรแกรม)
- [x] Challenge 3: กด Spacebar สลับ Start/Stop
- [ ] Bonus ส่วนที่เพิ่มมา : อุณหภูมิ , ธีมสี, วันที่และเวลาเรียลไทม์

## วิธีรัน
```bash
python -m venv venv
venv\Scripts\activate        # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python stopwatch.py
```

## ตารางแบ่งงาน (กรอกชื่อสมาชิก)
| งาน | ผู้รับผิดชอบ | Branch |
|---|---|---|
| Layout + ปุ่มพื้นฐาน (Checkpoint 1-2) | 6713066 | `feature/base-ui` |
| QTimer + update_display (3-4) | 6713066 | `feature/timer` |
| Stop/Reset (5) | 6713066 | `feature/stop-reset` |
| Challenge 1: Lap | 6713066 | `feature/lap` |
| Challenge 2: Longest record | 6713066 | `feature/record` |
| Challenge 3: QShortcut | 6713066 | `feature/shortcut` |
| Bonus: แสดงวันที่และเวลาเรียลไทม์ |6713193| `feature/bonus-clock` |
| Bonus: ธีมหน้าจอ |6713061 | `feature/bonus-theme` |
| Bonus: แสดงอุณหภูมิ | 6713080 | `feature/bonus-temperature` |

