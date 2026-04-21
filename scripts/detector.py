from rapidfuzz import fuzz, process
import re

class KeywordMatcher:
    """
    Matches segments against configured keyword categories using fuzzy matching.
    """
    def __init__(self, keyword_config):
        self.categories = keyword_config

    def normalize_text(self, text):
        """Basic text normalization: lowercase and remove special characters."""
        text = text.lower()
        return re.sub(r'[^a-z0-9\s]', '', text)

    def find_matches(self, segment_text, threshold=85):
        """
        Scans a segment for any keyword matches across all categories.
        Returns a list of matched categories.
        """
        normalized_segment = self.normalize_text(segment_text)
        matches = []

        for category, keywords in self.categories.items():
            for kw in keywords:
                # Use partial_ratio for finding phrases within segments
                score = fuzz.partial_ratio(kw.lower(), normalized_segment)
                if score >= threshold:
                    matches.append({
                        "category": category,
                        "keyword": kw,
                        "score": score
                    })
                    break # One match per category is enough for detection
        
        return matches

class MomentScorer:
    """
    Ranks segments based on keyword matches and heuristic bonuses.
    """
    def __init__(self, matcher):
        self.matcher = matcher

    def score_segment(self, segment):
        """
        Calculates a score for a single segment.
        Heuristics:
        - Keyword Match: +10 per category
        - Punchy Bonus: +5 if duration < 4s (implies a concise point)
        - Position Weight: Slight decay over time to prioritize variety
        """
        matches = self.matcher.find_matches(segment['text'])
        if not matches:
            return 0, []

        duration = segment['end'] - segment['start']
        
        # Base score from matches
        match_score = len(matches) * 10
        
        # Punchy bonus
        punchy_bonus = 5 if duration < 4.0 else 0
        
        # Position weight (very slight)
        # We don't have total duration here easily, but we can assume early-mid is good.
        # For now, let's keep it simple.
        
        total_score = match_score + punchy_bonus
        return total_score, matches

    def get_top_moments(self, segments, top_n=5):
        """
        Processes all segments and returns the top N scoring moments.
        Each moment includes its score, original segment, and matches.
        """
        scored_moments = []
        for segment in segments:
            score, matches = self.score_segment(segment)
            if score > 0:
                # Add category for easier processing in main loop
                category = matches[0]['category'] if matches else "unknown"
                scored_moments.append({
                    "score": score,
                    "start": segment['start'],
                    "end": segment['end'],
                    "text": segment['text'],
                    "category": category,
                    "matches": matches
                })
        
        # Sort by score descending
        scored_moments.sort(key=lambda x: x['score'], reverse=True)
        
        return scored_moments[:top_n]

def detect_moments(segments, config):
    """
    Top-level orchestration for moment detection.
    """
    matcher = KeywordMatcher(config.get('keywords', {}))
    scorer = MomentScorer(matcher)
    return scorer.get_top_moments(segments)

if __name__ == "__main__":
    # Test matcher
    sample_config = {
        "objection": ["not interested", "busy", "no"],
        "money": ["price", "cost", "bucks"],
        "authority": ["trust me", "the truth is"]
    }
    matcher = KeywordMatcher(sample_config)
    
    test_text = "The truth is, the price is just too high right now."
    results = matcher.find_matches(test_text)
    print(f"Text: '{test_text}'")
    print(f"Matches: {results}")
