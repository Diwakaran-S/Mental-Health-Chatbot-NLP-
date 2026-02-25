import sys
import io

# Fix Windows console encoding safely
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import uuid
from backend.chatbot_engine import ChatbotEngine
from backend.config import Config
from backend.utils.logger import setup_logger

app = Flask(__name__, 
            static_folder='../frontend',
            static_url_path='')
app.config['SECRET_KEY'] = Config.SECRET_KEY
CORS(app, resources={r"/*": {"origins": "*"}})
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

logger = setup_logger('server')

# Initialize chatbot engine
logger.info("Starting chatbot engine initialization...")
chatbot = ChatbotEngine()
logger.info("Chatbot engine ready!")


# ==================== HTTP Routes ====================

@app.route('/')
def index():
    """Serve the chat UI"""
    return send_from_directory('../frontend', 'index.html')


@app.route('/css/<path:filename>')
def css(filename):
    return send_from_directory('../frontend/css', filename)


@app.route('/js/<path:filename>')
def js(filename):
    return send_from_directory('../frontend/js', filename)


@app.route('/api/chat', methods=['POST'])
def chat():
    """REST API endpoint for chat"""
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({'error': 'No message provided'}), 400
    
    message = data['message']
    session_id = data.get('session_id', str(uuid.uuid4()))
    
    result = chatbot.process_message(session_id, message)
    result['session_id'] = session_id
    
    return jsonify(result)


@app.route('/api/session/<session_id>/summary', methods=['GET'])
def session_summary(session_id):
    """Get session summary"""
    summary = chatbot.get_session_summary(session_id)
    return jsonify(summary)


@app.route('/api/session/<session_id>/reset', methods=['POST'])
def reset_session(session_id):
    """Reset a session"""
    chatbot.reset_session(session_id)
    return jsonify({'status': 'success', 'message': 'Session reset'})


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': chatbot.intent_classifier.is_trained,
        'version': '1.0.0'
    })


# ==================== WebSocket Events ====================

@socketio.on('connect')
def handle_connect():
    """Handle new WebSocket connection"""
    session_id = str(uuid.uuid4())
    emit('connected', {
        'session_id': session_id,
        'message': 'Connected to Mental Health Support Bot'
    })
    logger.info(f"Client connected: {session_id}")


@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    logger.info("Client disconnected")


@socketio.on('send_message')
def handle_message(data):
    """Handle incoming chat message via WebSocket"""
    message = data.get('message', '')
    session_id = data.get('session_id', str(uuid.uuid4()))
    
    result = chatbot.process_message(session_id, message)
    result['session_id'] = session_id
    
    emit('bot_response', result)


@socketio.on('typing')
def handle_typing(data):
    """Handle typing indicator"""
    emit('bot_typing', {'is_typing': True})


@socketio.on('reset_session')
def handle_reset(data):
    """Handle session reset"""
    session_id = data.get('session_id', '')
    chatbot.reset_session(session_id)
    new_session_id = str(uuid.uuid4())
    emit('session_reset', {
        'session_id': new_session_id,
        'message': 'Session has been reset. How can I help you?'
    })


def create_app():
    """Application factory"""
    return app, socketio