# Project 20: PyQt5 Stopwatch

โปรแกรมจับเวลา (Start / Stop / Reset) แสดงผลระดับ 1/100 วินาที

## Features
- [x] พื้นฐาน: Start / Stop / Reset
- [x] Challenge 1: ปุ่ม Lap + รายการ split time (Reset แล้วล้างรายการ)
- [x] Challenge 2: บันทึกเวลานานที่สุดลง `record.json` (อ่านตอนเปิดโปรแกรม)
- [x] Challenge 3: กด Spacebar สลับ Start/Stop
- [ ] Bonus (เพิ่มได้ตามอัธยาศัย): สภาพอากาศ, ธีมสี, export Lap เป็น CSV ฯลฯ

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
| Layout + ปุ่มพื้นฐาน (Checkpoint 1-2) |6713066 | `feature/base-ui` |
| QTimer + update_display (3-4) |6713066| `feature/timer` |
| Stop/Reset (5) |Peeraphat| `feature/stop-reset` |
| Challenge 1: Lap |Peetaphat| `feature/lap` |
| Challenge 2: Longest record |Kasidetch| `feature/record` |
| Challenge 3: QShortcut |Kasidetch| `feature/shortcut` |
| Bonus |Patteera| `feature/bonus-xxx` |

## ขั้นตอนทำงานร่วมกันบน GitHub
1. หัวหน้ากลุ่ม: สร้าง Repo บน GitHub → Settings → Collaborators → เชิญเพื่อน + อาจารย์
2. ทุกคน clone:  `git clone <repo-url>` แล้วเปิดโฟลเดอร์ใน VS Code
3. **ห้าม commit ตรงเข้า `main`** ให้แตก branch ของตัวเอง:
   `git checkout -b feature/lap`
4. ทำงาน → `git add .` → `git commit -m "feat(lap): เพิ่มปุ่ม Lap และรายการ split (ชื่อ)"`
5. `git push -u origin feature/lap` → เปิด **Pull Request** บน GitHub ให้เพื่อนรีวิวแล้ว Merge
6. ก่อนเริ่มงานใหม่: `git checkout main && git pull`

อาจารย์ตรวจได้จาก: **Insights → Contributors**, ประวัติ **Commits** / **Pull requests**,
หรือ `git log --author="ชื่อ"` และ `git blame stopwatch.py`

> ตั้ง `git config user.name` / `user.email` ให้เป็นชื่อจริงของตัวเอง เพื่อให้ประวัติแสดงตรงตามคนทำ
