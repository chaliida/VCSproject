feature/bonus-clock
import sys
import json
import random
import math
from datetime import datetime




import json
import sys
import random
import math
import requests
feature/bonus-clock
from pathlib import Path
from PyQt5.QtCore import QElapsedTimer, QTimer, Qt, QPointF
from PyQt5.QtGui import QFont, QKeySequence, QPainter, QColor
from PyQt5.QtWidgets import (QApplication, QHBoxLayout, QLabel, QListWidget,
                             QPushButton, QShortcut, QVBoxLayout, QWidget)

feature/bonus-clock
try:
    from zoneinfo import ZoneInfo
    BKK = ZoneInfo("Asia/Bangkok")
except Exception:
    # ถ้าไม่มี tzdata (เช่นบน Windows) ให้ใช้เวลาของเครื่องแทน
    BKK = None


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

RECORD_FILE = Path(__file__).with_name('record.json')
feature/bonus-clock

def format_ms(ms):
    cs = ms // 10
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
feature/bonus-clock

    return f"{h:02d}:{m:02d}:{s:02d}.{cs:02d}"


# STOPWATCH

    return f'{h:02d}:{m:02d}:{s:02d}.{cs:02d}'
feature/bonus-clock

class Stopwatch(QWidget):
    def __init__(self):
        super().__init__()
feature/bonus-clock

        self.setWindowTitle("Christmas Stopwatch")
        self.resize(760, 700)
        self.setMinimumSize(600, 600)

        # Stopwatch data
        self.elapsed = 0
        self.last_lap_ms = 0
        self.lap_count = 0


        self.setWindowTitle('Christmas Stopwatch')
        self.resize(760, 650)
        self.setMinimumSize(600, 550)
        self.total_ms = 0
feature/bonus-clock
        self.clock = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_display)
        self.last_lap_ms = 0
        self.lap_count = 0
        self.longest_ms = self.load_record()
feature/bonus-clock

        # Snow
        self.snowflakes = []

        for _ in range(90):
            self.snowflakes.append({
                "x": random.randint(0, 760),
                "y": random.randint(0, 700),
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


        self.snowflakes = [dict(x=random.randint(0, 760), y=random.randint(0, 650), speed=random.uniform(0.7, 2.5), size=random.randint(2, 5)) for _ in range(90)]
        self.light_colors = [QColor(c) for c in ('#FF3333', '#FFD700', '#00E676', '#00BFFF')]
feature/bonus-clock
        self.light_phase = 0
        self.init_ui()
        self.apply_theme()
        self.init_shortcuts()
        self.refresh_record_label()
feature/bonus-clock
        self.setup_clock()          # <<< เวลาปัจจุบัน

        # Animation

feature/bonus-clock
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.animate_background)
        self.animation_timer.start(40)

feature/bonus-clock
    # USER INTERFACE

    def init_ui(self):

        self.title_label = QLabel("CHRISTMAS STOPWATCH")
        self.title_label.setAlignment(ALIGN_CENTER)
        self.title_label.setFont(QFont("Segoe UI", 25, FONT_BOLD))

        self.subtitle_label = QLabel("MERRY CHRISTMAS & HAPPY NEW YEAR")
        self.subtitle_label.setAlignment(ALIGN_CENTER)
        self.subtitle_label.setFont(QFont("Segoe UI", 11))

        # Current time (Bangkok)
        self.clock_label = QLabel()
        self.clock_label.setAlignment(ALIGN_CENTER)
        self.clock_label.setFont(QFont("Segoe UI", 18, FONT_BOLD))

        self.date_label = QLabel()
        self.date_label.setAlignment(ALIGN_CENTER)
        self.date_label.setFont(QFont("Segoe UI", 11))

        # Stopwatch display
        self.time_label = QLabel(format_ms(0))
        self.time_label.setAlignment(ALIGN_CENTER)
        self.time_label.setFont(QFont("Segoe UI", 52, FONT_BOLD))

        # Buttons
        self.start_btn = QPushButton("START")
        self.stop_btn = QPushButton("STOP")
        self.reset_btn = QPushButton("RESET")
        self.lap_btn = QPushButton("LAP")

        for btn in (self.start_btn, self.stop_btn,
                    self.reset_btn, self.lap_btn):
            btn.setFont(QFont("Segoe UI", 14, FONT_BOLD))
            btn.setMinimumHeight(55)
            btn.setFocusPolicy(NO_FOCUS)

        self.start_btn.clicked.connect(self.start)
        self.stop_btn.clicked.connect(self.stop)
        self.reset_btn.clicked.connect(self.reset)
        self.lap_btn.clicked.connect(self.lap)

        button_layout = QHBoxLayout()

        for btn in (self.start_btn, self.stop_btn,
                    self.reset_btn, self.lap_btn):
            button_layout.addWidget(btn)

        # Record
        self.record_label = QLabel()
        self.record_label.setAlignment(ALIGN_CENTER)

        # Lap history
        self.lap_title = QLabel("LAP HISTORY")
        self.lap_title.setAlignment(ALIGN_CENTER)
        self.lap_title.setFont(QFont("Segoe UI", 15, FONT_BOLD))


    def init_ui(self):
        self.title_label = QLabel('Christmas Stopwatch')
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont('Segoe UI', 30, QFont.Bold))
        self.subtitle_label = QLabel('Merry Christmas & Happy New Year')
        self.subtitle_label.setAlignment(Qt.AlignCenter)
        self.subtitle_label.setFont(QFont('Segoe UI', 14))
        self.time_label = QLabel(format_ms(0))
        self.time_label.setAlignment(Qt.AlignCenter)
        self.time_label.setFont(QFont('Segoe UI', 60, QFont.Bold))
        self.start_btn = QPushButton('Start')
        self.stop_btn = QPushButton('Stop')
        self.reset_btn = QPushButton('Reset')
        self.lap_btn = QPushButton('Lap')
        self.weather_btn = QPushButton('Weather')
        buttons = QHBoxLayout()
        for b, action in zip((self.start_btn, self.stop_btn, self.reset_btn, self.lap_btn, self.weather_btn), (self.start, self.stop, self.reset, self.lap, self.show_weather)):
            b.setFont(QFont('Segoe UI', 16, QFont.Bold))
            b.setFocusPolicy(Qt.NoFocus)
            b.setMinimumHeight(50)
            b.clicked.connect(action)
            buttons.addWidget(b)
        self.lap_title = QLabel('Lap Records')
        self.lap_title.setFont(QFont('Segoe UI', 16, QFont.Bold))
