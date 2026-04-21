import subprocess
import os

class VideoProcessor:
    """
    Handles video manipulation using FFmpeg.
    """
    def __init__(self, ffmpeg_path="ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def cut_video(self, input_path, output_path, start_time, duration, vertical_format=True):
        """
        Cuts and optionally formats a segment from the video.
        Uses precise seeking and 9:16 vertical cropping.
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input video not found: {input_path}")

        # Filter for 1080x1920 (9:16) vertical format
        filter_str = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"

        command = [
            self.ffmpeg_path,
            "-y",
            "-i", input_path,
            "-ss", str(start_time),
            "-t", str(duration)
        ]

        if vertical_format:
            command += ["-vf", filter_str]

        command += [
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "23",
            "-preset", "veryfast",
            "-c:a", "aac",
            output_path
        ]

        print(f"Executing: {' '.join(command)}")
        
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"FFmpeg Error: {e.stderr}")
            return False

    def apply_face_blur(self, input_path, output_path, blur_data, start_time, duration):
        """
        Applies a dynamic blur to face regions specified in blur_data.
        """
        import cv2
        import numpy as np

        temp_mask = "outputs/logs/temp_mask.mp4"
        cap = cv2.VideoCapture(input_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        cap.release()

        # 1. Generate grayscale mask video
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out_mask = cv2.VideoWriter(temp_mask, fourcc, fps, (width, height), isColor=False)
        
        num_frames = int(duration * fps)
        for f_idx in range(num_frames):
            mask_frame = np.zeros((height, width), dtype=np.uint8)
            if f_idx in blur_data:
                for box in blur_data[f_idx]:
                    x, y, w, h = box
                    # Draw a white ellipse/rectangle for the face
                    cv2.rectangle(mask_frame, (x, y), (x+w, y+h), 255, -1)
            out_mask.write(mask_frame)
        out_mask.release()

        # 2. Use FFmpeg to apply masked blur
        # We use a complex filter: blur the source, then use mask to pick between source and blurred
        filter_complex = (
            f"[0:v]boxblur=20:1[blurred]; "
            f"[blurred][1:v]alphamerge[masked_blur]; "
            f"[0:v][masked_blur]overlay=format=auto"
        )

        command = [
            self.ffmpeg_path, "-y",
            "-ss", str(start_time), "-t", str(duration), "-i", input_path,
            "-i", temp_mask,
            "-filter_complex", filter_complex,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23",
            output_path
        ]

        try:
            subprocess.run(command, check=True, capture_output=True)
            os.remove(temp_mask)
            return True
        except Exception as e:
            print(f"Blur application failed: {str(e)}")
            if os.path.exists(temp_mask): os.remove(temp_mask)
            return False

    def detect_silence(self, input_path, noise_threshold="-30dB", duration="0.5"):
        """
        Uses FFmpeg silencedetect to find silent periods.
        Returns a list of dicts with 'start' and 'end' of silent periods.
        """
        command = [
            self.ffmpeg_path,
            "-i", input_path,
            "-af", f"silencedetect=n={noise_threshold}:d={duration}",
            "-f", "null",
            "-"
        ]
        
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            output = result.stderr
            
            silences = []
            current_silence = {}
            
            import re
            # [silencedetect @ 0x...] silence_start: 1.23
            # [silencedetect @ 0x...] silence_end: 4.56 | silence_duration: 3.33
            
            for line in output.split('\n'):
                if 'silence_start' in line:
                    match = re.search(r'silence_start: ([\d.]+)', line)
                    if match:
                        current_silence['start'] = float(match.group(1))
                elif 'silence_end' in line:
                    match = re.search(r'silence_end: ([\d.]+)', line)
                    if match:
                        current_silence['end'] = float(match.group(1))
                        silences.append(current_silence.copy())
                        current_silence = {}
            
            return silences
        except Exception as e:
            print(f"Silence detection failed: {e}")
            return []

if __name__ == "__main__":
    # Example usage (test)
    processor = VideoProcessor()
    # Actual test would need a real input file
    print("VideoProcessor module loaded.")
    drum_test = False
    if drum_test:
        processor.cut_video("input/test.mp4", "outputs/clips/test_cut.mp4", 10.0, 5.0)
        pass
