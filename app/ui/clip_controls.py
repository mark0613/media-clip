from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from app.ui.player_controls import format_time


class ClipControls(QWidget):
    set_start_clicked = pyqtSignal()
    set_end_clicked = pyqtSignal()
    preview_clicked = pyqtSignal()
    clear_clicked = pyqtSignal()
    export_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self._btn_set_start = QPushButton('Set Start')
        self._btn_set_end = QPushButton('Set End')
        self._btn_preview = QPushButton('Preview Clip')
        self._btn_preview.setCheckable(True)
        self._btn_clear = QPushButton('Clear')
        self._btn_export = QPushButton('Export')
        self._btn_preview.setEnabled(False)
        self._btn_export.setEnabled(False)

        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(self._btn_set_start)
        buttons_layout.addWidget(self._btn_set_end)
        buttons_layout.addWidget(self._btn_preview)
        buttons_layout.addWidget(self._btn_export)
        buttons_layout.addWidget(self._btn_clear)

        self._label_start = QLabel('Start: --:--')
        self._label_end = QLabel('End: --:--')
        self._label_duration = QLabel('Duration: --:--')

        info_layout = QHBoxLayout()
        info_layout.addWidget(self._label_start)
        info_layout.addWidget(self._label_end)
        info_layout.addWidget(self._label_duration)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(buttons_layout)
        layout.addLayout(info_layout)

        self._btn_set_start.clicked.connect(self.set_start_clicked)
        self._btn_set_end.clicked.connect(self.set_end_clicked)
        self._btn_preview.clicked.connect(self.preview_clicked)
        self._btn_clear.clicked.connect(self.clear_clicked)
        self._btn_export.clicked.connect(self.export_clicked)

    def update_range(self, start_ms: int | None, end_ms: int | None, is_valid: bool, duration: int):
        self._label_start.setText(
            f'Start: {format_time(start_ms) if start_ms is not None else "--:--"}'
        )
        self._label_end.setText(f'End: {format_time(end_ms) if end_ms is not None else "--:--"}')
        self._label_duration.setText(f'Duration: {format_time(duration) if is_valid else "--:--"}')
        self._btn_preview.setEnabled(is_valid)
        self._btn_export.setEnabled(is_valid)
        if not is_valid:
            self._btn_preview.setChecked(False)

    def set_preview_active(self, active: bool):
        self._btn_preview.setChecked(active)
