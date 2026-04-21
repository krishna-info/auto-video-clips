# Tech Stack

## 1. Core Language
- Python 3.10+

## 2. Video Processing
- **FFmpeg** (CLI)
  - Cutting, resizing, encoding
  - Silence detection

## 3. Transcription (ASR)
- **faster-whisper**
  - Model: base / small (CPU), medium (GPU optional)

## 4. NLP / Processing
- Python standard libs (`re`, `json`)
- Optional:
  - `spaCy` — advanced parsing
  - `rapidfuzz` — fuzzy keyword matching

## 5. Computer Vision (Advanced)
- **MediaPipe** / **OpenCV**
  - Face detection and tracking
  - Blur masking

## 6. Scene / Silence Detection
- `PySceneDetect` (optional)
- FFmpeg `silencedetect`

## 6. Subtitle Handling
- `pysrt` or custom SRT writer

## 7. CLI Interface
- `argparse` / `Typer`

## 8. Storage Structure
project/
├── input/
├── outputs/
│   ├── clips/
│   ├── subtitles/
│   └── logs/
├── config/
└── scripts/
## 9. Optional UI (v1.1)
- **Electron / Tauri** — full desktop app
- **Streamlit** — quick internal review UI

## 10. Post-processing Editors
- CapCut Desktop
- DaVinci Resolve
- Adobe Premiere Pro

## 11. Hardware Requirements
- CPU: 4+ cores recommended
- RAM: 8 GB+
- GPU: optional (speeds up Whisper)

## 12. OS Support
- macOS
- Linux
- Windows (via WSL or native FFmpeg)

## 13. Python Dependencies
```bash
pip install faster-whisper typer pysrt rapidfuzz mediapipe opencv-python
```

## 14. External Tools
- **FFmpeg** — required, installed separately