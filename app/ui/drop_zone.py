from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget


class DropZone(QWidget):
    file_dropped = pyqtSignal(str)
    open_clicked = pyqtSignal()

    SUPPORTED_EXTENSIONS = {
        '.mp4',
        '.mov',
        '.mkv',
        '.avi',
        '.mp3',
        '.wav',
        '.aac',
        '.m4a',
        '.flac',
        '.ogg',
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)

        self._label = QLabel('Drag & Drop media file here')
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setStyleSheet('font-size: 18px; color: #888;')

        self._btn_open = QPushButton('Open File')
        self._btn_open.setFixedWidth(160)
        self._btn_open.setStyleSheet('font-size: 14px; padding: 8px;')

        layout = QVBoxLayout(self)
        layout.addStretch()
        layout.addWidget(self._label, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(16)
        layout.addWidget(self._btn_open, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()

        self._btn_open.clicked.connect(self.open_clicked)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.isLocalFile() and self._is_supported(url.toLocalFile()):
                    event.acceptProposedAction()
                    return
        event.ignore()

    def dropEvent(self, event: QDropEvent):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if self._is_supported(path):
                self.file_dropped.emit(path)
                return

    def _is_supported(self, path: str) -> bool:
        lower = path.lower()
        return any(lower.endswith(ext) for ext in self.SUPPORTED_EXTENSIONS)
