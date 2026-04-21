import typer
import os
import hashlib
from dotenv import load_dotenv
from config.config_loader import load_config
from scripts.ingestion import VideoIngestor
from scripts.transcription import TranscriptionModule
from scripts.parser import WhisperParser
from scripts.detector import MomentScorer, detect_moments
from scripts.windowing import ClipWindower
from scripts.processor import VideoProcessor
from scripts.subtitles import SubtitleGenerator
from scripts.exporter import Exporter
from scripts.env_check import validate_environment
from scripts.face_engine import FaceEngine

app = typer.Typer(help="Local Video Clipping Engine - 1 Video to 10 Clips")

@app.command()
def process(
    input_file: str = typer.Option(None, "--input", "-i", help="Path to a single video file"),
    batch: bool = typer.Option(False, "--batch", "-b", help="Process all videos in the input directory"),
    model: str = typer.Option("base", "--model", "-m", help="Whisper model to use (tiny, base, small, medium, large)"),
    blur_ids: str = typer.Option(None, "--blur", help="Comma-separated list of Person IDs to blur (e.g., '0,2')")
):
    """
    Main pipeline to process video(s) and generate vertical clips.
    """
    if os.path.exists(".env"):
        load_dotenv()
    
    if not validate_environment():
        typer.echo("Environment not ready. Please resolve issues above.")
        raise typer.Exit(code=1)

    config = load_config()
    
    # Initialize modules
    ingestor = VideoIngestor()
    transcriber = TranscriptionModule(model_size=model)
    parser = WhisperParser()
    windower = ClipWindower(config)
    processor = VideoProcessor()
    sub_gen = SubtitleGenerator()
    exporter = Exporter()

    # Determine files to process
    files_to_process = []
    if input_file:
        if os.path.exists(input_file):
            files_to_process.append(input_file)
        else:
            typer.echo(f"Error: File {input_file} not found.")
            raise typer.Exit(code=1)
    elif batch:
        files_to_process = ingestor.scan_input_dir()
    else:
        typer.echo("Please specify --input or --batch.")
        raise typer.Exit()

    if not files_to_process:
        typer.echo("No valid video files found to process.")
        return

    for file_path in files_to_process:
        job_id = hashlib.md5(file_path.encode('utf-8')).hexdigest()[:8]
        typer.echo(f"\n[Job {job_id}] Processing: {os.path.basename(file_path)}")

        try:
            # 1. Transcription
            typer.echo("-> Transcribing (Whisper)...")
            raw_segments = transcriber.transcribe(file_path)
            
            # 2. Parsing
            segments = parser.parse_segments(raw_segments)
            
            # 3. Detection
            typer.echo("-> Detecting high-value segments...")
            candidates = detect_moments(segments, config)
            
            if not candidates:
                typer.echo("-> No viral moments detected. Skipping.")
                continue

            # 4. Processing Clips
            clips_meta = []
            for idx, candidate in enumerate(candidates, 1):
                # Windowing
                window = windower.calculate_window(candidate['start'], candidate['end'])
                
                # Naming
                category = candidate['category']
                clip_filename = exporter.generate_filename(job_id, idx, category, "mp4")
                srt_filename = exporter.generate_filename(job_id, idx, category, "srt")
                
                clip_path = os.path.join("outputs", "clips", clip_filename)
                srt_path = os.path.join("outputs", "subtitles", srt_filename)
                
                if os.path.exists(clip_path) and os.path.exists(srt_path) and os.path.getsize(clip_path) > 0:
                    typer.echo(f"  -> Resuming: Skipping Clip {idx} [{category}] (Already exists)...")
                    clips_meta.append({
                        "index": idx,
                        "filename": clip_filename,
                        "start": window['start'],
                        "end": window['end'],
                        "duration": window['duration'],
                        "category": category,
                        "score": candidate['score']
                    })
                    continue
                
                typer.echo(f"  -> Generating Clip {idx} [{category}] ({window['duration']}s)...")
                
                # FFmpeg (with selective blurring if IDs provided)
                if blur_ids and os.path.exists("outputs/logs/detected_faces.jpg"):
                    engine = FaceEngine()
                    # Re-extract profiles for re-identification (or load if cached)
                    profiles = engine.extract_face_profiles(file_path, "outputs/logs/temp_scan.jpg")
                    target_list = [int(x.strip()) for x in blur_ids.split(',')]
                    
                    typer.echo(f"  -> Tracking faces for IDs: {target_list}...")
                    blur_data = engine.track_faces(file_path, window['start'], window['duration'], target_list, profiles)
                    success = processor.apply_face_blur(file_path, clip_path, blur_data, window['start'], window['duration'])
                else:
                    success = processor.cut_video(
                        file_path, 
                        clip_path, 
                        window['start'], 
                        window['duration'],
                        vertical_format=True
                    )
                
                if success:
                    # Subtitles
                    sub_gen.generate_srt(segments, window['start'], window['end'], srt_filename)
                    
                    clips_meta.append({
                        "index": idx,
                        "filename": clip_filename,
                        "start": window['start'],
                        "end": window['end'],
                        "duration": window['duration'],
                        "category": category,
                        "score": candidate['score']
                    })

            # 5. Export Log
            log_path = exporter.write_run_log(job_id, os.path.basename(file_path), clips_meta)
            typer.echo(f"[Job {job_id}] Completed. Log: {log_path}")

        except Exception as e:
            typer.echo(f"Error processing {file_path}: {str(e)}")

@app.command()
def scan_faces(
    input_file: str = typer.Argument(..., help="Path to the video file to scan"),
    output: str = typer.Option("outputs/logs/detected_faces.jpg", "--output", "-o", help="Path to save the face summary image")
):
    """
    Scans a video for unique faces and generates a summary image for ID selection.
    """
    if not os.path.exists(input_file):
        typer.echo(f"Error: File {input_file} not found.")
        raise typer.Exit(code=1)

    engine = FaceEngine()
    try:
        engine.extract_face_profiles(input_file, output)
    except Exception as e:
        typer.echo(f"Error scanning faces: {str(e)}")

if __name__ == "__main__":
    app()
