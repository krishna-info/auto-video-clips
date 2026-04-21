# Implementation Plan - Local Video Clipping Engine

## 1. Overview
A local-first system that converts a single long-form video into multiple short-form, high-retention clips (8–18s) optimized for TikTok/Reels/Shorts. The system uses transcription via Whisper, keyword/heuristic-based moment detection, and automated cutting via FFmpeg.

### Key Goals
- Transform 1 video → 5–10 high-retention clips.
- 70% reduction in manual editing time.
- 100% local processing (privacy & no API costs).

### Key Constraints
- **Format:** 9:16 vertical (1080x1920).
- **Duration:** 8–18s per clip.
- **Tech:** Python 3.10+, FFmpeg, `faster-whisper`.

---

## 2. Architecture Breakdown

### Core Modules
1.  **Ingestion Module:** Handles input file validation and job management.
2.  **Transcription Module:** Wraps `faster-whisper` for local ASR; includes caching.
3.  **Moment Detection Engine:** Heuristic-based logic to identify "high-value" segments based on keywords and segment properties.
4.  **Clip Generator (FFmpeg Wrapper):** Executes the physical cutting, resizing, and encoding.
5.  **Subtitle Generator:** Produces SRT files mapped to the specific clip timestamps.
6.  **CLI Interface:** User entry point for processing single files or batches.

### Data Flow
`Input Video` -> `Transcription (JSON)` -> `Detection (Segments)` -> `FFmpeg (MP4)` + `SRT (Subtitles)`

---

## 3. Task Decomposition

### Phase 1: Foundation & Setup
- **Task 1.1: Project Scaffolding**
  - Create directory structure: `/input`, `/outputs/clips`, `/outputs/subtitles`, `/outputs/logs`, `/config`.
  - Initialize `requirements.txt` with `faster-whisper`, `typer`, `pysrt`, `rapidfuzz`, `pyyaml`.
- **Task 1.2: Configuration System**
  - Implement a YAML config loader for clip durations, buffers, and keywords.
- **Task 1.3: Environment Validation**
  - Create a utility to check for FFmpeg availability and Python version compatibility.

### Phase 2: Transcription & Ingestion
- **Task 2.1: File Ingestion**
  - Implement a scanner for `/input` that validates MP4/MOV files and assigns unique Job IDs.
- **Task 2.2: Whisper Integration**
  - Implement the `TranscriptionModule` using `faster-whisper`.
  - Save raw transcriptions to a cache folder to prevent redundant processing.
- **Task 2.3: Segment Parser**
  - Extract start/end/text from Whisper output into a standardized internal JSON format.

### Phase 3: Moment Detection Logic
- **Task 3.1: Keyword Matcher**
  - Implement normalized text comparison against the keyword categories (objection, money, authority).
- **Task 3.2: Scoring Heuristics**
  - Implement scoring: `keyword_match` + `short_length_bonus` (punchy lines) + `position_weight`.
- **Task 3.3: Clip Windowing**
  - Logic to expand detected segments: `start = segment.start - 1.5s`, `end = segment.end + 6s`.
  - Clamp duration to the 8–18s range defined in PRD.

### Phase 4: Video Processing (FFmpeg)
- **Task 4.1: Cutting Utility**
  - Implement the FFmpeg command for precise seeking (`-ss` before `-i`) and duration cutting.
- **Task 4.2: Visual Formatting**
  - Add FFmpeg filters for 1080x1920 scaling (`force_original_aspect_ratio=increase,crop=1080:1920`).
- **Task 4.3: Silence Trimming**
  - Integrate silence detection to refine clip boundaries.

### Phase 5: Subtitles & Export
- **Task 5.1: SRT Generation**
  - Map transcript segments to the new clip-relative timeline.
  - Implement `SubtitleGenerator` to write valid `.srt` files.
- **Task 5.2: Output Organization**
  - Ensure clips and SRTs are named consistently (e.g., `clip_1_objection.mp4`).
  - Implement run-log generation in JSON format.

### Phase 6: CLI & Batch Processing
- **Task 6.1: Typer CLI Implementation**
  - Create `main.py` with `process` command supporting `--input`, `--batch`, and `--model`.
- **Task 6.2: Error Handling & Robustness**
  - Handle ASR failures, file locks, and missing disk space gracefully.

### Phase 7: Selective Face Blurring (Advanced)
- **Task 7.1: Face Profile Extraction**
  - Implement a module (`scripts/face_engine.py`) to scan unique individuals in the input video.
  - Detect both frontal and side (profile) faces using `haarcascade_profileface.xml` (including flipped frames).
  - Use Non-Maximum Suppression (NMS) to merge overlapping bounding boxes.
  - Save a summary image (`outputs/logs/detected_faces.jpg`) for user selection.
- **Task 7.2: Person Selection Logic**
  - Implement interactive selection (CLI prompt) or config-based assignment of IDs to blur.
- **Task 7.3: Tracking & Temporal Smoothing**
  - Use MediaPipe/OpenCV to track selected faces (frontal and side profiles) throughout detected clip segments.
  - Apply temporal smoothing to prevent "flickering" of the blur mask.
- **Task 7.4: Dynamic Blur FFmpeg Filter**
  - Integrate a complex filtergraph in `processor.py` to apply the blur mask dynamically.

---

## 4. Dependencies & Execution Order

1.  **Sequential:** Phase 1 -> Phase 2 -> Phase 3 -> Phase 4/5. 
2.  **Parallelizable:** 
    - Task 4.2 (Formatting) and Task 5.1 (SRT Gen) can be developed simultaneously once the detection metadata is defined.
    - CLI development (Task 6.1) can start as soon as the core processing functions are prototyped.

---

## 5. Risks & Complexity Notes

- **ASR Accuracy:** Local models (Base/Small) may miss keywords in noisy audio. 
  - *Precaution:* Use `rapidfuzz` for fuzzy keyword matching.
- **Jump Cuts:** Simple windowing might cut mid-sentence.
  - *Precaution:* Align boundaries with Whisper segment timestamps.
- **FFmpeg Complexity:** 9:16 cropping on 16:9 input requires intelligent centering.
  - *Precaution:* Default to center-crop; consider future face-detection enhancement.
- **Face Blurring Latency:** Tracking and masking add significant overhead.
  - *Precaution:* Implement GPU acceleration if available; pre-compute masks during moment detection.
- **Tracking Drift:** Faces may be lost behind objects or when turning away.
  - *Precaution:* Use robust re-identification (ReID) logic or prompt user for re-selection.