feature/bonus-clock
        self.lap_list = QListWidget()
        self.lap_list.setFocusPolicy(Qt.NoFocus)
        self.record_label = QLabel()
        self.record_label.setAlignment(Qt.AlignCenter)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 35, 25, 25)
        layout.setSpacing(12)
        layout.addWidget(self.title_label)
        layout.addWidget(self.subtitle_label)
feature/bonus-clock
        layout.addSpacing(8)
        layout.addWidget(self.clock_label)
        layout.addWidget(self.date_label)
        layout.addSpacing(8)

feature/bonus-clock
        layout.addWidget(self.time_label)
        layout.addLayout(buttons)
        layout.addWidget(self.record_label)
        layout.addWidget(self.lap_title)
        layout.addWidget(self.lap_list)

feature/bonus-clock
        layout.setContentsMargins(25, 38, 25, 20)
        layout.setSpacing(10)

    # CURRENT TIME CLOCK

    def setup_clock(self):
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(200)     # เช็คถี่ๆ เพื่อให้วินาทีเปลี่ยนตรงเวลา
        self.update_clock()

    def update_clock(self):
        now = datetime.now(BKK) if BKK else datetime.now()
        self.clock_label.setText("Bangkok Time  " + now.strftime("%H:%M:%S"))
        self.date_label.setText(now.strftime("%A, %d %B %Y"))

    # CHRISTMAS THEME


