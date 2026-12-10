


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



import json
main
import sys
import json
import random
import math
from pathlib import Path


# PYQT COMPATIBILITY


try:
    from PyQt5.QtCore import Qt, QTimer, QElapsedTimer, QPointF
    from PyQt5.QtGui import QFont, QKeySequence, QColor, QPainter, QPen
    from PyQt5.QtWidgets import (
        QApplication, QWidget, QLabel, QPushButton,
        QListWidget, QHBoxLayout, QVBoxLayout, QShortcut
    )
    BINDING = "PyQt5"

except ImportError:
    try:
        from PySide6.QtCore import Qt, QTimer, QElapsedTimer, QPointF
        from PySide6.QtGui import (
            QFont, QKeySequence, QColor, QPainter, QPen, QShortcut
        )
        from PySide6.QtWidgets import (
            QApplication, QWidget, QLabel, QPushButton,
            QListWidget, QHBoxLayout, QVBoxLayout
        )
        BINDING = "PySide6"

    except ImportError:
        from PyQt6.QtCore import Qt, QTimer, QElapsedTimer, QPointF
        from PyQt6.QtGui import (
            QFont, QKeySequence, QColor, QPainter, QPen, QShortcut
        )
        from PyQt6.QtWidgets import (
            QApplication, QWidget, QLabel, QPushButton,
            QListWidget, QHBoxLayout, QVBoxLayout
        )
        BINDING = "PyQt6"



# QT VERSION CONSTANTS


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



# FILE


RECORD_FILE = Path(__file__).with_name("record.json")



# TIME FORMAT


def format_ms(ms):
    cs = ms // 10
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)

    return f"{h:02d}:{m:02d}:{s:02d}.{cs:02d}"



# STOPWATCH


