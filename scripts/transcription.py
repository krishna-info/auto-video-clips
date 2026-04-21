import os
import json
from faster_whisper import WhisperModel

# Set Hugging Face token if available to avoid rate limits
if not os.environ.get("HF_TOKEN"):
    # If not in env, we can check for a local setting or just let it be.
    # The user provided a token via chat, so we can suggest setting it in the terminal
    # or bake it into a .env file.
    pass

class TranscriptionModule:
    """
    Wraps faster-whisper for local transcription with caching.
    """
    def __init__(self, model_size="base", output_dir="outputs/transcripts"):
        self.model_size = model_size
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        self.model = None

    def transcribe(self, file_path):
        """
        Transcribes a video file. Checks cache first.
        """
        filename = os.path.basename(file_path)
        cache_path = os.path.join(self.output_dir, f"{filename}.json")

        if os.path.exists(cache_path):
            print(f"Loading cached transcript for {filename}")
            with open(cache_path, "r") as f:
                return json.load(f)

        print(f"Transcribing {filename} using model '{self.model_size}'...")
        
        if self.model is None:
            self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")

        segments, info = self.model.transcribe(file_path, beam_size=5)

        segment_list = []
        for segment in segments:
            segment_list.append({
                "start": round(segment.start, 2),
                "end": round(segment.end, 2),
                "text": segment.text.strip()
            })

        with open(cache_path, "w") as f:
            json.dump(segment_list, f, indent=2)

        return segment_list

if __name__ == "__main__":
    # Test script (requires a real video file and faster-whisper installed)
    # Since we can't easily run a 500MB model in this agent context, 
    # we just verify the structure of the module.
    print("Transcription module loaded.")
