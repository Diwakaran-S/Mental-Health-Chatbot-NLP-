from textblob import TextBlob
from backend.utils.text_preprocessor import TextPreprocessor


class SentimentAnalyzer:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
    
    def analyze(self, text):
        """Analyze sentiment of text"""
        cleaned = self.preprocessor.clean_text(text)
        blob = TextBlob(cleaned)
        
        polarity = blob.sentiment.polarity  # -1 to 1
        subjectivity = blob.sentiment.subjectivity  # 0 to 1
        
        # Determine sentiment category
        if polarity > 0.3:
            sentiment = 'positive'
        elif polarity > 0.05:
            sentiment = 'slightly_positive'
        elif polarity > -0.05:
            sentiment = 'neutral'
        elif polarity > -0.3:
            sentiment = 'slightly_negative'
        else:
            sentiment = 'negative'
        
        # Emotional intensity
        intensity = abs(polarity)
        if intensity > 0.6:
            emotional_intensity = 'high'
        elif intensity > 0.3:
            emotional_intensity = 'moderate'
        else:
            emotional_intensity = 'low'
        
        return {
            'polarity': round(polarity, 4),
            'subjectivity': round(subjectivity, 4),
            'sentiment': sentiment,
            'emotional_intensity': emotional_intensity
        }
    
    def get_emotional_tone(self, text):
        """Get overall emotional tone for context"""
        analysis = self.analyze(text)
        
        if analysis['sentiment'] in ['negative', 'slightly_negative']:
            if analysis['emotional_intensity'] == 'high':
                return 'distressed'
            return 'struggling'
        elif analysis['sentiment'] in ['positive', 'slightly_positive']:
            return 'positive'
        return 'neutral'