class Stopwatch(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Christmas Stopwatch")
        self.resize(760, 650)
        self.setMinimumSize(600, 550)

        # Stopwatch data
        self.elapsed = 0
        self.last_lap_ms = 0
        self.lap_count = 0

        self.clock = QElapsedTimer()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_display)

        # Record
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

  
    # USER INTERFACE
  

    def init_ui(self):

        self.title_label = QLabel(
            "CHRISTMAS STOPWATCH"
        )
        self.title_label.setAlignment(ALIGN_CENTER)
        self.title_label.setFont(
            QFont("Segoe UI", 25, FONT_BOLD)
        )

        self.subtitle_label = QLabel(
            "MERRY CHRISTMAS & HAPPY NEW YEAR"
        )
        self.subtitle_label.setAlignment(ALIGN_CENTER)
        self.subtitle_label.setFont(
            QFont("Segoe UI", 11)
        )

        # Stopwatch display
        self.time_label = QLabel(format_ms(0))
        self.time_label.setAlignment(ALIGN_CENTER)
        self.time_label.setFont(
            QFont("Segoe UI", 52, FONT_BOLD)
        )

        # Buttons
        self.start_btn = QPushButton("START")
        self.stop_btn = QPushButton("STOP")
        self.reset_btn = QPushButton("RESET")
        self.lap_btn = QPushButton("LAP")

        for btn in (
            self.start_btn,
            self.stop_btn,
            self.reset_btn,
            self.lap_btn
        ):
            btn.setFont(QFont("Segoe UI", 14, FONT_BOLD))
            btn.setMinimumHeight(55)
            btn.setFocusPolicy(NO_FOCUS)

        self.start_btn.clicked.connect(self.start)
        self.stop_btn.clicked.connect(self.stop)
        self.reset_btn.clicked.connect(self.reset)
        self.lap_btn.clicked.connect(self.lap)

        button_layout = QHBoxLayout()

        for btn in (
            self.start_btn,
            self.stop_btn,
            self.reset_btn,
            self.lap_btn
        ):
            button_layout.addWidget(btn)

        # Record
        self.record_label = QLabel()
        self.record_label.setAlignment(ALIGN_CENTER)

        # Lap history
        self.lap_title = QLabel("LAP HISTORY")
        self.lap_title.setAlignment(ALIGN_CENTER)
        self.lap_title.setFont(
            QFont("Segoe UI", 15, FONT_BOLD)
        )

        self.lap_list = QListWidget()
        self.lap_list.setFocusPolicy(NO_FOCUS)

        # Layout
        layout = QVBoxLayout(self)

        layout.addWidget(self.title_label)
        layout.addWidget(self.subtitle_label)
        layout.addSpacing(15)
        layout.addWidget(self.time_label)
        layout.addSpacing(12)
        layout.addLayout(button_layout)
        layout.addWidget(self.record_label)
        layout.addWidget(self.lap_title)
        layout.addWidget(self.lap_list)

        layout.setContentsMargins(25, 38, 25, 20)
        layout.setSpacing(12)

   
    # CHRISTMAS THEME
   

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

        # Start
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #237A45;
            }
            QPushButton:hover {
                background-color: #2FA65C;
            }
        """)

        # Stop
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #A83232;
            }
            QPushButton:hover {
                background-color: #D94444;
            }
        """)

        # Reset
        self.reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #B68A32;
                color: #10251D;
            }
            QPushButton:hover {
                background-color: #E5B94F;
            }
        """)

        # Lap
        self.lap_btn.setStyleSheet("""
            QPushButton {
                background-color: #315C48;
                border: 1px solid #C5A044;
            }
            QPushButton:hover {
                background-color: #477A5C;
            }
        """)

        self.record_label.setStyleSheet("""
            color: #FFD700;
            font-size: 16px;
            font-weight: bold;
            padding: 8px;
            background: transparent;
        """)

        self.lap_title.setStyleSheet("""
            color: #FFD700;
            background: transparent;
        """)


    # KEYBOARD SHORTCUT
  

    def init_shortcuts(self):

        self.space = QShortcut(
            QKeySequence("Space"), self
        )

        self.space.activated.connect(self.toggle)


    # START


    def start(self):

        if not self.timer.isActive():

            self.clock.start()
            self.timer.start(10)

    
    # STOP
   

    def stop(self):

        if self.timer.isActive():

            self.update_display()
            self.timer.stop()

        self.check_record()

    
    # RESET
   

    def reset(self):

        self.stop()

        self.elapsed = 0
        self.last_lap_ms = 0
        self.lap_count = 0

        self.lap_list.clear()

        self.time_label.setText(format_ms(0))

  
    # TOGGLE
   

    def toggle(self):

        if self.timer.isActive():
            self.stop()
        else:
            self.start()

    # UPDATE TIME
  

    def update_display(self):

        self.elapsed += self.clock.restart()

        self.time_label.setText(
            format_ms(self.elapsed)
        )

    # LAP
    

    def lap(self):

        if not self.timer.isActive():
            return

        total = self.elapsed
        split = total - self.last_lap_ms

        self.last_lap_ms = total
        self.lap_count += 1

        self.lap_list.addItem(
            f"❄ Lap {self.lap_count:02d}   "
            f"{format_ms(split)}   "
            f"(Total: {format_ms(total)})"
        )

        self.lap_list.scrollToBottom()

 
    # LOAD RECORD
   

    def load_record(self):

        try:
            data = json.loads(
                RECORD_FILE.read_text(encoding="utf-8")
            )

            return int(data["longest_ms"])

        except (
            FileNotFoundError,
            KeyError,
            ValueError,
            TypeError,
            json.JSONDecodeError,
            OSError
        ):
            return 0

    
    # CHECK RECORD


    def check_record(self):

        current = self.elapsed

        if current > self.longest_ms:

            self.longest_ms = current

            try:
                RECORD_FILE.write_text(
                    json.dumps(
                        {"longest_ms": current},
                        indent=4
                    ),
                    encoding="utf-8"
                )

            except OSError as error:
                print("Cannot save record:", error)

            self.refresh_record_label()

   
    # RECORD LABEL


    def refresh_record_label(self):

        self.record_label.setText(
            f"RECORD: {format_ms(self.longest_ms)}"
        )

 
    # SNOW ANIMATION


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


    # DRAW CHRISTMAS LIGHTS & SNOW
   
    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(ANTIALIAS)

        # Snow
        painter.setPen(NO_PEN)

        for snow in self.snowflakes:

            painter.setBrush(
                QColor(255, 255, 255, 190)
            )

            painter.drawEllipse(
                QPointF(snow["x"], snow["y"]),
                snow["size"],
                snow["size"]
            )

        # Christmas light wire
        painter.setPen(
            QPen(QColor("#C5A044"), 2)
        )

        painter.drawLine(
            0, 12, self.width(), 12
        )

        # Christmas bulbs
        for i in range(12):

            x = i * (
                self.width() / 11
            )

            color = self.light_colors[
                (i + self.light_phase // 5)
                % len(self.light_colors)
            ]

            painter.setPen(NO_PEN)
            painter.setBrush(color)

            painter.drawEllipse(
                QPointF(x, 17),
                6,
                8
            )

        painter.end()

  
    # CLOSE
   

    def closeEvent(self, event):

        self.stop()

        self.animation_timer.stop()

        event.accept()



# MAIN


if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setApplicationName(
        "Christmas Stopwatch"
    )

    window = Stopwatch()
    window.show()

    if BINDING == "PyQt5":
        sys.exit(app.exec_())
    else:
        sys.exit(app.exec())
