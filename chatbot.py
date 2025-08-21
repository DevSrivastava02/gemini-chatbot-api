import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for Android/web integration

# Configure Gemini API
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    logger.error("GEMINI_API_KEY not found in environment variables!")
    exit(1)

genai.configure(api_key=GEMINI_API_KEY)

# Initialize Gemini model
model = genai.GenerativeModel('gemini-1.5-flash')

# Store conversation history (in production, use a database)
conversations = {}

class ChatBot:
    def __init__(self):
        self.system_prompt = """You are a helpful, friendly AI assistant. 
        Keep your responses conversational and engaging. 
        Be concise but informative. Show personality while being respectful."""

    def get_conversation(self, user_id):
        """Get or create conversation history for a user"""
        if user_id not in conversations:
            conversations[user_id] = []
        return conversations[user_id]

    def add_to_conversation(self, user_id, role, content):
        """Add message to conversation history"""
        conversation = self.get_conversation(user_id)
        conversation.append({"role": role, "content": content})
        
        # Keep only last 20 messages to manage context length
        if len(conversation) > 20:
            conversations[user_id] = conversation[-20:]

    def generate_response(self, user_id, message):
        """Generate response using Gemini API"""
        try:
            # Get conversation history
            conversation = self.get_conversation(user_id)
            
            # Build context with system prompt and history
            context = self.system_prompt + "\n\nConversation history:\n"
            
            # Add last few messages for context
            for msg in conversation[-10:]:  # Last 10 messages
                context += f"{msg['role']}: {msg['content']}\n"
            
            context += f"user: {message}\nassistant:"
            
            # Generate response
            response = model.generate_content(context)
            
            if response.text:
                # Add to conversation history
                self.add_to_conversation(user_id, "user", message)
                self.add_to_conversation(user_id, "assistant", response.text)
                
                return {
                    "success": True,
                    "response": response.text,
                    "user_id": user_id
                }
            else:
                return {
                    "success": False,
                    "error": "No response generated"
                }
                
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

# Initialize chatbot
chatbot = ChatBot()

@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        "status": "Gemini Chatbot API is running!",
        "version": "1.0",
        "endpoints": {
            "chat": "/chat",
            "history": "/history/<user_id>",
            "clear": "/clear/<user_id>"
        }
    })

@app.route('/chat', methods=['POST'])
def chat():
    """Main chat endpoint for Android integration"""
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                "success": False,
                "error": "Message is required"
            }), 400
        
        message = data['message']
        user_id = data.get('user_id', 'default_user')
        
        if not message.strip():
            return jsonify({
                "success": False,
                "error": "Message cannot be empty"
            }), 400
        
        # Generate response
        result = chatbot.generate_response(user_id, message)
        
        if result["success"]:
            return jsonify(result)
        else:
            return jsonify(result), 500
            
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500

@app.route('/history/<user_id>', methods=['GET'])
def get_history(user_id):
    """Get conversation history for a user"""
    try:
        conversation = chatbot.get_conversation(user_id)
        return jsonify({
            "success": True,
            "user_id": user_id,
            "history": conversation,
            "message_count": len(conversation)
        })
    except Exception as e:
        logger.error(f"Error getting history: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/clear/<user_id>', methods=['DELETE'])
def clear_history(user_id):
    """Clear conversation history for a user"""
    try:
        if user_id in conversations:
            del conversations[user_id]
        
        return jsonify({
            "success": True,
            "message": f"History cleared for user {user_id}"
        })
    except Exception as e:
        logger.error(f"Error clearing history: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/users', methods=['GET'])
def get_users():
    """Get list of active users (for debugging)"""
    return jsonify({
        "success": True,
        "active_users": list(conversations.keys()),
        "total_users": len(conversations)
    })

# Test endpoint for VS Code development
@app.route('/test', methods=['GET'])
def test_chat():
    """Simple test endpoint"""
    test_message = request.args.get('message', 'Hello, how are you?')
    result = chatbot.generate_response('test_user', test_message)
    return jsonify(result)

if __name__ == '__main__':
    import os
    print("🤖 Starting Gemini Chatbot API...")
    print("📱 Ready for Android integration!")
    print("🔗 Test at: http://localhost:5000/test?message=Hello")
    
    # Run in debug mode for development
    port=int(os.environ.get('PORT',5000))
    app.run(host='0.0.0.0', port=port,debug=False)
