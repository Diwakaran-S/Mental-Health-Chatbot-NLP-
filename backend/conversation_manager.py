from datetime import datetime
from collections import defaultdict


class ConversationManager:
    def __init__(self):
        self.conversations = defaultdict(lambda: {
            'history': [],
            'emotional_state': [],
            'topics_discussed': set(),
            'session_start': datetime.now().isoformat(),
            'message_count': 0,
            'crisis_flags': 0,
            'user_name': None
        })
    
    def add_message(self, session_id, role, message, intent=None, sentiment=None):
        """Add message to conversation history"""
        entry = {
            'role': role,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'intent': intent,
            'sentiment': sentiment
        }
        
        self.conversations[session_id]['history'].append(entry)
        self.conversations[session_id]['message_count'] += 1
        
        if intent:
            self.conversations[session_id]['topics_discussed'].add(intent)
        
        if sentiment:
            self.conversations[session_id]['emotional_state'].append(sentiment)
        
        # Limit history size
        if len(self.conversations[session_id]['history']) > 50:
            self.conversations[session_id]['history'] = \
                self.conversations[session_id]['history'][-50:]
    
    def get_history(self, session_id, last_n=10):
        """Get recent conversation history"""
        return self.conversations[session_id]['history'][-last_n:]
    
    def get_emotional_trend(self, session_id):
        """Analyze emotional trend over conversation"""
        states = self.conversations[session_id]['emotional_state']
        if not states:
            return 'unknown'
        
        recent = states[-5:]
        polarities = [s.get('polarity', 0) for s in recent if isinstance(s, dict)]
        
        if not polarities:
            return 'unknown'
        
        avg_polarity = sum(polarities) / len(polarities)
        
        if len(polarities) >= 3:
            trend = polarities[-1] - polarities[0]
            if trend > 0.2:
                return 'improving'
            elif trend < -0.2:
                return 'declining'
        
        if avg_polarity > 0.1:
            return 'positive'
        elif avg_polarity < -0.1:
            return 'negative'
        return 'neutral'
    
    def get_context(self, session_id):
        """Get conversation context for response generation"""
        conv = self.conversations[session_id]
        
        return {
            'message_count': conv['message_count'],
            'topics_discussed': list(conv['topics_discussed']),
            'emotional_trend': self.get_emotional_trend(session_id),
            'crisis_flags': conv['crisis_flags'],
            'is_first_message': conv['message_count'] <= 1,
            'recent_intents': [
                h.get('intent') for h in conv['history'][-5:]
                if h.get('role') == 'user' and h.get('intent')
            ]
        }
    
    def flag_crisis(self, session_id):
        """Flag a crisis event"""
        self.conversations[session_id]['crisis_flags'] += 1
    
    def clear_session(self, session_id):
        """Clear a session"""
        if session_id in self.conversations:
            del self.conversations[session_id]