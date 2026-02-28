from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSlider, QStyle, QVBoxLayout, QWidget

from app.ui.clip_marker_bar import ClipMarkerBar


def format_time(ms: int) -> str:
    total_seconds = max(0, ms) // 1000
    m, s = divmod(total_seconds, 60)
    h, m = divmod(m, 60)
    return f'{h:d}:{m:02d}:{s:02d}'


class ClickableSlider(QSlider):
    """QSlider that jumps to the clicked position instead of stepping."""

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            val = QStyle.sliderValueFromPosition(
                self.minimum(), self.maximum(), int(event.position().x()), self.width()
            )
            self.setValue(val)
            self.sliderMoved.emit(val)
        super().mousePressEvent(event)


class PlayerControls(QWidget):
    play_pause_clicked = pyqtSignal()
    seek_requested = pyqtSignal(int)
    open_file_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_slider_pressed = False
        self._duration = 0

        self._btn_open = QPushButton('Open File')
        self._btn_play_pause = QPushButton('▶')
        self._btn_play_pause.setFixedWidth(48)

        self._slider = ClickableSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(0, 0)
        self._clip_marker_bar = ClipMarkerBar()

        slider_column = QVBoxLayout()
        slider_column.setSpacing(0)
        slider_column.setContentsMargins(0, 0, 0, 0)
        slider_column.addWidget(self._slider)
        slider_column.addWidget(self._clip_marker_bar)

        self._label_current = QLabel('0:00:00')
        self._label_current.setFixedWidth(60)
        self._label_duration = QLabel('0:00:00')
        self._label_duration.setFixedWidth(60)

        controls_layout = QHBoxLayout()
        controls_layout.addWidget(self._btn_open)
        controls_layout.addWidget(self._btn_play_pause)
        controls_layout.addWidget(self._label_current)
        controls_layout.addLayout(slider_column, stretch=1)
        controls_layout.addWidget(self._label_duration)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(controls_layout)

        self._btn_open.clicked.connect(self.open_file_clicked)
        self._btn_play_pause.clicked.connect(self.play_pause_clicked)
        self._slider.sliderPressed.connect(self._on_slider_pressed)
        self._slider.sliderReleased.connect(self._on_slider_released)
        self._slider.sliderMoved.connect(self._on_slider_moved)

    def update_position(self, position_ms: int):
        if not self._is_slider_pressed:
            self._slider.setValue(position_ms)
        self._label_current.setText(format_time(position_ms))

    def update_duration(self, duration_ms: int):
        self._duration = duration_ms
        self._slider.setRange(0, duration_ms)
        self._label_duration.setText(format_time(duration_ms))
        self._clip_marker_bar.set_duration(duration_ms)

    @property
    def clip_marker_bar(self) -> ClipMarkerBar:
        return self._clip_marker_bar

    def set_playing(self, playing: bool):
        self._btn_play_pause.setText('⏸' if playing else '▶')

    def _on_slider_pressed(self):
        self._is_slider_pressed = True

    def _on_slider_released(self):
        self._is_slider_pressed = False
        self.seek_requested.emit(self._slider.value())

    def _on_slider_moved(self, value: int):
        self._label_current.setText(format_time(value))
        self.seek_requested.emit(value)
