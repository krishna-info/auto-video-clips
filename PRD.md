# Product Requirements Document (PRD)
## Product: Local Video Clipping Engine

### 1. Overview
A local-first system that converts a single long-form video into multiple short-form, high-retention clips (8–18s) optimized for TikTok/Reels/Shorts. The system uses transcription, keyword/heuristic detection, and automated cutting, with optional human-in-the-loop refinement.

### 2. Goals
- Transform 1 video → 5–10 clips
- Reduce manual editing time by 70%
- Maintain high retention (hook within first 2s)
- Enable repeatable, scalable workflow

### 3. Non-Goals
- Full autonomous "viral guarantee"
- Cloud-based processing (local-first only)
- Complex VFX editing

### 4. Target Users
- Clipping page owners
- Social media managers
- Content creators repurposing long-form videos

### 5. Core Features

#### 5.1 Ingestion
- Accept MP4/MOV files
- Batch folder processing

#### 5.2 Transcription
- Local ASR using Whisper (faster-whisper)
- Timestamped segments

#### 5.3 Moment Detection
- Keyword-based detection (e.g., objections, pricing, authority)
- Heuristics: sudden tone change (proxy via pauses/segment length), short punchy lines
- Configurable keyword list

#### 5.4 Clip Generation
- Auto-cut clips using timestamps
- Duration constraints (8–18s)
- Trim silence at boundaries

#### 5.5 Subtitle Generation
- Generate SRT from transcript
- Highlight keywords (optional tagging)

#### 5.6 Export
- Vertical format (9:16)
- 1080x1920
- H.264 MP4

#### 5.7 Manual Review UI (optional v1.1)
- List candidate clips
- Play/approve/reject
- Adjust start/end

### 6. User Flow
1. User drops video into `/input`
2. Run CLI command
3. System transcribes → detects moments → generates clips
4. Outputs saved to `/outputs/clips/*.mp4` and `/outputs/subtitles/*.srt`
5. User optionally refines in editor (CapCut/Premiere)

### 7. Success Metrics
- Clips per video: ≥ 5
- Avg clip duration: 10–15s
- Time to first output: ≤ video duration × 0.5
- Manual edit time reduced by ≥ 70%

### 8. Constraints
- Must run offline (no required API calls)
- Works on mid-range CPU (GPU optional)
- Handles videos up to 60 minutes

### 9. Risks
- ASR inaccuracies → poor cuts
- Keyword-only detection misses nuance
- Over-cutting or under-cutting

### 10. Future Enhancements
- ML-based moment scoring (emotion, prosody)
- Face/scene detection for better cuts
- Auto caption styling (burn-in)
- A/B hook text generation
- Lightweight desktop UI