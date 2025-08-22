"""
Simple test to verify Gemini API is working correctly
"""

import google.generativeai as genai
import json
from config import GEMINI_API_KEY, GEMINI_MODEL

def test_gemini_api():
    """Test basic Gemini API functionality"""
    print("🧪 Testing Gemini API...")
    
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        
        # Simple test prompt
        test_prompt = """
        Please respond with a simple JSON object containing:
        - A greeting message
        - The current model name
        - A test score from 1-10
        
        Format: {"greeting": "Hello", "model": "gemini-2.5-flash", "score": 8}
        """
        
        response = model.generate_content(test_prompt)
        print(f"Raw response: {response.text}")
        
        # Try to parse as JSON
        response_text = response.text.strip()
        
        # Extract JSON if wrapped
        if "```json" in response_text:
            start = response_text.find("```json") + 7
            end = response_text.find("```", start)
            response_text = response_text[start:end].strip()
        elif "```" in response_text:
            start = response_text.find("```") + 3
            end = response_text.find("```", start)
            response_text = response_text[start:end].strip()
        
        # Sanitize the response by replacing single backslashes with double backslashes
        sanitized_response = response_text.replace('\\', '\\\\')
        
        result = json.loads(sanitized_response)
        print(f"✅ Parsed JSON: {result}")
        return True
        
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def test_math_evaluation():
    """Test with a simple math question"""
    print("\\n🧪 Testing with simple math question...")
    
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        
        prompt = """
        Evaluate this math problem: "What is 2 + 2?"
        
        Rate it on these dimensions (0-10 scale):
        - Conceptual difficulty
        - Structural complexity
        
        Respond in JSON format:
        {
            "conceptual_difficulty": 2,
            "structural_complexity": 1,
            "explanation": "Simple arithmetic"
        }
        """
        
        response = model.generate_content(prompt)
        print(f"Math evaluation response: {response.text}")
        
        return True
        
    except Exception as e:
        print(f"❌ Math evaluation test failed: {e}")
        return False

if __name__ == "__main__":
    print("🔬 SIMPLE API TESTS")
    print("=" * 40)
    
    test1_result = test_gemini_api()
    test2_result = test_math_evaluation()
    
    if test1_result and test2_result:
        print("\\n✅ All tests passed! API is working correctly.")
    else:
        print("\\n❌ Some tests failed. Check API configuration.")

