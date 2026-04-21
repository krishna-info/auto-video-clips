import json
import os

class WhisperParser:
    """
    Handles loading and normalizing transcript segments.
    """
    def parse_segments(self, segments):
        """
        Standardizes segments.
        [{'start': float, 'end': float, 'text': str}]
        """
        cleaned = []
        for s in segments:
            if 'start' in s and 'end' in s and 'text' in s:
                cleaned.append({
                    "start": float(s['start']),
                    "end": float(s['end']),
                    "text": str(s['text']).strip()
                })
        return cleaned

if __name__ == "__main__":
    # Example usage
    example_segments = [
        {"start": 0.0, "end": 1.5, "text": " Hello world "},
        {"start": 1.5, "end": 2.0, "text": "This is a test."}
    ]
    parser = WhisperParser()
    print("Standardized:", parser.parse_segments(example_segments))
