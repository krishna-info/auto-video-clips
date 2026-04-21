# Local Video Clipping Engine

This project automates the process of creating short-form vertical clips (9:16) from long-form videos using AI transcription and keyword-based moment detection.

## Prerequisites
- **Python 3.10+** (You are using 3.13)
- **FFmpeg** (Ensure it's in your PATH)
- **Dependencies**: Installed via `pip install -r requirements.txt`

## Usage

### 1. Prepare your input
Place the videos you want to process in the `input/` directory.

### 2. Process a single video
To process a specific file with default settings:
```bash
python main.py process --input input/test_video.mp4
```

### 3. Batch process all videos
To process every video currently in the `input/` folder:
```bash
python main.py process --batch
```

### 4. Selective Face Blurring (Advanced)
If you need to blur specific faces in the clips:
1. **Scan faces** to assign Person IDs:
   ```bash
   python main.py scan-faces input/test_video.mp4
   ```
2. **Review IDs** in `outputs/logs/detected_faces.jpg`.
3. **Run processing** specifying those IDs:
   ```bash
   python main.py process --input input/test_video.mp4 --blur "0,2"
   ```

### 5. Choose Transcription Model
Specify the Whisper model size (`tiny`, `base`, `small`, `medium`, `large`):
```bash
python main.py process --batch --model small
```

## How it works
1. **Transcription**: Uses `faster-whisper` to generate a timestamped transcript (cached in `outputs/transcripts`).
2. **Moment Detection**: Scans the transcript for categories like *objection*, *money*, and *authority* (defined in `config/settings.yaml`).
3. **Face Blurring**: (Optional) Tracks selected faces and applies a dynamic mask blur using FFmpeg `maskedblur`.
4. **Cloning/Cutting**: Uses FFmpeg to cut high-score segments into 8-18 second clips.
5. **Formatting**: Automatically crops the video to 9:16 vertical format (1080x1920).
6. **Subtitles**: Generates matching `.srt` files for every clip.

## Output Locations
- **Clips**: `outputs/clips/`
- **Subtitles**: `outputs/subtitles/`
- **Logs**: `outputs/logs/` (Job details, face summaries, and scores)

## Configuration
You can tune the clip duration, buffers, and keywords in `config/settings.yaml`.
