from PyQt6.QtCore import QObject, QUrl, pyqtSignal
from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer


class MediaPlayerCore(QObject):
    position_changed = pyqtSignal(int)
    duration_changed = pyqtSignal(int)
    state_changed = pyqtSignal(QMediaPlayer.PlaybackState)
    media_loaded = pyqtSignal(str, int)
    error_occurred = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._player = QMediaPlayer(self)
        self._audio_output = QAudioOutput(self)
        self._player.setAudioOutput(self._audio_output)

        self._source_path: str = ''

        self._player.positionChanged.connect(self._on_position_changed)
        self._player.durationChanged.connect(self._on_duration_changed)
        self._player.playbackStateChanged.connect(self.state_changed)
        self._player.errorOccurred.connect(self._on_error)
        self._player.mediaStatusChanged.connect(self._on_media_status_changed)

    @property
    def player(self) -> QMediaPlayer:
        return self._player

    @property
    def position(self) -> int:
        return self._player.position()

    @property
    def duration(self) -> int:
        return self._player.duration()

    @property
    def is_playing(self) -> bool:
        return self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState

    @property
    def source_path(self) -> str:
        return self._source_path

    def load(self, path: str):
        self._source_path = path
        self._player.setSource(QUrl.fromLocalFile(path))

    def play(self):
        self._player.play()

    def pause(self):
        self._player.pause()

    def toggle_playback(self):
        if self.is_playing:
            self.pause()
        else:
            self.play()

    def seek(self, position_ms: int):
        self._player.setPosition(max(0, min(position_ms, self.duration)))

    def skip(self, delta_ms: int):
        self.seek(self.position + delta_ms)

    def set_video_output(self, video_widget):
        self._player.setVideoOutput(video_widget)

    def _on_position_changed(self, position: int):
        self.position_changed.emit(position)

    def _on_duration_changed(self, duration: int):
        self.duration_changed.emit(duration)

    def _on_media_status_changed(self, status: QMediaPlayer.MediaStatus):
        if status == QMediaPlayer.MediaStatus.LoadedMedia:
            filename = self._source_path.rsplit('/', 1)[-1].rsplit('\\', 1)[-1]
            self.media_loaded.emit(filename, self.duration)

    def _on_error(self, error: QMediaPlayer.Error, message: str):
        if error != QMediaPlayer.Error.NoError:
            self.error_occurred.emit(message)
