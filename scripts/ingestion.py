import os
import uuid
from datetime import datetime

ALLOWED_EXTENSIONS = {'.mp4', '.mov'}

class VideoIngestor:
    """
    Handles scanning and validation of video files in the input directory.
    """
    def __init__(self, input_dir="input"):
        self.input_dir = input_dir
        if not os.path.exists(self.input_dir):
            os.makedirs(self.input_dir)

    def scan_input_dir(self):
        """
        Scans the input directory for valid video files.
        Returns a list of full paths.
        """
        valid_files = []
        for filename in os.listdir(self.input_dir):
            ext = os.path.splitext(filename)[1].lower()
            if ext in ALLOWED_EXTENSIONS:
                valid_files.append(os.path.join(self.input_dir, filename))
        return valid_files

def get_job_id(filename):
    """
    Generates a unique JOB ID for a file.
    Format: YYYYMMDD_HHMMSS_<UUID_SHORT>
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    short_uuid = str(uuid.uuid4())[:8]
    return f"{timestamp}_{short_uuid}"

if __name__ == "__main__":
    # Test scanner
    ingestor = VideoIngestor()
    files = ingestor.scan_input_dir()
    print(f"Found {len(files)} valid files:")
    for f in files:
        print(f" - {f}")