feature/bonus-clock
    def apply_theme(self):
        self.setStyleSheet('''
            QWidget { background-color: #10251D; color: #FFF8E7; font-family: Segoe UI; }
            QListWidget { background-color: #18382B; border: 2px solid #C5A044; border-radius: 12px; color: white; font-size: 14px; padding: 8px; }
            QListWidget::item { padding: 9px; border-bottom: 1px solid #315340; }
            QListWidget::item:selected { background-color: #A83232; }
            QPushButton { color: white; border-radius: 12px; padding: 10px; }
            QPushButton:hover { border: 2px solid #FFD700; }
        ''')
        self.title_label.setStyleSheet('color: #FFD700; background: transparent;')
        self.subtitle_label.setStyleSheet('color: #D8E8D8; background: transparent;')
        self.time_label.setStyleSheet('background-color: #18382B; color: #FFD700; border: 3px solid #C5A044; border-radius: 18px; padding: 20px;')
        self.start_btn.setStyleSheet('QPushButton { background-color: #237A45; } QPushButton:hover { background-color: #2FA65C; }')
        self.stop_btn.setStyleSheet('QPushButton { background-color: #A83232; } QPushButton:hover { background-color: #D94444; }')
        self.reset_btn.setStyleSheet('QPushButton { background-color: #B68A32; color: #10251D; } QPushButton:hover { background-color: #E5B94F; }')
        self.lap_btn.setStyleSheet('QPushButton { background-color: #315C48; border: 1px solid #C5A044; } QPushButton:hover { background-color: #477A5C; }')
        self.weather_btn.setStyleSheet('QPushButton { background-color: #315A75; border: 1px solid #C5A044; } QPushButton:hover { background-color: #427D9E; }')
        self.record_label.setStyleSheet('color: #FFD700; font-size: 16px; font-weight: bold; padding: 8px; background: transparent;')
        self.lap_title.setStyleSheet('color: #FFD700; background: transparent;')

