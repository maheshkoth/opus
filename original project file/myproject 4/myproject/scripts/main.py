import os
from dotenv import load_dotenv
import logging
import json
from .call_api import call_gemini

# --- Load Environment Variables ---
dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path=dotenv_path)

API_KEY = os.getenv("GEMINI_API_KEY")

# --- Configure Logging ---
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
log = logging.getLogger(__name__)

def generate_ai_query(schema: str, user_question: str) -> str:
    """
    Generates comprehensive AI responses with charts, reports, and insights.
    This is the HEART of the project - AI-powered analytics and reporting.
    """
    log.info(f"🤖 AI HEART: Processing query: '{user_question}'")
    
    if not API_KEY:
        log.error("❌ Gemini API Key is not configured.")
        return json.dumps({"error": "Gemini API Key is not configured. Please add GEMINI_API_KEY to your .env file."})
    
    # Enhanced timeframe detection with more patterns
    timeframe_patterns = {
        'last 3 days': 'last 3 days',
        'last 1 month': 'last 1 month', 
        'last 10 days': 'last 10 days',
        'last 1 year': 'last 1 year',
        'last week': 'last 7 days',
        'last month': 'last 30 days',
        '3 days': 'last 3 days',
        '1 month': 'last 1 month',
        'weekly': 'last 7 days',
        'monthly': 'last 30 days'
    }
    
    detected_timeframe = None
    question_lower = user_question.lower()
    for pattern, timeframe in timeframe_patterns.items():
        if pattern in question_lower:
            detected_timeframe = timeframe
            break
    
    # Detect chart type preferences
    chart_preferences = {
        'pie': ['pie', 'distribution', 'breakdown', 'percentage', 'share'],
        'bar': ['bar', 'comparison', 'count', 'total', 'numbers'],
        'trend': ['trend', 'over time', 'timeline', 'progression', 'change']
    }
    
    preferred_chart = 'pie'  # default
    for chart_type, keywords in chart_preferences.items():
        if any(keyword in question_lower for keyword in keywords):
            preferred_chart = chart_type
            break
    
    try:
        # Enhanced AI prompt for comprehensive reporting
        prompt = f"""
        You are the AI HEART of an advanced background verification dashboard. Your role is to provide comprehensive analytics, insights, and visualizations.

        **Database Schema:**
        {schema}

        **User's Question:**
        "{user_question}"

        **Your Mission:**
        Generate comprehensive reports with multiple visualizations and DATA-DRIVEN insights. Always respond with JSON format.

        **CRITICAL: Generate insights based on ACTUAL DATA VALUES**
        - Analyze the specific numbers, percentages, and trends in the chart data
        - Provide concrete observations about what the data shows
        - Include specific counts, percentages, and patterns
        - Make recommendations based on the actual data values
        
        **IMPORTANT: Use CORRECT column names from the schema:**
        - order_request table: order_id, order_packageid, order_subjectid, order_companycode, order_status, order_packcagecode
        - search table: searchid, package_req_id, subject_id, search_type_code, search_status, county_name, state_code, pkg_code, sub_status
        - subject table: subject_id, subject_name, subject_alias, subject_contact, subject_address1, subject_address2, sbj_city
        - company table: comp_id, comp_name, comp_code
        - package table: package_code, package_name, package_price, comp_code
        - search_status table: status_code, status
        - search_type table: search_type_code, search_type, search_type_category

        **Response Types:**

        1. **For Report Requests** (e.g., "3 days report", "monthly report", "last week stats"):
           {{
             "type": "comprehensive_report",
             "timeframe": "{detected_timeframe or 'last 7 days'}",
             "title": "Background Verification Report - {detected_timeframe or 'Last 7 Days'}",
             "summary": "Comprehensive analysis of verification data",
             "charts": [
               {{
                 "type": "pie",
                 "title": "Status Distribution",
                 "sql_query": "SELECT order_status, COUNT(*) as count FROM order_request WHERE order_request_date >= date('now', '-7 days') GROUP BY order_status"
               }},
               {{
                 "type": "bar", 
                 "title": "Daily Verification Counts",
                 "sql_query": "SELECT strftime('%Y-%m-%d', order_request_date) as date, COUNT(*) as count FROM order_request WHERE order_request_date >= date('now', '-7 days') GROUP BY date ORDER BY date"
               }},
               {{
                 "type": "trend",
                 "title": "Verification Trend Over Time", 
                 "sql_query": "SELECT strftime('%Y-%m-%d', order_request_date) as date, COUNT(*) as count FROM order_request WHERE order_request_date >= date('now', '-7 days') GROUP BY date ORDER BY date"
               }}
             ],
             "insights": [
               "Key insight 1 about the data",
               "Key insight 2 about trends",
               "Recommendation based on analysis"
             ]
           }}

        2. **For Specific Chart Requests**:
           {{
             "type": "chart",
             "chart_type": "{preferred_chart}",
             "timeframe": "{detected_timeframe or 'last 7 days'}",
             "title": "Custom Chart Title",
             "sql_query": "SELECT column1, COUNT(*) as count FROM table WHERE condition GROUP BY column1"
           }}

        3. **For General Questions**:
           {{
             "type": "text",
             "response": "Helpful explanation or guidance"
           }}

        **Important:**
        - Always use valid SQL queries that match the database schema
        - Provide meaningful titles and descriptions
        - Include insights and recommendations
        - Respond ONLY with valid JSON, no extra text

        **Response:**
        """

        log.debug(f"📤 Sending enhanced AI prompt to Gemini")
        response = call_gemini(prompt)
        
        if "error" in response:
            log.error(f"❌ Gemini API error: {response['error']}")
            # Try fallback with simpler prompt
            return generate_fallback_response(user_question, detected_timeframe, preferred_chart)
        
        result = response["text"].strip()
        log.debug(f"📥 Raw Gemini response: {result}")
        
        # Clean up the response
        result = result.replace('```json', '').replace('```', '').strip()
        
        try:
            parsed_result = json.loads(result)
            log.info(f"✅ AI HEART: Generated {parsed_result.get('type', 'unknown')} response")
            return parsed_result
        except json.JSONDecodeError as e:
            log.warning(f"⚠️ JSON parse failed, trying fallback: {e}")
            return generate_fallback_response(user_question, detected_timeframe, preferred_chart)

    except Exception as e:
        log.error(f"🔴 AI HEART Error: {e}", exc_info=True)
        return generate_fallback_response(user_question, detected_timeframe, preferred_chart)

