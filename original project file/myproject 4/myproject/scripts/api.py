import os
import logging
from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import json

from . import enhanced_report_generator as brain
from .main import generate_ai_query
from .advanced_visualization import get_advanced_visualization, advanced_viz_engine

# Get a logger instance
log = logging.getLogger("uvicorn")

def validate_and_fix_chart_type(chart_type, chart_title=""):
    """Validate chart type and provide fallback to nearest supported option."""
    supported_charts = ["pie", "bar", "trend", "line"]
    
    # Direct mapping for common chart types
    chart_mapping = {
        "pie": "pie",
        "bar": "bar", 
        "bar_graph": "bar",
        "bar_chart": "bar",
        "trend": "trend",
        "line": "trend",
        "line_chart": "trend",
        "trend_line": "trend",
        "scatter": "trend",
        "donut": "pie",
        "doughnut": "pie",
        "histogram": "bar",
        "column": "bar"
    }
    
    # Get normalized chart type
    normalized_type = chart_mapping.get(chart_type.lower(), chart_type.lower())
    
    # If still not supported, provide fallback based on context
    if normalized_type not in supported_charts:
        if "status" in chart_title.lower() or "distribution" in chart_title.lower():
            normalized_type = "pie"
        elif "trend" in chart_title.lower() or "time" in chart_title.lower():
            normalized_type = "trend"
        else:
            normalized_type = "bar"  # Default fallback
    
    return normalized_type

def generate_data_driven_insights(processed_charts, timeframe):
    """Generate data-driven insights based on actual chart data."""
    insights = []
    
    try:
        for chart in processed_charts:
            if chart.get("error"):
                continue
                
            chart_type = chart.get("type", "")
            chart_title = chart.get("title", "")
            data = chart.get("data", [])
            
            if not data:
                continue
                
            if chart_type == "pie" and "Status" in chart_title:
                # Analyze status distribution
                total = sum(item.get("row", [0, 0])[1] if isinstance(item.get("row"), list) else 0 for item in data)
                if total > 0:
                    status_analysis = []
                    for item in data:
                        if isinstance(item.get("row"), list) and len(item["row"]) >= 2:
                            status = item["row"][0]
                            count = item["row"][1]
                            percentage = round((count / total) * 100, 1)
                            status_analysis.append(f"{status}: {count} orders ({percentage}%)")
                    
                    if status_analysis:
                        insights.append(f"Order Status Distribution: {', '.join(status_analysis)}")
                        
                        # Find dominant status
                        max_count = max(item.get("row", [0, 0])[1] if isinstance(item.get("row"), list) else 0 for item in data)
                        dominant_status = next((item["row"][0] for item in data if isinstance(item.get("row"), list) and item["row"][1] == max_count), "Unknown")
                        insights.append(f"Most common status: {dominant_status} with {max_count} orders")
            
            elif chart_type == "bar" and "Daily" in chart_title:
                # Analyze daily counts
                daily_counts = []
                for item in data:
                    if isinstance(item.get("row"), list) and len(item["row"]) >= 2:
                        date = item["row"][0]
                        count = item["row"][1]
                        daily_counts.append((date, count))
                
                if daily_counts:
                    total_daily = sum(count for _, count in daily_counts)
                    avg_daily = round(total_daily / len(daily_counts), 1)
                    max_day = max(daily_counts, key=lambda x: x[1])
                    min_day = min(daily_counts, key=lambda x: x[1])
                    
                    insights.append(f"Daily Verification Activity: {len(daily_counts)} days analyzed")
                    insights.append(f"Average daily verifications: {avg_daily}")
                    insights.append(f"Peak day: {max_day[0]} with {max_day[1]} verifications")
                    insights.append(f"Lowest day: {min_day[0]} with {min_day[1]} verifications")
            
            elif chart_type == "trend" and "Trend" in chart_title:
                # Analyze trend data
                trend_data = []
                for item in data:
                    if isinstance(item.get("row"), list) and len(item["row"]) >= 2:
                        date = item["row"][0]
                        count = item["row"][1]
                        trend_data.append((date, count))
                
                if len(trend_data) >= 2:
                    first_count = trend_data[0][1]
                    last_count = trend_data[-1][1]
                    if first_count > 0:
                        change_percent = round(((last_count - first_count) / first_count) * 100, 1)
                        trend_direction = "increased" if change_percent > 0 else "decreased" if change_percent < 0 else "remained stable"
                        insights.append(f"Trend Analysis: Verification activity {trend_direction} by {abs(change_percent)}% over the period")
        
        # Add timeframe-specific insights
        insights.append(f"Analysis period: {timeframe}")
        insights.append("Data-driven insights based on actual verification records")
        
    except Exception as e:
        log.error(f"Error generating data-driven insights: {e}")
        insights = ["Data analysis in progress", "Insights will be generated based on chart data"]
    
    return insights

