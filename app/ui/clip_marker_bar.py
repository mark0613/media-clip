from PyQt6.QtCore import QPointF, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QMouseEvent, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QWidget

MARKER_SIZE = 8
MARKER_COLOR_START = QColor('#4CAF50')
MARKER_COLOR_END = QColor('#F44336')
HIT_TOLERANCE = 8


class ClipMarkerBar(QWidget):
    start_changed = pyqtSignal(int)
    end_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._duration = 0
        self._start_ms: int | None = None
        self._end_ms: int | None = None
        self._dragging: str | None = None
        self.setFixedHeight(MARKER_SIZE + 4)
        self.setCursor(Qt.CursorShape.ArrowCursor)

    def set_duration(self, duration_ms: int):
        self._duration = duration_ms
        self.update()

    def set_range(self, start_ms: int | None, end_ms: int | None):
        self._start_ms = start_ms
        self._end_ms = end_ms
        self.update()

    def _ms_to_x(self, ms: int) -> float:
        if self._duration <= 0:
            return 0.0
        return ms / self._duration * self.width()

    def _x_to_ms(self, x: float) -> int:
        if self._duration <= 0:
            return 0
        return max(0, min(int(x / self.width() * self._duration), self._duration))

    def _draw_marker(self, painter: QPainter, x: float, color: QColor):
        y = self.height()
        triangle = QPolygonF(
            [
                QPointF(x, 0),
                QPointF(x - MARKER_SIZE / 2, y),
                QPointF(x + MARKER_SIZE / 2, y),
            ]
        )
        painter.setBrush(QBrush(color))
        painter.setPen(QPen(color.darker(120), 1))
        painter.drawPolygon(triangle)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if self._start_ms is not None and self._end_ms is not None and self._duration > 0:
            start_x = self._ms_to_x(self._start_ms)
            end_x = self._ms_to_x(self._end_ms)
            region_color = QColor(100, 180, 255, 40)
            painter.fillRect(int(start_x), 0, int(end_x - start_x), self.height(), region_color)

        if self._start_ms is not None:
            self._draw_marker(painter, self._ms_to_x(self._start_ms), MARKER_COLOR_START)
        if self._end_ms is not None:
            self._draw_marker(painter, self._ms_to_x(self._end_ms), MARKER_COLOR_END)

        painter.end()

    def _hit_test(self, x: float) -> str | None:
        if self._start_ms is not None and self._end_ms is not None:
            start_x = self._ms_to_x(self._start_ms)
            end_x = self._ms_to_x(self._end_ms)
            dist_start = abs(x - start_x)
            dist_end = abs(x - end_x)
            if dist_start <= HIT_TOLERANCE and dist_end <= HIT_TOLERANCE:
                return 'start' if dist_start <= dist_end else 'end'
            if dist_start <= HIT_TOLERANCE:
                return 'start'
            if dist_end <= HIT_TOLERANCE:
                return 'end'
        elif self._start_ms is not None and abs(x - self._ms_to_x(self._start_ms)) <= HIT_TOLERANCE:
            return 'start'
        elif self._end_ms is not None and abs(x - self._ms_to_x(self._end_ms)) <= HIT_TOLERANCE:
            return 'end'
        return None

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = self._hit_test(event.position().x())
            if self._dragging:
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._dragging:
            ms = self._x_to_ms(event.position().x())
            if self._dragging == 'start':
                self.start_changed.emit(ms)
            else:
                self.end_changed.emit(ms)
        else:
            hit = self._hit_test(event.position().x())
            self.setCursor(Qt.CursorShape.OpenHandCursor if hit else Qt.CursorShape.ArrowCursor)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if self._dragging:
            self._dragging = None
            self.setCursor(Qt.CursorShape.ArrowCursor)
        super().mouseReleaseEvent(event)
