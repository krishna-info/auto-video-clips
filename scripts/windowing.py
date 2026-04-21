class ClipWindower:
    """
    Expands a high-value segment into a full clip window based on buffers.
    """
    def __init__(self, config):
        clip_cfg = config.get('clip', {})
        self.min_duration = clip_cfg.get('min_duration', 8)
        self.max_duration = clip_cfg.get('max_duration', 18)
        self.pre_buffer = clip_cfg.get('pre_buffer', 1.5)
        self.post_buffer = clip_cfg.get('post_buffer', 6)

    def calculate_window(self, segment_start, segment_end, total_media_duration=None):
        """
        Applies buffers and clamps to min/max constraints.
        """
        # Initial expansion
        win_start = segment_start - self.pre_buffer
        win_end = segment_end + self.post_buffer

        # Ensure non-negative start
        if win_start < 0:
            # Shift window forward if it goes before 0
            diff = abs(win_start)
            win_start = 0
            win_end += diff

        # Check current duration
        duration = win_end - win_start

        # Clamp to Min Duration
        if duration < self.min_duration:
            # Add to the end primarily (post-buffer expansion)
            win_end = win_start + self.min_duration
        
        # Clamp to Max Duration
        if duration > self.max_duration:
            # Trim from the end primarly
            win_end = win_start + self.max_duration

        # Final check against media boundary if provided
        if total_media_duration is not None:
            if win_end > total_media_duration:
                # Shift back
                diff = win_end - total_media_duration
                win_end = total_media_duration
                win_start = max(0, win_start - diff)

        return {
            "start": round(win_start, 2),
            "end": round(win_end, 2),
            "duration": round(win_end - win_start, 2)
        }

if __name__ == "__main__":
    # Test windowing
    cfg = {
        "clip": {
            "min_duration": 8,
            "max_duration": 18,
            "pre_buffer": 1.5,
            "post_buffer": 6
        }
    }
    windower = ClipWindower(cfg)
    
    # Test case 1: Segment 10.0 to 12.0 (2s)
    # Expected: start=8.5, end=18.0 (post expanded to match min_duration 8s)
    # Actually: 10-1.5=8.5, 12+6=18.0. Total 9.5s. Fits nicely.
    print("Test 1 (10-12s):", windower.calculate_window(10.0, 12.0))
    
    # Test case 2: Segment 1.0 to 2.0
    # Expected start=0, end=8 (min duration)
    print("Test 2 (1-2s):", windower.calculate_window(1.0, 2.0))
