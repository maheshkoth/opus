import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables. Please add it to your .env file.")

def call_gemini(question: str):
    """
    Sends a question to the Gemini 2.0 Flash API and returns a structured response.
    """
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": API_KEY
    }
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": question
                    }
                ]
            }
        ]
    }
    
    try:
        response = requests.post(BASE_URL, headers=headers, json=payload, timeout=60)
        response.raise_for_status()  # Raises an HTTPError for bad responses (4xx or 5xx)
        result = response.json()

        if "candidates" in result and result["candidates"]:
            content = result["candidates"][0].get("content", {})
            parts = content.get("parts", [{}])
            return {"text": parts[0].get("text", "AI returned an empty response.")}
        else:
            return {"error": "Invalid response structure from Gemini API.", "details": result}
    
    except requests.exceptions.RequestException as e:
        return {"error": f"Network or API error: {e}"}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}

if __name__ == "__main__":
    # Example usage for testing
    test_question = "Explain how AI works in a few words"
    result = call_gemini(test_question)
    print(result)