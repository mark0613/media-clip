import re
import subprocess

from PyQt6.QtCore import QThread, pyqtSignal


class ExportWorker(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    _TIME_PATTERN = re.compile(r'time=(\d+):(\d+):(\d+)\.(\d+)')

    def __init__(self, input_path: str, output_path: str, start_ms: int, end_ms: int, parent=None):
        super().__init__(parent)
        self._input_path = input_path
        self._output_path = output_path
        self._start_ms = start_ms
        self._end_ms = end_ms

    @staticmethod
    def _ms_to_timestamp(ms: int) -> str:
        s, ms_rem = divmod(ms, 1000)
        m, s = divmod(s, 60)
        h, m = divmod(m, 60)
        return f'{h:02d}:{m:02d}:{s:02d}.{ms_rem:03d}'

    def run(self):
        duration_ms = self._end_ms - self._start_ms
        start_ts = self._ms_to_timestamp(self._start_ms)
        end_ts = self._ms_to_timestamp(self._end_ms)

        cmd = [
            'ffmpeg',
            '-y',
            '-ss',
            start_ts,
            '-to',
            end_ts,
            '-i',
            self._input_path,
            '-c',
            'copy',
            '-avoid_negative_ts',
            'make_zero',
            self._output_path,
        ]

        try:
            process = subprocess.Popen(
                cmd,
                stderr=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                universal_newlines=True,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )

            for line in process.stderr:
                match = self._TIME_PATTERN.search(line)
                if match:
                    h, m, s, cs = (int(x) for x in match.groups())
                    current_ms = ((h * 3600 + m * 60 + s) * 1000) + (cs * 10)
                    elapsed = current_ms - self._start_ms
                    percent = min(int(elapsed * 100 / duration_ms), 100) if duration_ms > 0 else 0
                    self.progress.emit(percent)

            process.wait()

            if process.returncode == 0:
                self.progress.emit(100)
                self.finished.emit(self._output_path)
            else:
                self.error.emit(f'FFmpeg exited with code {process.returncode}')

        except FileNotFoundError:
            self.error.emit('FFmpeg not found. Please install FFmpeg and add it to PATH.')
        except Exception as e:
            self.error.emit(str(e))
