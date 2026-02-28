import os

from PyQt6.QtCore import QSettings
from PyQt6.QtGui import QAction, QKeySequence, QShortcut
from PyQt6.QtMultimediaWidgets import QVideoWidget
from PyQt6.QtWidgets import (
    QFileDialog,
    QMainWindow,
    QMessageBox,
    QProgressDialog,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.services.clip_range import ClipRange
from app.services.export_worker import ExportWorker
from app.services.media_player import MediaPlayerCore
from app.ui.clip_controls import ClipControls
from app.ui.drop_zone import DropZone
from app.ui.player_controls import PlayerControls

MEDIA_FILTERS = (
    'Media Files (*.mp4 *.mov *.mkv *.avi *.mp3 *.wav *.aac *.m4a *.flac *.ogg);;All Files (*)'
)
SKIP_DELTA_MS = 3000


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Media Clip')
        self.setMinimumSize(800, 600)

        self._player_core = MediaPlayerCore(self)
        self._clip_range = ClipRange(self)
        self._export_worker: ExportWorker | None = None
        self._is_previewing = False
        self._settings = QSettings()
        self._last_dir = self._settings.value('last_open_dir', '')

        self._setup_ui()
        self._setup_menu()
        self._setup_shortcuts()
        self._connect_signals()

    def _setup_ui(self):
        self._stacked = QStackedWidget()

        self._drop_zone = DropZone()
        self._stacked.addWidget(self._drop_zone)

        self._video_widget = QVideoWidget()
        self._player_core.set_video_output(self._video_widget)
        self._player_controls = PlayerControls()
        self._clip_controls = ClipControls()

        player_page = QWidget()
        player_layout = QVBoxLayout(player_page)
        player_layout.addWidget(self._video_widget, stretch=1)
        player_layout.addWidget(self._player_controls)
        player_layout.addWidget(self._clip_controls)
        self._stacked.addWidget(player_page)

        self.setCentralWidget(self._stacked)

    def _setup_menu(self):
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu('File')

        open_action = QAction('Open', self)
        open_action.setShortcut(QKeySequence('Ctrl+O'))
        open_action.triggered.connect(self._on_open_file)
        file_menu.addAction(open_action)

        export_action = QAction('Export', self)
        export_action.setShortcut(QKeySequence('Ctrl+E'))
        export_action.triggered.connect(self._on_export)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        quit_action = QAction('Quit', self)
        quit_action.setShortcut(QKeySequence('Ctrl+Q'))
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

    def _setup_shortcuts(self):
        shortcut_space = QShortcut(QKeySequence('Space'), self)
        shortcut_space.activated.connect(self._player_core.toggle_playback)

        shortcut_right = QShortcut(QKeySequence('Right'), self)
        shortcut_right.activated.connect(lambda: self._player_core.skip(SKIP_DELTA_MS))

        shortcut_left = QShortcut(QKeySequence('Left'), self)
        shortcut_left.activated.connect(lambda: self._player_core.skip(-SKIP_DELTA_MS))

    def _connect_signals(self):
        self._player_core.position_changed.connect(self._player_controls.update_position)
        self._player_core.duration_changed.connect(self._player_controls.update_duration)
        self._player_core.state_changed.connect(
            lambda state: self._player_controls.set_playing(
                state == self._player_core.player.PlaybackState.PlayingState
            )
        )
        self._player_core.media_loaded.connect(self._on_media_loaded)
        self._player_core.error_occurred.connect(self._on_error)
        self._player_core.position_changed.connect(self._on_position_for_preview)

        self._drop_zone.open_clicked.connect(self._on_open_file)
        self._drop_zone.file_dropped.connect(self._load_file)

        self._player_controls.open_file_clicked.connect(self._on_open_file)
        self._player_controls.play_pause_clicked.connect(self._player_core.toggle_playback)
        self._player_controls.seek_requested.connect(self._player_core.seek)

        self._clip_controls.set_start_clicked.connect(self._on_set_start)
        self._clip_controls.set_end_clicked.connect(self._on_set_end)
        self._clip_controls.preview_clicked.connect(self._on_preview_clip)
        self._clip_controls.clear_clicked.connect(self._on_clear_clip)
        self._clip_controls.export_clicked.connect(self._on_export)

        self._player_controls.clip_marker_bar.start_changed.connect(self._clip_range.set_start)
        self._player_controls.clip_marker_bar.end_changed.connect(self._clip_range.set_end)

        self._clip_range.range_changed.connect(self._on_range_changed)

    def _on_open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, 'Open Media File', self._last_dir, MEDIA_FILTERS
        )
        if path:
            self._last_dir = os.path.dirname(path)
            self._settings.setValue('last_open_dir', self._last_dir)
            self._load_file(path)

    def _load_file(self, path: str):
        self._clip_range.clear()
        self._is_previewing = False
        self._player_core.load(path)

    def _on_media_loaded(self, filename: str, duration: int):
        self._stacked.setCurrentIndex(1)
        self.setWindowTitle(f'Media Clip — {filename}')
        self.statusBar().showMessage(f'Loaded: {filename}', 3000)

    def _on_error(self, message: str):
        QMessageBox.warning(self, 'Error', message)

    def _on_set_start(self):
        self._clip_range.set_start(self._player_core.position)

    def _on_set_end(self):
        self._clip_range.set_end(self._player_core.position)

    def _on_clear_clip(self):
        self._clip_range.clear()
        self._stop_preview()

    def _on_range_changed(self):
        self._clip_controls.update_range(
            self._clip_range.start_ms,
            self._clip_range.end_ms,
            self._clip_range.is_valid(),
            self._clip_range.duration(),
        )
        self._player_controls.clip_marker_bar.set_range(
            self._clip_range.start_ms, self._clip_range.end_ms
        )

    def _stop_preview(self):
        if self._is_previewing:
            self._is_previewing = False
            self._clip_controls.set_preview_active(False)

    def _on_preview_clip(self):
        if self._is_previewing:
            self._stop_preview()
            return
        if not self._clip_range.is_valid():
            return
        self._is_previewing = True
        self._clip_controls.set_preview_active(True)
        self._player_core.seek(self._clip_range.start_ms)
        self._player_core.play()

    def _on_position_for_preview(self, position: int):
        if self._is_previewing and self._clip_range.is_valid():
            if position >= self._clip_range.end_ms:
                self._player_core.pause()

    def _on_export(self):
        if not self._clip_range.is_valid():
            QMessageBox.information(self, 'Export', 'Please set a valid clip range first.')
            return

        source = self._player_core.source_path
        if not source:
            QMessageBox.information(self, 'Export', 'Please open a media file first.')
            return

        ext = os.path.splitext(source)[1]
        default_name = os.path.splitext(os.path.basename(source))[0] + '_clip' + ext
        output_path, _ = QFileDialog.getSaveFileName(
            self, 'Export Clip', default_name, MEDIA_FILTERS
        )
        if not output_path:
            return

        self._progress_dialog = QProgressDialog('Exporting...', 'Cancel', 0, 100, self)
        self._progress_dialog.setWindowTitle('Export')
        self._progress_dialog.setMinimumDuration(0)

        self._export_worker = ExportWorker(
            source,
            output_path,
            self._clip_range.start_ms,
            self._clip_range.end_ms,
            parent=self,
        )
        self._export_worker.progress.connect(self._progress_dialog.setValue)
        self._export_worker.finished.connect(self._on_export_finished)
        self._export_worker.error.connect(self._on_export_error)
        self._progress_dialog.canceled.connect(self._export_worker.terminate)
        self._export_worker.start()

    def _on_export_finished(self, output_path: str):
        self._progress_dialog.close()
        QMessageBox.information(self, 'Export Complete', f'Saved to:\n{output_path}')

    def _on_export_error(self, message: str):
        self._progress_dialog.close()
        QMessageBox.warning(self, 'Export Failed', message)
