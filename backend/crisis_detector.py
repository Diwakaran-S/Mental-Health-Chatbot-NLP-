import json
import os
import re
from backend.config import Config
from backend.utils.text_preprocessor import TextPreprocessor


class CrisisDetector:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self._load_crisis_keywords()
    
    def _load_crisis_keywords(self):
        """Load crisis keywords from file"""
        crisis_path = os.path.join(Config.DATA_DIR, 'crisis_keywords.json')
        with open(crisis_path, 'r', encoding='utf-8') as f:
            self.crisis_data = json.load(f)
    
    def detect(self, text):
        """Detect crisis indicators in text"""
        cleaned = self.preprocessor.clean_text(text)
        
        result = {
            'is_crisis': False,
            'risk_level': 'none',
            'matched_keywords': [],
            'category': None
        }
        
        # Check high risk keywords
        for keyword in self.crisis_data.get('high_risk', []):
            if keyword in cleaned:
                result['is_crisis'] = True
                result['risk_level'] = 'high'
                result['matched_keywords'].append(keyword)
                result['category'] = 'suicidal_ideation'
        
        # Check self-harm keywords
        if not result['is_crisis']:
            for keyword in self.crisis_data.get('self_harm', []):
                if keyword in cleaned:
                    result['is_crisis'] = True
                    result['risk_level'] = 'high'
                    result['matched_keywords'].append(keyword)
                    result['category'] = 'self_harm'
        
        # Check medium risk keywords
        if not result['is_crisis']:
            medium_matches = []
            for keyword in self.crisis_data.get('medium_risk', []):
                if keyword in cleaned:
                    medium_matches.append(keyword)
            
            if len(medium_matches) >= 2:
                result['is_crisis'] = True
                result['risk_level'] = 'medium'
                result['matched_keywords'] = medium_matches
                result['category'] = 'distress'
            elif len(medium_matches) == 1:
                result['risk_level'] = 'low'
                result['matched_keywords'] = medium_matches
        
        # Additional pattern detection
        danger_patterns = [
            r'\b(want|plan|going)\s+(to\s+)?(die|kill|end|hurt)\b',
            r'\b(no\s+)?(reason|point|purpose)\s+(to\s+)?(live|living|life|exist)\b',
            r'\b(better\s+off)\s+(dead|gone|without\s+me)\b',
            r'\b(can\s*not|cant|cannot)\s+(go\s+on|take\s+it|handle|bear)\s*(anymore|any\s+more)?\b',
        ]
        
        for pattern in danger_patterns:
            if re.search(pattern, cleaned):
                result['is_crisis'] = True
                result['risk_level'] = 'high'
                if 'pattern_match' not in result['matched_keywords']:
                    result['matched_keywords'].append('pattern_match')
                result['category'] = result.get('category') or 'crisis_pattern'
        
        return result