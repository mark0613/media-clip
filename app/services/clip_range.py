from PyQt6.QtCore import QObject, pyqtSignal


class ClipRange(QObject):
    range_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._start_ms: int | None = None
        self._end_ms: int | None = None

    @property
    def start_ms(self) -> int | None:
        return self._start_ms

    @property
    def end_ms(self) -> int | None:
        return self._end_ms

    def set_start(self, ms: int):
        self._start_ms = ms
        self.range_changed.emit()

    def set_end(self, ms: int):
        self._end_ms = ms
        self.range_changed.emit()

    def clear(self):
        self._start_ms = None
        self._end_ms = None
        self.range_changed.emit()

    def is_valid(self) -> bool:
        return (
            self._start_ms is not None
            and self._end_ms is not None
            and self._start_ms < self._end_ms
        )

    def duration(self) -> int:
        if not self.is_valid():
            return 0
        return self._end_ms - self._start_ms