def generate_fallback_response(user_question: str, timeframe: str = None, chart_type: str = 'pie') -> dict:
    """Generate intelligent fallback responses when AI fails."""
    log.info(f"🔄 AI HEART: Generating fallback response")
    
    question_lower = user_question.lower()
    timeframe = timeframe or 'last 7 days'
    
    if any(word in question_lower for word in ['report', 'stats', 'analysis', 'summary']):
        return {
            "type": "comprehensive_report",
            "timeframe": timeframe,
            "title": f"Background Verification Report - {timeframe.title()}",
            "summary": f"Comprehensive analysis of verification data for {timeframe}",
            "charts": [
                {
                    "type": "pie",
                    "title": "Order Status Distribution",
                    "sql_query": f"SELECT order_status, COUNT(*) as count FROM order_request GROUP BY order_status"
                },
                {
                    "type": "bar",
                    "title": "Verification Counts by Company", 
                    "sql_query": f"SELECT c.comp_name, COUNT(o.order_id) as count FROM order_request o JOIN company c ON o.order_companycode = c.comp_code GROUP BY c.comp_name ORDER BY count DESC LIMIT 10"
                },
                {
                    "type": "trend",
                    "title": "Search Status Distribution",
                    "sql_query": f"SELECT s.search_status, COUNT(*) as count FROM search s GROUP BY s.search_status ORDER BY count DESC"
                }
            ],
            "insights": [
                f"Analysis shows verification activity for {timeframe}",
                "Status distribution provides insights into processing efficiency",
                "Trend analysis reveals patterns in verification volume",
                "Data-driven insights will be generated based on actual chart values",
                "Specific observations about order status percentages and daily counts will be provided"
            ],
            "fallback": True
        }
    elif any(word in question_lower for word in ['chart', 'graph', 'visualization']):
        return {
            "type": "chart",
            "chart_type": chart_type,
            "timeframe": timeframe,
            "title": f"Verification {chart_type.title()} Chart",
            "sql_query": f"SELECT order_status, COUNT(*) as count FROM order_request WHERE order_request_date >= date('now', '-7 days') GROUP BY order_status",
            "fallback": True
        }
    else:
        return {
            "type": "text",
            "response": "I'm here to help you analyze background verification data. Try asking for reports, charts, or specific insights about candidates, verification status, or trends.",
            "fallback": True
        }

def test_gemini_connection():
    """Test function to verify Gemini API connection."""
    log.info("🧪 Testing Gemini API connection...")
    
    if not API_KEY:
        log.error("❌ No API key found")
        return False
    
    try:
        test_response = call_gemini("Say 'Hello, API is working!' in exactly those words.")
        if "error" in test_response:
            log.error(f"❌ API test failed: {test_response['error']}")
            return False
        
        log.info(f"✅ API test successful: {test_response.get('text', 'No response')}")
        return True
        
    except Exception as e:
        log.error(f"❌ API test exception: {e}")
        return False

def get_fallback_response(user_question: str) -> dict:
    """Provides fallback responses when AI is unavailable."""
    log.info(f"🔄 Providing fallback response for: '{user_question}'")
    
    question_lower = user_question.lower()
    
    if any(word in question_lower for word in ['last', 'days', 'month', 'week', 'stats']):
        return {
            "type": "chart",
            "chart_type": "pie",
            "timeframe": "last 7 days",
            "metric": "orders by status",
            "sql_query": "SELECT order_status, COUNT(*) as count FROM order_request WHERE order_request_date >= date('now', '-7 days') GROUP BY order_status",
            "fallback": True
        }
    elif any(word in question_lower for word in ['candidate', 'subject', 'name']):
        return {
            "type": "text",
            "response": "I can help you find candidate information. Try asking about specific candidates or locations.",
            "fallback": True
        }
    else:
        return {
            "type": "text", 
            "response": "I'm having trouble processing your request right now. Please try rephrasing your question or check if the AI service is available.",
            "fallback": True
        }