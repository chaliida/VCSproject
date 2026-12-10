


"""Project 20: PyQt5 Stopwatch (+ Lap, Longest-time record, Space shortcut)"""
import json
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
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
BKK = ZoneInfo("Asia/Bangkok")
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
        self.setup_clock()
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

    def setup_clock(self):
        self.clock_label = QLabel()
        self.clock_label.setAlignment(Qt.AlignCenter)
        self.clock_label.setFont(QFont("Segoe UI", 16, QFont.Bold))

        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)

        self.update_clock()

    def update_clock(self):
        now = datetime.now(BKK)
        self.clock_label.setText(
            "Bangkok Time: " + now.strftime("%H:%M:%S")
        )

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Stopwatch()
    win.show()
    sys.exit(app.exec_())


"""Project 20: Christmas Stopwatch"""

import json
import sys
 feature/bonus-clock

from datetime import datetime
from zoneinfo import ZoneInfo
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
BKK = ZoneInfo("Asia/Bangkok")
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
        self.setup_clock()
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

    def setup_clock(self):
        self.clock_label = QLabel()
        self.clock_label.setAlignment(Qt.AlignCenter)
        self.clock_label.setFont(QFont("Segoe UI", 16, QFont.Bold))

        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)

        self.update_clock()

    def update_clock(self):
        now = datetime.now(BKK)
        self.clock_label.setText(
            "Bangkok Time: " + now.strftime("%H:%M:%S")
        )

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Stopwatch()
    win.show()
    sys.exit(app.exec_())



import json
main
import sys
import json
main
import random
import math
from pathlib import Path
import requests

# ---------- Import PyQt ----------

try:
    from PyQt5.QtCore import QElapsedTimer, QTime, QTimer, Qt, QPointF
    from PyQt5.QtGui import QFont, QKeySequence, QPainter, QColor
    from PyQt5.QtWidgets import (
        QApplication,
        QHBoxLayout,
        QLabel,
        QListWidget,
        QPushButton,
        QShortcut,
        QVBoxLayout,
        QWidget
    )

    BINDING = "PyQt5"

except ImportError:
    try:
        from PySide6.QtCore import QElapsedTimer, QTime, QTimer, Qt, QPointF
        from PySide6.QtGui import (
            QFont,
            QKeySequence,
            QPainter,
            QColor,
            QShortcut
        )
        from PySide6.QtWidgets import (
            QApplication,
            QHBoxLayout,
            QLabel,
            QListWidget,
            QPushButton,
            QVBoxLayout,
            QWidget
        )

        BINDING = "PySide6"

    except ImportError:
        from PyQt6.QtCore import QElapsedTimer, QTime, QTimer, Qt, QPointF
        from PyQt6.QtGui import (
            QFont,
            QKeySequence,
            QPainter,
            QColor,
            QShortcut
        )
        from PyQt6.QtWidgets import (
            QApplication,
            QHBoxLayout,
            QLabel,
            QListWidget,
            QPushButton,
            QVBoxLayout,
            QWidget
        )

        BINDING = "PyQt6"


# ---------- Qt Version Constants ----------

if BINDING == "PyQt5":
    ALIGN_CENTER = Qt.AlignCenter
    NO_FOCUS = Qt.NoFocus
    NO_PEN = Qt.NoPen
    ANTIALIAS = QPainter.Antialiasing
    FONT_BOLD = QFont.Bold

else:
    ALIGN_CENTER = Qt.AlignmentFlag.AlignCenter
    NO_FOCUS = Qt.FocusPolicy.NoFocus
    NO_PEN = Qt.PenStyle.NoPen
    ANTIALIAS = QPainter.RenderHint.Antialiasing
    FONT_BOLD = QFont.Weight.Bold


# ---------- Record File ----------

RECORD_FILE = Path(__file__).with_name("record.json")


# ---------- Time Format ----------

def format_ms(ms: int) -> str:
    """แปลง milliseconds เป็น hh:mm:ss.cc"""

    cs = ms // 10
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)

    return f"{h:02d}:{m:02d}:{s:02d}.{cs:02d}"


# ---------- Stopwatch Class ----------

