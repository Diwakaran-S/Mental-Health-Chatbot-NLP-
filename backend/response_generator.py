import json
import os
import random
from backend.config import Config


class ResponseGenerator:
    def __init__(self):
        self._load_responses()
        self._load_affirmations()
    
    def _load_responses(self):
        """Load response templates with UTF-8 encoding"""
        responses_path = os.path.join(Config.DATA_DIR, 'responses.json')
        with open(responses_path, 'r', encoding='utf-8') as f:
            self.responses = json.load(f)['responses']
    
    def _load_affirmations(self):
        """Load affirmations with UTF-8 encoding"""
        affirmations_path = os.path.join(Config.DATA_DIR, 'affirmations.json')
        with open(affirmations_path, 'r', encoding='utf-8') as f:
            self.affirmations = json.load(f)['affirmations']
    
    def generate(self, intent, confidence, context=None, sentiment=None):
        """Generate appropriate response based on intent and context"""
        if confidence < Config.CONFIDENCE_THRESHOLD:
            intent = 'fallback'
        
        if intent in self.responses:
            response = random.choice(self.responses[intent])
        else:
            response = random.choice(self.responses['fallback'])
        
        response = self._add_context(response, intent, context, sentiment)
        
        return response
    
    def _add_context(self, response, intent, context=None, sentiment=None):
        """Add contextual elements to response"""
        if not context:
            return response
        
        additions = []
        
        if context.get('is_first_message') and intent == 'greeting':
            return response
        
        if context.get('emotional_trend') == 'improving' and intent not in ['crisis', 'greeting', 'goodbye']:
            improvements = [
                "\n\nI've noticed you seem to be feeling a bit better as we talk. That's wonderful progress!",
                "\n\nIt seems like our conversation is helping. I'm glad we're talking!",
            ]
            additions.append(random.choice(improvements))
        
        if context.get('emotional_trend') == 'declining' and intent not in ['crisis', 'greeting', 'goodbye']:
            concern = [
                "\n\nI notice things might be feeling heavier. Please remember, it's okay to seek professional support.",
                "\n\nIf things are feeling overwhelming, please consider reaching out to a counselor. You deserve that support.",
            ]
            additions.append(random.choice(concern))
        
        if intent in ['feeling_sad', 'feeling_anxious', 'self_esteem', 'feeling_lonely', 'feeling_stressed']:
            if random.random() > 0.5:
                affirmation = random.choice(self.affirmations)
                additions.append(f"\n\nAffirmation: {affirmation}")
        
        return response + ''.join(additions)
    
    def get_crisis_response(self):
        """Get crisis-specific response"""
        return random.choice(self.responses['crisis'])
    
    def get_follow_up(self, intent):
        """Generate follow-up questions based on intent"""
        follow_ups = {
            'feeling_sad': [
                "How long have you been feeling this way?",
                "Is there something specific that triggered these feelings?",
                "Would you like to explore some coping strategies together?"
            ],
            'feeling_anxious': [
                "What do you think is causing your anxiety right now?",
                "Would you like to try a breathing exercise together?",
                "Have you experienced anxiety like this before?"
            ],
            'feeling_stressed': [
                "What's the biggest source of stress for you right now?",
                "When was the last time you did something just for yourself?",
                "Would you like some stress management techniques?"
            ],
            'feeling_lonely': [
                "When did you start feeling lonely?",
                "Is there anyone you feel comfortable reaching out to?",
                "What kind of connection do you miss the most?"
            ],
            'self_esteem': [
                "Can you think of something you've accomplished that you're proud of?",
                "Where do you think these negative beliefs about yourself come from?",
                "Would you like to try a self-compassion exercise?"
            ]
        }
        
        if intent in follow_ups:
            return random.choice(follow_ups[intent])
        return None