feature/bonus-clock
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

        self.title_label.setStyleSheet(
            "color: #FFD700; background: transparent;")

        self.subtitle_label.setStyleSheet(
            "color: #D8E8D8; background: transparent;")

        # Current time
        self.clock_label.setStyleSheet(
            "color: #7CFFB2; background: transparent;")

        self.date_label.setStyleSheet(
            "color: #D8E8D8; background: transparent;")

        # Time display
        self.time_label.setStyleSheet("""
            background-color: #18382B;
            color: #FFD700;
            border: 3px solid #C5A044;
            border-radius: 18px;
            padding: 20px;
        """)

        self.start_btn.setStyleSheet("""
            QPushButton { background-color: #237A45; }
            QPushButton:hover { background-color: #2FA65C; }
        """)

        self.stop_btn.setStyleSheet("""
            QPushButton { background-color: #A83232; }
            QPushButton:hover { background-color: #D94444; }
        """)

        self.reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #B68A32;
                color: #10251D;
            }
            QPushButton:hover { background-color: #E5B94F; }
        """)

        self.lap_btn.setStyleSheet("""
            QPushButton {
                background-color: #315C48;
                border: 1px solid #C5A044;
            }
            QPushButton:hover { background-color: #477A5C; }
        """)

        self.record_label.setStyleSheet("""
            color: #FFD700;
            font-size: 16px;
            font-weight: bold;
            padding: 8px;
            background: transparent;
        """)

        self.lap_title.setStyleSheet(
            "color: #FFD700; background: transparent;")

    # KEYBOARD SHORTCUT

    def init_shortcuts(self):
        self.space = QShortcut(QKeySequence("Space"), self)
        self.space.activated.connect(self.toggle)

    # START / STOP / RESET / TOGGLE


    def animate_background(self):
        for snow in self.snowflakes:
            snow['y'] += snow['speed']
            snow['x'] += math.sin(snow['y'] / 30) * 0.5
            if snow['y'] > self.height():
                snow['y'] = -5
                snow['x'] = random.randint(0, self.width())
        self.light_phase += 1
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        painter.fillRect(self.rect(), QColor('#10251D'))
        for snow in self.snowflakes:
            painter.setBrush(QColor(255, 255, 255, 190))
            painter.drawEllipse(QPointF(snow['x'], snow['y']), snow['size'], snow['size'])
        for i, x in enumerate(range(20, self.width(), 35)):
            color = self.light_colors[(i + self.light_phase // 8) % len(self.light_colors)]
            painter.setBrush(color)
            painter.drawEllipse(QPointF(x, 15), 6, 6)
        painter.end()

    def init_shortcuts(self):
        self.space = QShortcut(QKeySequence('Space'), self)
        self.space.activated.connect(self.toggle)

feature/bonus-clock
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
        self.total_ms = 0
        self.last_lap_ms = 0
        self.lap_count = 0
        self.lap_list.clear()
        self.time_label.setText(format_ms(0))

    def toggle(self):
        if self.timer.isActive():
            self.stop()
        else:
            self.start()

feature/bonus-clock
    # UPDATE TIME

    def update_display(self):
        self.elapsed += self.clock.restart()
        self.time_label.setText(format_ms(self.elapsed))

    # LAP

    def elapsed_ms(self):
        return self.total_ms

    def update_display(self):
        self.total_ms += self.clock.restart()
        self.time_label.setText(format_ms(self.elapsed_ms()))
feature/bonus-clock

    def lap(self):
        if not self.timer.isActive():
            return
        self.update_display()
        total = self.elapsed_ms()
        split = total - self.last_lap_ms
        self.last_lap_ms = total
        self.lap_count += 1
        self.lap_list.addItem(f'Lap {self.lap_count:02d}   {format_ms(split)}   (Total {format_ms(total)})')
        self.lap_list.scrollToBottom()

feature/bonus-clock
    # LOAD / CHECK RECORD

    def load_record(self):
        try:
            data = json.loads(RECORD_FILE.read_text(encoding="utf-8"))
            return int(data["longest_ms"])

        except (FileNotFoundError, KeyError, ValueError,
                TypeError, json.JSONDecodeError, OSError):
            return 0

    def check_record(self):
        current = self.elapsed


    def load_record(self):
        try:
            return int(json.loads(RECORD_FILE.read_text())['longest_ms'])
        except (OSError, KeyError, ValueError, TypeError):
            return 0

    def check_record(self):
        current = self.elapsed_ms()
feature/bonus-clock
        if current > self.longest_ms:
            self.longest_ms = current
            try:
feature/bonus-clock
                RECORD_FILE.write_text(
                    json.dumps({"longest_ms": current}, indent=4),
                    encoding="utf-8"
                )

                RECORD_FILE.write_text(json.dumps({'longest_ms': current}))
feature/bonus-clock
            except OSError as error:
                print('Cannot save record:', error)
            self.refresh_record_label()

    def refresh_record_label(self):
feature/bonus-clock
        self.record_label.setText(
            f"RECORD: {format_ms(self.longest_ms)}"
        )

    # SNOW ANIMATION

    def animate_background(self):

        for snow in self.snowflakes:

            snow["y"] += snow["speed"]
            snow["x"] += math.sin(snow["y"] / 30) * 0.5

            if snow["y"] > self.height():
                snow["y"] = -5
                snow["x"] = random.randint(0, self.width())

        self.light_phase += 1
        self.update()

    # DRAW CHRISTMAS LIGHTS & SNOW

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(ANTIALIAS)

        # Snow
        painter.setPen(NO_PEN)

        for snow in self.snowflakes:
            painter.setBrush(QColor(255, 255, 255, 190))
            painter.drawEllipse(
                QPointF(snow["x"], snow["y"]),
                snow["size"],
                snow["size"]
            )

        # Christmas light wire
        painter.setPen(QPen(QColor("#C5A044"), 2))
        painter.drawLine(0, 12, self.width(), 12)

        # Christmas bulbs
        for i in range(12):
            x = i * (self.width() / 11)

            color = self.light_colors[
                (i + self.light_phase // 5) % len(self.light_colors)
            ]

            painter.setPen(NO_PEN)
            painter.setBrush(color)
            painter.drawEllipse(QPointF(x, 17), 6, 8)

        painter.end()

    # CLOSE

    def closeEvent(self, event):
        self.stop()
        self.animation_timer.stop()
        self.clock_timer.stop()
        event.accept()


# MAIN

if __name__ == "__main__":
=======
        self.record_label.setText(f'Longest Time: {format_ms(self.longest_ms)}')

    def show_weather(self):
        try:
            url = 'https://api.open-meteo.com/v1/forecast'
            params = {'latitude': 13.7563, 'longitude': 100.5018, 'current': 'temperature_2m'}
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            temp = response.json()['current']['temperature_2m']
            self.weather_btn.setText(f'Bangkok: {temp} °C')
        except Exception:
            self.weather_btn.setText('Weather unavailable')
feature/bonus-clock

if __name__ == '__main__':
    app = QApplication(sys.argv)
feature/bonus-clock
    app.setApplicationName("Christmas Stopwatch")

    window = Stopwatch()
    window.show()

    if BINDING == "PyQt5":
        sys.exit(app.exec_())
    else:
        sys.exit(app.exec())

    win = Stopwatch()
    win.show()
    sys.exit(app.exec_())
feature/bonus-clock
