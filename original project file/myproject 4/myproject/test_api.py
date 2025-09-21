#!/usr/bin/env python3
"""
Test script for Gemini API connection
Run this to verify your API key and connection are working.
"""

import os
import sys
from dotenv import load_dotenv

# Add the scripts directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'scripts'))

def test_gemini_connection():
    """Test the Gemini API connection."""
    print("🧪 Testing Gemini API Connection")
    print("=" * 50)
    
    # Load environment variables
    dotenv_path = os.path.join(os.path.dirname(__file__), 'scripts', '.env')
    load_dotenv(dotenv_path=dotenv_path)
    
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("❌ No GEMINI_API_KEY found in .env file")
        print("📝 Please create a .env file in the scripts folder with:")
        print("   GEMINI_API_KEY=your_api_key_here")
        return False
    
    print(f"✅ API Key found: {api_key[:10]}...")
    
    try:
        from scripts.call_api import call_gemini
        
        print("📤 Sending test request to Gemini API...")
        response = call_gemini("Say 'Hello, API is working!' in exactly those words.")
        
        if "error" in response:
            print(f"❌ API Error: {response['error']}")
            return False
        
        print(f"✅ API Response: {response.get('text', 'No response')}")
        print("🎉 Gemini API connection is working!")
        return True
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("📦 Make sure all dependencies are installed: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        return False

def test_database_connection():
    """Test the database connection."""
    print("\n🗄️ Testing Database Connection")
    print("=" * 50)
    
    try:
        from scripts.enhanced_report_generator import has_data, get_db_schema
        
        if has_data():
            print("✅ Database file exists and has data")
            schema = get_db_schema()
            if "DATABASE SCHEMA:" in schema:
                print("✅ Database schema accessible")
                return True
            else:
                print("❌ Database schema not accessible")
                return False
        else:
            print("❌ Database file not found or empty")
            print("📝 Make sure DataSet_Hackathon.xlsx is in the uploads/ folder")
            return False
            
    except Exception as e:
        print(f"❌ Database Error: {e}")
        return False

def main():
    """Main test function."""
    print("🚀 Accurate Background Dashboard - Connection Tests")
    print("=" * 60)
    
    gemini_ok = test_gemini_connection()
    db_ok = test_database_connection()
    
    print("\n" + "=" * 60)
    print("📋 TEST SUMMARY")
    print("=" * 60)
    
    if gemini_ok and db_ok:
        print("🎉 All tests passed! Your dashboard is ready to run.")
        print("▶️  Run: python run_app.py")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
        if not gemini_ok:
            print("   - Fix Gemini API connection")
        if not db_ok:
            print("   - Fix database connection")
        return 1

if __name__ == "__main__":
    exit(main())