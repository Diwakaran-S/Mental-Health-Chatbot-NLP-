import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'mental-health-bot-secret-key-2024')
    DEBUG = True
    HOST = '0.0.0.0'
    PORT = 5000
    
    # Model paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    MODELS_DIR = os.path.join(BASE_DIR, 'models')
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    
    # NLP Settings
    MAX_INPUT_LENGTH = 1000
    CONFIDENCE_THRESHOLD = 0.35
    CRISIS_THRESHOLD = 0.7
    
    # Conversation settings
    MAX_HISTORY_LENGTH = 20
    SESSION_TIMEOUT = 3600  # 1 hour
    
    # Emergency contacts
    EMERGENCY_CONTACTS = {
        'suicide_prevention': '988 (Suicide & Crisis Lifeline)',
        'crisis_text': 'Text HOME to 741741',
        'emergency': '911',
        'samhsa': '1-800-662-4357 (SAMHSA Helpline)'
    }