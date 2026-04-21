# Design Document

## 1. System Architecture

### High-Level Pipeline
[Input Video]
↓
[Transcription — Whisper]
↓
[Segment Parsing]
↓
[Moment Detection Engine]
↓
[Clip Generator — FFmpeg]
↓
[Selective Face Blurring (Optional)]
↓
[Subtitle Generator]
↓
[Outputs]

---

## 2. Module Breakdown

### 2.1 Ingestion Module
- Reads files from `/input`
- Validates format (mp4, mov)
- Generates job ID per file

---

### 2.2 Transcription Module
Uses `faster-whisper`. Output format per segment:

```json
[
  { "start": 2.3, "end": 4.1, "text": "I'm not interested" }
]
```

---

### 2.3 Moment Detection Engine

**Inputs:** Transcript segments

**Logic:**
1. Normalize text (lowercase)
2. Match keywords:
   - `objection`: ["not interested", "no", "busy"]
   - `money`: ["$", "cost", "price", "bucks"]
   - `authority`: ["you have to", "this is why"]
3. Score segments:
score = keyword_match + short_length_bonus + position_weight
4. Expand window:
   - `start = segment.start - 1.5s`
   - `end = segment.end + 4–8s`
5. Clamp duration to 8–18s

**Output:**
```json
[
  { "start": 18.0, "end": 27.0, "type": "objection" }
]
```

---

### 2.4 Clip Generator

Uses FFmpeg:
```bash
ffmpeg -i input.mp4 -ss {start} -to {end} \
  -vf "scale=1080:1920" \
  -c:v libx264 -c:a aac output.mp4
```

Enhancements:
- Optional crop/center
- Optional silence trim at boundaries

---

### 2.5 Subtitle Generator
- Convert segments within clip window → SRT
- Adjust timestamps relative to clip start

Example SRT output:
100:00:00,000 --> 00:00:02,000
I'm not interested

---

### 2.6 Config System

`config/config.yaml`:
```yaml
clip:
  min_duration: 8
  max_duration: 18
  pre_buffer: 1.5
  post_buffer: 6

keywords:
  objection: ["not interested", "busy", "no"]
  money: ["$", "price", "bucks"]
  authority: ["you have to", "this is why"]
```

---

## 3. CLI Design

```bash
python main.py process --input input/video.mp4
```

Options:
| Flag | Description |
|------|-------------|
| `--batch` | Process all files in `/input` |
| `--model` | `base`, `small`, or `medium` |
| `--max-clips` | Max clips to generate (default: 8) |

---

## 4. Data Flow

1. Load video from `/input`
2. Transcribe → save JSON transcript
3. Detect segments → generate candidate clip list
4. Generate clips → MP4 files in `/outputs/clips/`
5. Generate SRT per clip → `/outputs/subtitles/`
6. Save run log → `/outputs/logs/`

---

## 5. Error Handling

| Error | Behavior |
|-------|----------|
| Missing FFmpeg | Exit with descriptive message |
| ASR failure | Retry once, then fallback/skip |
| No clips found | Output warning, no crash |

---

## 6. Performance Considerations
- Use smaller Whisper model (base/small) for speed on CPU
- Parallel clip generation via Python threading
- Cache transcripts to skip re-transcription on re-runs

---

## 7. Security
- Local-only processing — no data leaves the machine
- No external API calls required
- Safe file path handling to prevent traversal issues

---

## 8. Future Improvements
- Emotion/prosody detection for better moment scoring
- Auto caption burn-in with custom styling
- Clip ranking by predicted retention score
- Multi-speaker identification for split-screen layouts

---

## 9. Example Output Structure
outputs/
├── clips/
│   ├── clip_1_objection.mp4
│   └── clip_2_money.mp4
├── subtitles/
│   ├── clip_1.srt
│   └── clip_2.srt
└── logs/
└── run_001.json

