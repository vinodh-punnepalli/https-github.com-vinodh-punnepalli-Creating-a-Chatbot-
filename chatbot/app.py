from flask import Flask, request, jsonify, render_template
import uuid
from datetime import datetime
import logging
from logging.handlers import RotatingFileHandler
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create logs directory if it doesn't exist
if not os.path.exists('logs'):
    os.makedirs('logs')

# Add file handler
file_handler = RotatingFileHandler('logs/chatbot.log', maxBytes=10240, backupCount=10)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'))
file_handler.setLevel(logging.INFO)
logger.addHandler(file_handler)

app = Flask(__name__)

def get_feedback_module():
    from feedback import FeedbackModule
    return FeedbackModule()

def get_response_generator():
    from response_generator import ResponseGenerator
    return ResponseGenerator()

def get_nlu_module():
    from nlu import NLUModule
    return NLUModule()

def get_input_processor():
    from input_processing import InputProcessor
    return InputProcessor()


# Route for the main UI
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        conversation_id = request.headers.get('X-Conversation-ID', str(uuid.uuid4()))
        data = request.get_json()
        user_input = data.get('text', '').strip()
        
        if not user_input:
            return jsonify({"error": "Empty input"}), 400
        
        # Initialize modules
        input_processor = get_input_processor()
        nlu_module = get_nlu_module()
        response_generator = get_response_generator()
        feedback_module = get_feedback_module()
        
        # Process input
        cleaned_input = input_processor.clean_text(user_input)
        nlu_results = nlu_module.understand_input(cleaned_input)
        
        # Create natural language context
        intent_label = nlu_results['intent'][0]['label'] if nlu_results['intent'] else 'unknown'
        sentiment = nlu_results['sentiment'][0]['label'] if nlu_results['sentiment'] else 'neutral'
        
        context = (
            f"The user asked: '{user_input}'. "
            f"I detected their intent is related to {intent_label.replace('_', ' ')} "
            f"and they seem {sentiment}. "
            f"Please respond helpfully and naturally:"
        )
        
        bot_response = response_generator.generate_response(context)
        
        # Log conversation
        feedback_module.log_conversation(
            conversation_id=conversation_id,
            user_input=user_input,
            bot_response=bot_response,
            metadata={
                "nlu_results": nlu_results,
                "cleaned_input": cleaned_input,
                "timestamp": datetime.now().isoformat()
            }
        )
        
        return jsonify({
            "conversation_id": conversation_id,
            "response": bot_response,
            "status": "success"
        })
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        return jsonify({
            "error": "An error occurred while processing your request",
            "details": str(e)
        }), 500
    
# API endpoint for feedback
@app.route('/feedback', methods=['POST'])
def record_feedback():
    try:
        data = request.json
        if not data or 'conversation_id' not in data or 'rating' not in data:
            return jsonify({"error": "Missing required fields"}), 400
        
        feedback_module = get_feedback_module()
        feedback_module.record_feedback(
            conversation_id=data['conversation_id'],
            rating=data['rating'],
            comment=data.get('comment', '')
        )
        
        return jsonify({"status": "success"})
    
    except Exception as e:
        logger.error(f"Error in feedback endpoint: {str(e)}", exc_info=True)
        return jsonify({
            "error": "An error occurred while saving your feedback",
            "details": str(e)
        }), 500

# Health check endpoint
@app.route('/health')
def health_check():
    return jsonify({"status": "healthy"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)