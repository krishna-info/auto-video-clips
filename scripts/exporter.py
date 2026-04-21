import json
import os
from datetime import datetime

class Exporter:
    """
    Handles naming conventions and metadata logging for processed jobs.
    """
    def __init__(self, output_base="outputs"):
        self.output_base = output_base
        self.log_dir = os.path.join(output_base, "logs")
        os.makedirs(self.log_dir, exist_ok=True)

    def generate_filename(self, job_id, clip_index, category=None, extension="mp4"):
        """
        Generates consistent filenames: jobid_clip_1_category.mp4
        """
        cat_suffix = f"_{category}" if category else ""
        return f"{job_id}_clip_{clip_index}{cat_suffix}.{extension}"

    def write_run_log(self, job_id, video_name, clips_metadata):
        """
        Saves a JSON log of the entire processing run.
        """
        log_data = {
            "job_id": job_id,
            "video_source": video_name,
            "timestamp": datetime.now().isoformat(),
            "clips": clips_metadata
        }

        log_filename = f"run_{job_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        log_path = os.path.join(self.log_dir, log_filename)

        with open(log_path, "w", encoding="utf-8") as f:
            json.dump(log_data, f, indent=4)
        
        return log_path

if __name__ == "__main__":
    # Test Exporter
    exp = Exporter()
    test_job = "550e8400-e29b-41d4-a716-446655440000"
    
    # Filename test
    print("Filename:", exp.generate_filename(test_job, 1, "objection"))
    
    # Log test
    meta = [
        {"index": 1, "start": 10.0, "end": 18.0, "score": 25, "category": "objection"},
        {"index": 2, "start": 45.5, "end": 60.0, "score": 15, "category": "money"}
    ]
    log_file = exp.write_run_log(test_job, "sales_call.mp4", meta)
    print(f"Log written to: {log_file}")
