from backend.intent_classifier import IntentClassifier
from backend.sentiment_analyzer import SentimentAnalyzer
from backend.crisis_detector import CrisisDetector
from backend.conversation_manager import ConversationManager
from backend.response_generator import ResponseGenerator
from backend.utils.text_preprocessor import TextPreprocessor
from backend.utils.logger import setup_logger
from backend.utils.validators import InputValidator
from backend.config import Config


class ChatbotEngine:
    def __init__(self):
        self.logger = setup_logger()
        self.logger.info("Initializing Mental Health Chatbot Engine...")
        
        self.preprocessor = TextPreprocessor()
        self.intent_classifier = IntentClassifier()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.crisis_detector = CrisisDetector()
        self.conversation_manager = ConversationManager()
        self.response_generator = ResponseGenerator()
        self.validator = InputValidator()
        
        # Ensure model is trained
        if not self.intent_classifier.is_trained:
            self.logger.info("Training intent classifier...")
            self.intent_classifier.train()
        
        self.logger.info("Chatbot Engine initialized successfully!")
    
    def process_message(self, session_id, message):
        """Process a user message and return response"""
        # Validate input
        is_valid, validated_msg = self.validator.validate_message(message)
        if not is_valid:
            return {
                'response': validated_msg,
                'intent': None,
                'confidence': 0,
                'sentiment': None,
                'is_crisis': False,
                'error': True
            }
        
        message = validated_msg
        
        # Sanitize
        sanitized = self.validator.sanitize_input(message)
        
        self.logger.info(f"Session {session_id}: Processing message")
        
        # Step 1: Crisis Detection (HIGHEST PRIORITY)
        crisis_result = self.crisis_detector.detect(message)
        
        if crisis_result['is_crisis']:
            self.logger.warning(f"Session {session_id}: CRISIS DETECTED - {crisis_result['risk_level']}")
            self.conversation_manager.flag_crisis(session_id)
            
            response = self.response_generator.get_crisis_response()
            
            # Store in history
            self.conversation_manager.add_message(
                session_id, 'user', sanitized,
                intent='crisis',
                sentiment={'polarity': -1.0, 'sentiment': 'crisis'}
            )
            self.conversation_manager.add_message(
                session_id, 'bot', response, intent='crisis'
            )
            
            return {
                'response': response,
                'intent': 'crisis',
                'confidence': 1.0,
                'sentiment': 'crisis',
                'is_crisis': True,
                'risk_level': crisis_result['risk_level'],
                'emergency_contacts': Config.EMERGENCY_CONTACTS
            }
        
        # Step 2: Sentiment Analysis
        sentiment = self.sentiment_analyzer.analyze(message)
        emotional_tone = self.sentiment_analyzer.get_emotional_tone(message)
        
        # Step 3: Intent Classification
        predictions = self.intent_classifier.predict(message)
        top_prediction = predictions[0]
        intent = top_prediction['intent']
        confidence = top_prediction['confidence']
        
        self.logger.info(
            f"Session {session_id}: Intent={intent}, "
            f"Confidence={confidence:.4f}, Sentiment={sentiment['sentiment']}"
        )
        
        # Step 4: Context Analysis
        context = self.conversation_manager.get_context(session_id)
        
        # Step 5: Adjust intent based on context if needed
        intent, confidence = self._contextual_adjustment(
            intent, confidence, sentiment, context, message
        )
        
        # Step 6: Generate Response
        response = self.response_generator.generate(
            intent, confidence, context, sentiment
        )
        
        # Step 7: Add follow-up if appropriate
        follow_up = self.response_generator.get_follow_up(intent)
        if follow_up and confidence > 0.5 and context.get('message_count', 0) > 1:
            response += f"\n\n{follow_up}"
        
        # Step 8: Store conversation
        self.conversation_manager.add_message(
            session_id, 'user', sanitized,
            intent=intent, sentiment=sentiment
        )
        self.conversation_manager.add_message(
            session_id, 'bot', response, intent=intent
        )
        
        return {
            'response': response,
            'intent': intent,
            'confidence': round(confidence, 4),
            'sentiment': sentiment,
            'is_crisis': False,
            'all_predictions': predictions[:3],
            'emotional_tone': emotional_tone,
            'emotional_trend': context.get('emotional_trend', 'unknown')
        }
    
    def _contextual_adjustment(self, intent, confidence, sentiment, context, message):
        """Adjust intent based on conversation context"""
        # If sentiment is very negative but intent is generic, lean toward emotional support
        if sentiment['sentiment'] == 'negative' and sentiment['emotional_intensity'] == 'high':
            if intent in ['greeting', 'about_bot', 'fallback'] and confidence < 0.6:
                intent = 'feeling_sad'
                confidence = max(confidence, 0.5)
        
        # If user has been discussing crisis-related topics
        if context.get('crisis_flags', 0) > 0:
            if intent in ['feeling_sad', 'self_esteem', 'feeling_lonely']:
                # Be extra careful with responses
                pass
        
        # If same intent repeated, ensure varied response
        recent_intents = context.get('recent_intents', [])
        if len(recent_intents) >= 3 and all(i == intent for i in recent_intents[-3:]):
            if intent not in ['crisis', 'goodbye']:
                # Model already handles random selection, but we note the repetition
                pass
        
        return intent, confidence
    
    def get_session_summary(self, session_id):
        """Get summary of conversation session"""
        context = self.conversation_manager.get_context(session_id)
        history = self.conversation_manager.get_history(session_id)
        
        return {
            'total_messages': context['message_count'],
            'topics_discussed': context['topics_discussed'],
            'emotional_trend': context['emotional_trend'],
            'crisis_flags': context['crisis_flags'],
            'conversation_length': len(history)
        }
    
    def reset_session(self, session_id):
        """Reset a conversation session"""
        self.conversation_manager.clear_session(session_id)
        self.logger.info(f"Session {session_id}: Session reset")