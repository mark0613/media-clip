# Media Clip

輕量級桌面端多媒體剪輯工具，基於 PyQt6 開發。

## 功能

- 載入主流影音格式（mp4, mov, mkv, avi, mp3, wav, aac, flac, ogg）
- 影像播放與音訊輸出
- 互動式進度條（點擊跳轉、拖動預覽）
- 設定剪輯起點/終點，預覽選定片段
- 透過 FFmpeg 非同步匯出剪輯片段（UI 不凍結）

## 安裝

### 前置需求

- Python 3.13+
- [FFmpeg](https://ffmpeg.org/) 已安裝並加入 PATH

### 安裝依賴

```bash
uv sync
```

## 使用方式

```bash
python main.py
```

1. `File → Open`（或 `Ctrl+O`）載入媒體檔案
2. 使用播放控制列或快捷鍵預覽內容
3. 在想要的時間點按 `Set Start` / `Set End` 設定剪輯範圍
4. 按 `Preview Clip` 預覽選定片段
5. `File → Export`（或 `Ctrl+E`）匯出剪輯結果

## 快捷鍵

| 快捷鍵 | 功能 |
|--------|------|
| `Space` | 播放 / 暫停切換 |
| `→` | 快進 3 秒 |
| `←` | 倒退 3 秒 |
| `Ctrl+O` | 開啟檔案 |
| `Ctrl+E` | 匯出剪輯 |
| `Ctrl+Q` | 離開 |

## 架構

```
app/
├── services/              # 非 UI 邏輯
│   ├── media_player.py    # 封裝 QMediaPlayer
│   ├── clip_range.py      # 剪輯範圍狀態管理
│   └── export_worker.py   # FFmpeg 匯出背景任務
└── ui/                    # 介面元件
    ├── main_window.py     # 主視窗整合
    ├── player_controls.py # 播放控制面板
    └── clip_controls.py   # 剪輯控制面板
```
