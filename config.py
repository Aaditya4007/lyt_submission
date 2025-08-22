"""
Configuration file for the Similar Questions Evaluation Framework
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "models/gemini-2.5-flash")

# Validate required environment variables
if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY environment variable is required. "
        "Please set it in your .env file or environment."
    )

# Validate model name
EXPECTED_MODEL = "models/gemini-2.5-flash"
if GEMINI_MODEL != EXPECTED_MODEL:
    print(f"⚠️  WARNING: Expected model '{EXPECTED_MODEL}' but got '{GEMINI_MODEL}'")
    print(f"🔧 Using configured model: {GEMINI_MODEL}")

# Log the model being used
print(f"🤖 Gemini Model: {GEMINI_MODEL}")
print(f"🔑 API Key: {'✅ Configured' if GEMINI_API_KEY else '❌ Missing'}")

# Evaluation Dimensions
EVALUATION_DIMENSIONS = [
    "conceptual_similarity",
    "structural_similarity", 
    "difficulty_alignment",
    "solution_transferability"
]

# Scoring Configuration
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.7"))
MAX_SIMILAR_QUESTIONS = int(os.getenv("MAX_SIMILAR_QUESTIONS", "5"))

# Output Configuration
RESULTS_DIR = os.getenv("RESULTS_DIR", "results")
LOGS_DIR = os.getenv("LOGS_DIR", "logs")

def verify_model_configuration():
    """Verify that the correct model is being used"""
    import google.generativeai as genai
    
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        
        # Test prompt to verify model
        test_response = model.generate_content("Respond with: I am using the correct model")
        
        print(f"✅ Model verification successful: {GEMINI_MODEL}")
        print(f"📝 Model response: {test_response.text[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ Model verification failed: {e}")
        print(f"🔧 Configured model: {GEMINI_MODEL}")
        return False
