import requests
import json

# Test the API locally
BASE_URL = "http://localhost:5000"

def test_chat():
    """Test the chat endpoint"""
    print("🧪 Testing Gemini Chatbot API...")
    
    # Test data
    test_messages = [
        {"message": "Hello! What's your name?", "user_id": "test_user_1"},
        {"message": "Can you help me with Python?", "user_id": "test_user_1"},
        {"message": "What's the weather like?", "user_id": "test_user_2"}
    ]
    
    for i, test_data in enumerate(test_messages, 1):
        print(f"\n--- Test {i} ---")
        print(f"User: {test_data['message']}")
        
        try:
            response = requests.post(f"{BASE_URL}/chat", json=test_data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    print(f"Bot: {result['response']}")
                else:
                    print(f"Error: {result.get('error')}")
            else:
                print(f"HTTP Error: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection failed. Make sure the Flask app is running!")
        except Exception as e:
            print(f"❌ Error: {e}")

def test_endpoints():
    """Test other endpoints"""
    print("\n🔍 Testing other endpoints...")
    
    try:
        # Test health check
        response = requests.get(f"{BASE_URL}/")
        print(f"Health check: {response.status_code}")
        
        # Test history
        response = requests.get(f"{BASE_URL}/history/test_user_1")
        if response.status_code == 200:
            data = response.json()
            print(f"History: {data.get('message_count', 0)} messages")
        
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed. Make sure the Flask app is running!")

if __name__ == "__main__":
    test_chat()
    test_endpoints()