class Stopwatch(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Christmas Stopwatch")
        self.resize(760, 650)
        self.setMinimumSize(600, 550)

        # Stopwatch
        self.time = QTime(0, 0, 0)
        self.clock = QElapsedTimer()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_display)

        # Lap
        self.last_lap_ms = 0
        self.lap_count = 0

        # Longest record
        self.longest_ms = self.load_record()

        # Snow
        self.snowflakes = []

        for _ in range(90):
            self.snowflakes.append({
                "x": random.randint(0, 760),
                "y": random.randint(0, 650),
                "speed": random.uniform(0.7, 2.5),
                "size": random.randint(2, 5)
            })

        # Christmas lights
        self.light_colors = [
            QColor("#FF3333"),
            QColor("#FFD700"),
            QColor("#00E676"),
            QColor("#00BFFF")
        ]

        self.light_phase = 0

        # Create interface
        self.init_ui()
        self.apply_theme()
        self.init_shortcuts()
        self.refresh_record_label()

        # Animation
        self.animation_timer = QTimer(self)

        self.animation_timer.timeout.connect(
            self.animate_background
        )

        self.animation_timer.start(40)


    # ---------- User Interface ----------

    def init_ui(self):

        # Title
        self.title_label = QLabel("Christmas Stopwatch")
        self.title_label.setAlignment(ALIGN_CENTER)
        self.title_label.setFont(
            QFont("Segoe UI", 30, FONT_BOLD)
        )

        # Subtitle
        self.subtitle_label = QLabel(
            "Merry Christmas & Happy New Year"
        )

        self.subtitle_label.setAlignment(ALIGN_CENTER)
        self.subtitle_label.setFont(
            QFont("Segoe UI", 14)
        )

        # Time display
        self.time_label = QLabel(format_ms(0))
        self.time_label.setAlignment(ALIGN_CENTER)

        self.time_label.setFont(
            QFont("Segoe UI", 60, FONT_BOLD)
        )

        # Buttons
        self.start_btn = QPushButton("Start")
        self.stop_btn = QPushButton("Stop")
        self.reset_btn = QPushButton("Reset")
        self.lap_btn = QPushButton("Lap")
        self.weather_btn = QPushButton("Weather")

        all_buttons = (
            self.start_btn,
            self.stop_btn,
            self.reset_btn,
            self.lap_btn,
            self.weather_btn
        )

        for button in all_buttons:

            button.setFont(
                QFont("Segoe UI", 16, FONT_BOLD)
            )

            button.setFocusPolicy(NO_FOCUS)
            button.setMinimumHeight(50)

        # Connect buttons
        self.start_btn.clicked.connect(self.start)
        self.stop_btn.clicked.connect(self.stop)
        self.reset_btn.clicked.connect(self.reset)
        self.lap_btn.clicked.connect(self.lap)

        self.weather_btn.clicked.connect(
            self.show_weather
        )

        # Button layout
        buttons = QHBoxLayout()

        for button in all_buttons:
            buttons.addWidget(button)

        # Lap title
        self.lap_title = QLabel("Lap Records")

        self.lap_title.setFont(
            QFont("Segoe UI", 16, FONT_BOLD)
        )

        # Lap list
        self.lap_list = QListWidget()
        self.lap_list.setFocusPolicy(NO_FOCUS)

        # Longest record
        self.record_label = QLabel()

        self.record_label.setFont(
            QFont("Segoe UI", 14)
        )

        self.record_label.setAlignment(ALIGN_CENTER)

        # Main layout
        layout = QVBoxLayout(self)

        layout.setContentsMargins(25, 35, 25, 25)
        layout.setSpacing(12)

        layout.addWidget(self.title_label)
        layout.addWidget(self.subtitle_label)
        layout.addWidget(self.time_label)
        layout.addLayout(buttons)
        layout.addWidget(self.record_label)
        layout.addWidget(self.lap_title)
        layout.addWidget(self.lap_list)


    # ---------- Christmas Theme ----------

    def apply_theme(self):

        self.setStyleSheet("""
            QWidget {
                background-color: #10251D;
                color: #FFF8E7;
                font-family: Segoe UI;
            }

            QListWidget {
                background-color: #18382B;
                border: 2px solid #C5A044;
                border-radius: 12px;
                color: #FFFFFF;
                font-size: 14px;
                padding: 8px;
            }

            QListWidget::item {
                padding: 9px;
                border-bottom: 1px solid #315340;
            }

            QListWidget::item:selected {
                background-color: #A83232;
            }

            QPushButton {
                color: white;
                border-radius: 12px;
                padding: 10px;
            }

            QPushButton:hover {
                border: 2px solid #FFD700;
            }
        """)

        # Title
        self.title_label.setStyleSheet("""
            color: #FFD700;
            background: transparent;
        """)

        # Subtitle
        self.subtitle_label.setStyleSheet("""
            color: #D8E8D8;
            background: transparent;
        """)

        # Time display
        self.time_label.setStyleSheet("""
            background-color: #18382B;
            color: #FFD700;
            border: 3px solid #C5A044;
            border-radius: 18px;
            padding: 20px;
        """)

        # Start button
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #237A45;
            }

            QPushButton:hover {
                background-color: #2FA65C;
            }
        """)

        # Stop button
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #A83232;
            }

            QPushButton:hover {
                background-color: #D94444;
            }
        """)

        # Reset button
        self.reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #B68A32;
                color: #10251D;
            }

            QPushButton:hover {
                background-color: #E5B94F;
            }
        """)

        # Lap button
        self.lap_btn.setStyleSheet("""
            QPushButton {
                background-color: #315C48;
                border: 1px solid #C5A044;
            }

            QPushButton:hover {
                background-color: #477A5C;
            }
        """)

        # Weather button
        self.weather_btn.setStyleSheet("""
            QPushButton {
                background-color: #315A75;
                border: 1px solid #C5A044;
            }

            QPushButton:hover {
                background-color: #427D9E;
            }
        """)

        # Longest record
        self.record_label.setStyleSheet("""
            color: #FFD700;
            font-size: 16px;
            font-weight: bold;
            padding: 8px;
            background: transparent;
        """)

        # Lap title
        self.lap_title.setStyleSheet("""
            color: #FFD700;
            background: transparent;
        """)


    # ---------- Background Animation ----------

    def animate_background(self):

        for snow in self.snowflakes:

            snow["y"] += snow["speed"]

            snow["x"] += math.sin(
                snow["y"] / 30
            ) * 0.5

            if snow["y"] > self.height():

                snow["y"] = -5

                snow["x"] = random.randint(

                    0, self.width()

                )

        self.light_phase += 1

        self.update()

    # ---------- Draw Snow & Christmas Lights ----------

    def paintEvent(self, event):

        super().paintEvent(event)

        painter = QPainter(self)

        painter.setRenderHint(ANTIALIAS)

        painter.setPen(NO_PEN)

        # Background

        painter.fillRect(

            self.rect(),

            QColor("#10251D")

        )

        # Draw snow

        for snow in self.snowflakes:

            painter.setBrush(

                QColor(255, 255, 255, 190)

            )

            painter.drawEllipse(

                QPointF(snow["x"], snow["y"]),

                snow["size"],

                snow["size"]

            )

        # Draw Christmas lights

        for i, x in enumerate(

            range(20, self.width(), 35)

        ):

            color = self.light_colors[

                (i + self.light_phase // 8)

                % len(self.light_colors)

            ]

            painter.setBrush(color)

            painter.drawEllipse(

                QPointF(x, 15),

                6,

                6

            )

        painter.end()

    # ---------- Keyboard Shortcut ----------

    def init_shortcuts(self):

        # Spacebar = Start / Stop

        self.space = QShortcut(

            QKeySequence("Space"),

            self

        )

        self.space.activated.connect(

            self.toggle

        )

    # ---------- Stopwatch Core ----------

    def start(self):

        if not self.timer.isActive():

            self.clock.start()

            self.timer.start(10)

    def stop(self):

        if self.timer.isActive():

            self.update_display()

            self.timer.stop()

        self.check_record()

    def reset(self):

        self.stop()

        self.time = QTime(0, 0, 0)

        self.last_lap_ms = 0

        self.lap_count = 0

        self.lap_list.clear()

        self.time_label.setText(

            format_ms(0)

        )

    def toggle(self):

        if self.timer.isActive():

            self.stop()

        else:

            self.start()

    def elapsed_ms(self) -> int:

        return QTime(0, 0, 0).msecsTo(

            self.time

        )

    def update_display(self):

        self.time = self.time.addMSecs(

            self.clock.restart()

        )

        self.time_label.setText(

            format_ms(self.elapsed_ms())

        )

    # ---------- Challenge 1: Lap ----------

    def lap(self):

        if not self.timer.isActive():

            return

        self.update_display()

        total = self.elapsed_ms()

        split = total - self.last_lap_ms

        self.last_lap_ms = total

        self.lap_count += 1

        self.lap_list.addItem(

            f"Lap {self.lap_count:02d}   "

            f"{format_ms(split)}   "

            f"(รวม {format_ms(total)})"

        )

        self.lap_list.scrollToBottom()

    # ---------- Challenge 2: Longest Record ----------

    def load_record(self) -> int:

        try:

            return int(

                json.loads(

                    RECORD_FILE.read_text()

                )["longest_ms"]

            )

        except (

            OSError,

            KeyError,

            TypeError,

            ValueError,

            json.JSONDecodeError

        ):

            return 0

    def check_record(self):

        current = self.elapsed_ms()

        if current > self.longest_ms:

            self.longest_ms = current

            try:

                RECORD_FILE.write_text(

                    json.dumps({

                        "longest_ms": current

                    })

                )

            except OSError as error:

                print("Cannot save record:", error)

            self.refresh_record_label()

    def refresh_record_label(self):

        self.record_label.setText(

            f"Longest Time: "

            f"{format_ms(self.longest_ms)}"

        )

    # ---------- Weather API ----------

    def show_weather(self):

        try:

            url = (

                "https://api.open-meteo.com"

                "/v1/forecast"

            )

            params = {

                "latitude": 13.7563,

                "longitude": 100.5018,

                "current": "temperature_2m"

            }

            response = requests.get(

                url,

                params=params,

                timeout=5

            )

            response.raise_for_status()

            data = response.json()

            temp = data["current"]["temperature_2m"]

            self.weather_btn.setText(

                f"Bangkok: {temp} °C"

            )

        except Exception:

            self.weather_btn.setText(

                "Weather unavailable"

            )

# ---------- Main Program ----------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    win = Stopwatch()

    win.show()

    if BINDING == "PyQt5":

        sys.exit(app.exec_())

    else:

        sys.exit(app.exec())