@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("--- Application starting up ---")
    success = brain.create_database_from_default_xlsx()
    if not success:
        log.error("!!! DATABASE CREATION FAILED. CHECK LOGS. !!!")
    yield
    log.info("--- Application shutting down ---")

app = FastAPI(title="Dynamic Reporting API", lifespan=lifespan)

frontend_dir = os.path.join(os.path.dirname(__file__), '..', 'frontend')
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    log.info("Request received for dashboard.html")
    try:
        with open(os.path.join(frontend_dir, "dashboard.html"), "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        log.error("dashboard.html not found in 'frontend' folder.")
        raise HTTPException(status_code=404, detail="dashboard.html not found.")

@app.post("/api/query")
async def handle_ai_query(request: dict = Body(...)):
    log.info(f"🤖 AI HEART: Received query: {request.get('query')}")
    user_query = request.get("query")
    if not user_query:
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    
    if not brain.has_data():
        log.warning("⚠️ AI query attempted but database is not loaded.")
        return JSONResponse(content={"error": "Database not loaded. Check server logs."}, status_code=500)

    try:
        ai_response = generate_ai_query(brain.get_db_schema(), user_query)
        
        # Handle different response types
        if isinstance(ai_response, dict):
            if "error" in ai_response:
                log.error(f"❌ AI Error: {ai_response['error']}")
                # Try fallback response
                from .main import generate_fallback_response
                fallback = generate_fallback_response(user_query)
                log.info(f"🔄 Using fallback response: {fallback.get('type', 'unknown')}")
                ai_response = fallback
            
            # Handle comprehensive reports (AI HEART feature)
            if ai_response.get("type") == "comprehensive_report":
                log.info(f"📊 AI HEART: Generating comprehensive report with {len(ai_response.get('charts', []))} charts")
                processed_charts = []
                
                for chart in ai_response.get("charts", []):
                    try:
                        # Validate and fix chart type
                        original_type = chart.get("type", "")
                        chart["type"] = validate_and_fix_chart_type(original_type, chart.get("title", ""))
                        
                        if original_type != chart["type"]:
                            log.info(f"🔄 Chart type converted from '{original_type}' to '{chart['type']}' for: {chart.get('title', 'Unknown')}")
                        
                        data, columns = brain.execute_query(chart["sql_query"])
                        chart["data"] = [{"row": row} for row in data]
                        chart["columns"] = columns
                        processed_charts.append(chart)
                        log.info(f"✅ Processed {chart['type']} chart: {chart['title']}")
                    except Exception as e:
                        log.error(f"❌ Error processing chart {chart.get('title', 'Unknown')}: {e}")
                        chart["error"] = str(e)
                        processed_charts.append(chart)
                
                ai_response["charts"] = processed_charts
                
                # Generate data-driven insights based on actual chart data
                ai_response["insights"] = generate_data_driven_insights(processed_charts, ai_response.get("timeframe", "last 7 days"))
                
                log.info(f"🎉 AI HEART: Comprehensive report ready with {len(processed_charts)} charts")
            
            elif ai_response.get("type") == "chart":
                try:
                    # Validate and fix chart type
                    original_type = ai_response.get("chart_type", "")
                    ai_response["chart_type"] = validate_and_fix_chart_type(original_type, ai_response.get("title", ""))
                    
                    if original_type != ai_response["chart_type"]:
                        log.info(f"🔄 Chart type converted from '{original_type}' to '{ai_response['chart_type']}' for: {ai_response.get('title', 'Unknown')}")
                    
                    data, columns = brain.execute_query(ai_response["sql_query"])
                    ai_response["data"] = [{"row": row} for row in data]
                    ai_response["columns"] = columns
                    log.info(f"📊 AI HEART: Single chart generated: {ai_response.get('title', 'Unknown')}")
                except Exception as e:
                    log.error(f"❌ Error executing chart query: {e}")
                    ai_response = {"error": f"Failed to execute query: {str(e)}"}
            
            elif ai_response.get("type") == "text":
                log.info(f"💬 AI HEART: Text response generated")
        else:
            # Fallback to SQL execution for raw SQL responses
            try:
                data, columns = brain.execute_query(ai_response)
                ai_response = {"query": ai_response, "columns": columns, "data": [{"row": row} for row in data]}
                log.info(f"📊 AI HEART: SQL query executed: {len(data)} rows")
            except Exception as e:
                log.error(f"❌ Error executing SQL query: {e}")
                ai_response = {"error": f"Failed to execute query: {str(e)}"}
        
        return ai_response
        
    except Exception as e:
        log.error(f"🔴 AI HEART: Unexpected error: {e}", exc_info=True)
        return JSONResponse(content={"error": f"Internal server error: {str(e)}"}, status_code=500)

@app.get("/api/kpis")
async def get_kpis():
    log.info("Request received for /api/kpis")
    data = brain.get_dashboard_kpis()
    log.info(f"Returning KPI data: {data}")
    return data

@app.get("/api/charts/verification_status")
async def get_verification_chart_data():
    log.info("Request received for /api/charts/verification_status")
    data = brain.get_verification_status_data()
    return data

@app.get("/api/candidates/distribution")
async def get_candidate_distribution():
    log.info("Request received for /api/candidates/distribution")
    data = brain.get_candidate_distribution()
    return data

@app.get("/api/map/locations")
async def get_candidate_locations():
    log.info("Request received for /api/map/locations")
    data = brain.get_candidate_locations()
    return data

@app.get("/api/charts/timeframe")
async def get_timeframe_chart_data(timeframe: str = "last 7 days"):
    log.info(f"Request received for /api/charts/timeframe with {timeframe}")
    
    # Enhanced timeframe mapping for better keyword support
    timeframe_mapping = {
        "1 day": "last 1 day",
        "2 days": "last 2 days", 
        "3 days": "last 3 days",
        "1 week": "last 7 days",
        "3 weeks": "last 21 days",
        "5 weeks": "last 35 days",
        "1 month": "last 30 days",
        "3 months": "last 90 days",
        "6 months": "last 180 days",
        "yearly": "last 365 days"
    }
    
    # Normalize timeframe
    normalized_timeframe = timeframe_mapping.get(timeframe.lower(), timeframe)
    data = brain.get_timeframe_data(normalized_timeframe)
    return data

@app.get("/api/debug/test-ai")
async def test_ai_connection():
    """Debug endpoint to test AI connection."""
    log.info("🧪 Testing AI connection via debug endpoint")
    try:
        from .main import test_gemini_connection
        success = test_gemini_connection()
        return {"ai_connection": success, "message": "AI test completed"}
    except Exception as e:
        log.error(f"❌ AI test failed: {e}")
        return {"ai_connection": False, "error": str(e)}

@app.get("/api/debug/schema")
async def get_debug_schema():
    """Debug endpoint to get database schema."""
    log.info("🔍 Debug schema request")
    try:
        schema = brain.get_db_schema()
        return {"schema": schema, "has_data": brain.has_data()}
    except Exception as e:
        log.error(f"❌ Schema debug failed: {e}")
        return {"error": str(e)}

@app.get("/api/reports/comprehensive")
async def get_comprehensive_report(timeframe: str = "last 7 days"):
    """Generate comprehensive report with multiple charts."""
    log.info(f"📊 Generating comprehensive report for {timeframe}")
    try:
        report_data = brain.get_comprehensive_report_data(timeframe)
        
        # Structure the response for frontend
        comprehensive_report = {
            "type": "comprehensive_report",
            "timeframe": timeframe,
            "title": f"Background Verification Report - {timeframe.title()}",
            "summary": f"Comprehensive analysis of background verification data for {timeframe}",
            "charts": [
                {
                    "type": "pie",
                    "title": "Order Status Distribution",
                    "data": report_data['status_distribution'],
                    "columns": ["order_status", "count"]
                },
                {
                    "type": "bar", 
                    "title": "Daily Verification Counts",
                    "data": report_data['daily_counts'],
                    "columns": ["date", "count"]
                },
                {
                    "type": "trend",
                    "title": "Verification Trend Over Time",
                    "data": report_data['trend_data'],
                    "columns": ["date", "status", "count"]
                }
            ],
            "insights": [
                f"Analysis covers {len(report_data['status_distribution'])} different order statuses",
                f"Data spans {len(report_data['daily_counts'])} days of verification activity",
                f"Total of {len(report_data['candidate_locations'])} unique candidate locations identified",
                "Status distribution shows processing efficiency patterns",
                "Daily trends reveal peak verification periods"
            ]
        }
        
        log.info(f"✅ Comprehensive report generated with {len(comprehensive_report['charts'])} charts")
        return comprehensive_report
        
    except Exception as e:
        log.error(f"❌ Error generating comprehensive report: {e}")
        return {"error": f"Failed to generate report: {str(e)}"}

@app.get("/api/reports/status-distribution")
async def get_status_distribution_report():
    """Generate status distribution report."""
    log.info("📊 Generating status distribution report")
    try:
        data = brain.get_verification_status_data()
        return {
            "type": "chart",
            "chart_type": "pie",
            "title": "Verification Status Distribution",
            "data": data,
            "columns": ["order_status", "count"]
        }
    except Exception as e:
        log.error(f"❌ Error generating status report: {e}")
        return {"error": str(e)}

@app.get("/api/reports/trend-analysis")
async def get_trend_analysis_report():
    """Generate trend analysis report."""
    log.info("📈 Generating trend analysis report")
    try:
        data = brain.get_turnaround_trend_data()
        return {
            "type": "chart",
            "chart_type": "trend",
            "title": "Verification Trend Analysis",
            "data": data,
            "columns": ["date", "count"]
        }
    except Exception as e:
        log.error(f"❌ Error generating trend report: {e}")
        return {"error": str(e)}

@app.get("/api/reports/candidate-analysis")
async def get_candidate_analysis_report():
    """Generate candidate analysis report."""
    log.info("👥 Generating candidate analysis report")
    try:
        locations = brain.get_candidate_locations()
        candidates = brain.get_candidate_distribution()
        
        return {
            "type": "comprehensive_report",
            "title": "Candidate Analysis Report",
            "summary": "Comprehensive analysis of candidate distribution and locations",
            "charts": [
                {
                    "type": "pie",
                    "title": "Candidate Distribution by City",
                    "data": [{"city": item["city"], "count": 1} for item in candidates],
                    "columns": ["city", "count"]
                }
            ],
            "insights": [
                f"Total of {len(candidates)} candidates analyzed",
                f"Candidates located in {len(locations)} different cities",
                "Geographic distribution shows concentration in major metropolitan areas",
                "Location data enables targeted verification strategies"
            ],
            "map_data": locations
        }
    except Exception as e:
        log.error(f"❌ Error generating candidate report: {e}")
        return {"error": str(e)}

@app.get("/api/advanced/trend-analysis")
async def get_advanced_trend_analysis(visualization_type: str = "regression"):
    """Generate advanced trend analysis using multiple visualization techniques."""
    log.info(f"📈 Generating advanced trend analysis: {visualization_type}")
    try:
        data = brain.get_turnaround_trend_data()
        result = get_advanced_visualization('trend', data, visualization_type)
        return result
    except Exception as e:
        log.error(f"❌ Error generating advanced trend analysis: {e}")
        return {"error": str(e)}

@app.get("/api/advanced/status-distribution")
async def get_advanced_status_distribution(visualization_type: str = "donut"):
    """Generate advanced status distribution using multiple chart types."""
    log.info(f"📊 Generating advanced status distribution: {visualization_type}")
    try:
        data = brain.get_verification_status_data()
        result = get_advanced_visualization('status', data, visualization_type)
        return result
    except Exception as e:
        log.error(f"❌ Error generating advanced status distribution: {e}")
        return {"error": str(e)}

@app.get("/api/advanced/heatmap-analysis")
async def get_heatmap_analysis():
    """Generate heatmap analysis for multi-dimensional data."""
    log.info("🔥 Generating heatmap analysis")
    try:
        data = brain.get_timeframe_data('last 30 days')
        result = get_advanced_visualization('heatmap', data)
        return result
    except Exception as e:
        log.error(f"❌ Error generating heatmap analysis: {e}")
        return {"error": str(e)}

@app.get("/api/advanced/comprehensive-report")
async def get_advanced_comprehensive_report(timeframe: str = "last 7 days"):
    """Generate comprehensive report using advanced visualization techniques."""
    log.info(f"🚀 Generating advanced comprehensive report: {timeframe}")
    try:
        result = advanced_viz_engine.generate_comprehensive_report(timeframe)
        return result
    except Exception as e:
        log.error(f"❌ Error generating advanced comprehensive report: {e}")
        return {"error": str(e)}