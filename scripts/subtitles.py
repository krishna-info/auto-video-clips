import os
from datetime import timedelta

class SubtitleGenerator:
    """
    Generates SRT files from transcript segments mapped to a clip window.
    """
    def __init__(self, output_dir="outputs/subtitles"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def format_timestamp(self, seconds):
        """Formats seconds into SRT timestamp format: HH:MM:SS,mmm"""
        td = timedelta(seconds=seconds)
        total_seconds = int(td.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        secs = total_seconds % 60
        millis = int((seconds - int(seconds)) * 1000)
        return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"

    def generate_srt(self, segments, clip_start, clip_end, output_filename):
        """
        Filters segments within [clip_start, clip_end] and adjusts their timing.
        """
        srt_content = []
        counter = 1

        for seg in segments:
            seg_start = seg['start']
            seg_end = seg['end']

            # Check if segment overlaps with the clip window
            if seg_end <= clip_start or seg_start >= clip_end:
                continue

            # Crop segment boundaries to clip boundaries
            relative_start = max(0, seg_start - clip_start)
            relative_end = min(clip_end - clip_start, seg_end - clip_start)

            if relative_start >= relative_end:
                continue

            start_str = self.format_timestamp(relative_start)
            end_str = self.format_timestamp(relative_end)
            text = seg['text'].strip()

            srt_block = f"{counter}\n{start_str} --> {end_str}\n{text}\n"
            srt_content.append(srt_block)
            counter += 1

        output_path = os.path.join(self.output_dir, output_filename)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(srt_content))
        
        return output_path

if __name__ == "__main__":
    # Test generation
    gen = SubtitleGenerator()
    test_segments = [
        {"start": 9.0, "end": 11.5, "text": "Hello world"},
        {"start": 12.0, "end": 15.0, "text": "This is a test segment"},
        {"start": 20.0, "end": 22.0, "text": "Far away segment"}
    ]
    # Clip window 10.0 to 18.0
    path = gen.generate_srt(test_segments, 10.0, 18.0, "test_clip.srt")
    print(f"Subtitles generated: {path}")
    if os.path.exists(path):
        with open(path, "r") as f:
            print(f.read())
