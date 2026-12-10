"""Project 20: PyQt5 Stopwatch (+ Lap, Longest-time record, Space shortcut)"""
import json
import sys
from pathlib import Path
import requests

try:
    from PyQt5.QtCore import QElapsedTimer, QTime, QTimer, Qt  # type: ignore
    from PyQt5.QtGui import QFont, QKeySequence  # type: ignore
    from PyQt5.QtWidgets import (QApplication, QHBoxLayout, QLabel, QListWidget,  # type: ignore
                                 QPushButton, QShortcut, QVBoxLayout, QWidget)
except ImportError:
    try:
        from PySide6.QtCore import QElapsedTimer, QTime, QTimer, Qt  # type: ignore
        from PySide6.QtGui import QFont, QKeySequence  # type: ignore
        from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel,  # type: ignore
                                       QListWidget, QPushButton, QShortcut,
                                       QVBoxLayout, QWidget)
    except ImportError:
        from PyQt6.QtCore import QElapsedTimer, QTime, QTimer, Qt as _Qt  # type: ignore
        from PyQt6.QtGui import QFont, QKeySequence  # type: ignore
        from PyQt6.QtWidgets import (QApplication, QHBoxLayout, QLabel,  # type: ignore
                                     QListWidget, QPushButton, QShortcut,
                                     QVBoxLayout, QWidget)

        class Qt:
            AlignCenter = _Qt.AlignmentFlag.AlignCenter
            NoFocus = _Qt.FocusPolicy.NoFocus
            Key_Space = _Qt.Key.Key_Space

RECORD_FILE = Path(__file__).with_name("record.json")


def format_ms(ms: int) -> str:
    """แปลง milliseconds -> 'hh:mm:ss.cc' (ทศนิยม 2 ตำแหน่ง)"""
    cs = ms // 10
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h:02d}:{m:02d}:{s:02d}.{cs:02d}"


class Stopwatch(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Stopwatch")
        self.time = QTime(0, 0, 0)          # เวลาที่นับสะสม
        self.clock = QElapsedTimer()        # วัดเวลาจริงระหว่าง tick (กันเวลาเพี้ยน)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_display)
        self.last_lap_ms = 0
        self.lap_count = 0
        self.longest_ms = self.load_record()  # [Challenge 2] อ่านตอนเปิดโปรแกรม

        self.init_ui()
        self.init_shortcuts()
        self.refresh_record_label()

    # ---------- UI ----------
    def init_ui(self):
        self.time_label = QLabel(format_ms(0))
        self.time_label.setAlignment(Qt.AlignCenter)
        self.time_label.setFont(QFont("Segoe UI", 60, QFont.Bold))
        self.time_label.setStyleSheet(
            "background-color: #b3e5fc; border-radius: 12px; padding: 10px;")

        self.start_btn = QPushButton("Start")
        self.stop_btn = QPushButton("Stop")
        self.reset_btn = QPushButton("Reset")
        self.lap_btn = QPushButton("Lap")   # [Challenge 1]
        self.weather_btn = QPushButton("Weather")
        for b in (self.start_btn, self.stop_btn, self.reset_btn, self.lap_btn, self.weather_btn):
            b.setFont(QFont("Segoe UI", 24, QFont.Bold))
            b.setFocusPolicy(Qt.NoFocus)    # กัน Space ไปกดปุ่มซ้ำกับ shortcut

        self.start_btn.clicked.connect(self.start)
        self.stop_btn.clicked.connect(self.stop)
        self.reset_btn.clicked.connect(self.reset)
        self.lap_btn.clicked.connect(self.lap)
        self.weather_btn.clicked.connect(self.show_weather)

        buttons = QHBoxLayout()
        for b in (self.start_btn, self.stop_btn, self.reset_btn, self.lap_btn, self.weather_btn):
            buttons.addWidget(b)

        self.lap_list = QListWidget()       # [Challenge 1] รายการเวลา Lap
        self.lap_list.setFocusPolicy(Qt.NoFocus)
        self.record_label = QLabel()        # [Challenge 2] ป้ายสถิติ
        self.record_label.setFont(QFont("Segoe UI", 14))

        layout = QVBoxLayout(self)
        layout.addWidget(self.time_label)
        layout.addLayout(buttons)
        layout.addWidget(self.record_label)
        layout.addWidget(self.lap_list)
        self.resize(620, 480)

    def init_shortcuts(self):
        # [Challenge 3] Spacebar = สลับ Start/Stop
        self.space = QShortcut(QKeySequence(Qt.Key_Space), self)
        self.space.activated.connect(self.toggle)

    # ---------- Core ----------
    def start(self):
        if not self.timer.isActive():
            self.clock.restart()
            self.timer.start(10)

    def stop(self):
        if self.timer.isActive():
            self.update_display()           # เก็บเศษเวลาล่าสุดก่อนหยุด
            self.timer.stop()
        self.check_record()

    def reset(self):
        self.stop()                         # stop() จะเช็คสถิติให้แล้ว
        self.time = QTime(0, 0, 0)
        self.last_lap_ms = 0
        self.lap_count = 0
        self.lap_list.clear()               # ล้างรายการ Lap
        self.time_label.setText(format_ms(0))

    def toggle(self):
        self.stop() if self.timer.isActive() else self.start()

    def elapsed_ms(self) -> int:
        return QTime(0, 0, 0).msecsTo(self.time)

    def update_display(self):
        self.time = self.time.addMSecs(self.clock.restart())
        self.time_label.setText(format_ms(self.elapsed_ms()))

    # ---------- Challenge 1: Lap ----------
    def lap(self):
        if not self.timer.isActive():
            return
        total = self.elapsed_ms()
        split = total - self.last_lap_ms
        self.last_lap_ms = total
        self.lap_count += 1
        self.lap_list.addItem(
            f"Lap {self.lap_count:02d}   {format_ms(split)}   (รวม {format_ms(total)})")
        self.lap_list.scrollToBottom()

    # ---------- Challenge 2: Longest record ----------
    def load_record(self) -> int:
        try:
            return int(json.loads(RECORD_FILE.read_text())["longest_ms"])
        except (FileNotFoundError, KeyError, ValueError, json.JSONDecodeError):
            return 0

    def check_record(self):
        current = self.elapsed_ms()
        if current > self.longest_ms:
            self.longest_ms = current
            RECORD_FILE.write_text(json.dumps({"longest_ms": current}))
            self.refresh_record_label()

    def refresh_record_label(self):
        self.record_label.setText(f"Longest Time: {format_ms(self.longest_ms)}")

    def show_weather(self):
        try:
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": 13.7563,
                "longitude": 100.5018,
                "current": "temperature_2m"
            }
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            temp = data["current"]["temperature_2m"]
            self.weather_btn.setText(f"Bangkok: {temp} °C")
        except Exception:
            self.weather_btn.setText("Weather unavailable")
if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Stopwatch()
    win.show()
    sys.exit(app.exec_())
