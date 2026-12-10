


import json
import sys
import random
import math
import requests
from pathlib import Path
from PyQt5.QtCore import QElapsedTimer, QTimer, Qt, QPointF ,QDateTime , QLocale
from PyQt5.QtGui import QFont, QKeySequence, QPainter, QColor
from PyQt5.QtWidgets import (QApplication, QHBoxLayout, QLabel, QListWidget,
                             QPushButton, QShortcut, QVBoxLayout, QWidget)

RECORD_FILE = Path(__file__).with_name('record.json')

def format_ms(ms):
    cs = ms // 10
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f'{h:02d}:{m:02d}:{s:02d}.{cs:02d}'

class Stopwatch(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Christmas Stopwatch')
        self.resize(760, 650)
        self.setMinimumSize(600, 550)
        self.total_ms = 0
        self.clock = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_display)
        self.last_lap_ms = 0
        self.lap_count = 0
        self.longest_ms = self.load_record()
        self.snowflakes = [dict(x=random.randint(0, 760), y=random.randint(0, 650), speed=random.uniform(0.7, 2.5), size=random.randint(2, 5)) for _ in range(90)]
        self.light_colors = [QColor(c) for c in ('#FF3333', '#FFD700', '#00E676', '#00BFFF')]
        self.light_phase = 0
        self.init_ui()
        self.apply_theme()
        self.init_shortcuts()
        self.refresh_record_label()
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.animate_background)
        self.animation_timer.start(40)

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
        self.lap_list = QListWidget()
        self.lap_list.setFocusPolicy(Qt.NoFocus)
        self.record_label = QLabel()
        self.record_label.setAlignment(Qt.AlignCenter)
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

    def elapsed_ms(self):
        return self.total_ms

    def update_display(self):
        self.total_ms += self.clock.restart()
        self.time_label.setText(format_ms(self.elapsed_ms()))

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

    def load_record(self):
        try:
            return int(json.loads(RECORD_FILE.read_text())['longest_ms'])
        except (OSError, KeyError, ValueError, TypeError):
            return 0

    def check_record(self):
        current = self.elapsed_ms()
        if current > self.longest_ms:
            self.longest_ms = current
            try:
                RECORD_FILE.write_text(json.dumps({'longest_ms': current}))
            except OSError as error:
                print('Cannot save record:', error)
            self.refresh_record_label()

    def refresh_record_label(self):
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

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = Stopwatch()
    win.show()
    sys.exit(app.exec_())
