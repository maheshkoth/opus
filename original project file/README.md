<<<<<<< HEAD
# GITAM-TeamNexus
Hackathon repo for GITAM team - Team Nexus

Accurate Background Dashboard 🚀

A comprehensive background verification system with dynamic report generation, interactive visualizations, and natural language query processing powered by Gemini AI, built for the hackathon prototype.

Features

Dynamic Report Generation:-

Multiple time frames: supports data visualization based on available data such as last 3 days, last 1 month, etc.

Interactive visualizations: bar charts, line charts, pie charts, and trend analysis

Real-time statistics: orders, searches, and candidate metrics with live updates

Natural Language Processing:-

Gemini 2.0 Flash integration: ask questions in natural language like "last 3 days stats"

Smart query processing: generates SQL queries or direct responses automatically

Contextual responses: adapts to data queries or general questions about the system

Interactive Dashboard:-

Modern user interface with dark theme using Tailwind CSS and responsive design

Real-time updates with dynamic KPIs and charts that refresh automatically

AI chat with interactive query input and dynamic chart rendering

World map with visual representation of candidate locations globally

Comprehensive Data Model:-

Subject: candidate information such as names, cities, locations

Company: employer company information

Package: background verification package details

Order_Request: candidate background verification order details

Search: background verification order component details

Search_Status: order or component status codes and description

Quick Start

Step 1: Install dependencies

open folder in cmd and run command
>>pip3 install -r requirements.txt
>>python run_app.py   //test application deployment

Step 2: Set up environment variables
Create a .env file in the scripts folder with your Gemini API key
GEMINI_API_KEY=your_gemini_api_key_here

Step 3: Run the application
python run_app.py
The dashboard will automatically open in your browser at http://localhost:8000

Project Structure:-

myproject

data: SQLite database storage (DataSet_Hackathon.db)

frontend: frontend assets including dashboard.html and style.css

scripts: backend Python modules including api.py, enhanced_report_generator.py, main.py, call_api.py, validate_data.py

uploads: data source files such as DataSet_Hackathon.xlsx

requirements.txt: Python dependencies

run_app.py: application launcher

README.md: documentation file

API Endpoints

Dashboard Data

GET / → main dashboard page

GET /api/kpis → key performance indicators

GET /api/charts/verification_status → verification status chart data

GET /api/candidates/distribution → candidate distribution data

GET /api/map/locations → candidate locations for world map

GET /api/charts/timeframe → time-based chart data

AI Integration:-

POST /api/query → natural language query processing
Example input: {"query": "last 3 days stats"}

Usage Examples:-

Natural language queries you can try in AI chat:

last 3 days stats

last 1 month verification status

show me candidates from Irvine

what is the average turnaround time

Dashboard features:-

KPI cards with real-time metrics for candidates screened, clearance rates, turnaround times

Risk score shown as a circular progress indicator

Turnaround trend displayed with a line chart

Verification status shown as a stacked bar chart by month and status

World map with interactive candidate locations

Candidate list that scrolls with recent candidates

Data Validation

Run the validation script to check data integrity:
python scripts/validate_data.py

This will validate:-

Excel file structure and data

SQLite database integrity

API endpoint accessibility

Generate a comprehensive report

Troubleshooting

Common issues:-

No response from AI → check .env file, internet connection, and server logs

Database not loading → ensure Excel file exists in uploads folder and run validation script

Charts not rendering → check browser console for JavaScript errors, verify API endpoints, ensure Plotly.js loads

Server will not start → check port availability, dependencies, and Python version compatibility

Debug commands:-

Test Gemini API connection:
python -c "from scripts.call_api import call_gemini; print(call_gemini('Test'))"

Check database schema:
python -c "from scripts.enhanced_report_generator import get_db_schema; print(get_db_schema())"

Technology Stack:-

Backend: FastAPI, SQLite, Pandas
Frontend: HTML5, Tailwind CSS, Plotly.js, Font Awesome
AI: Google Gemini 2.0 Flash API
Data: Excel to SQLite conversion with automatic schema generation

Development Notes:-

The system automatically converts Excel data to SQLite on startup

AI queries are processed through Gemini API with intelligent response parsing

Charts are dynamically generated based on AI responses

The dashboard is fully responsive and works on mobile devices

All data processing is done server-side for security

License
This project is developed for hackathon purposes. Please ensure you have proper licensing for all dependencies and data sources.
=======
# Accurate-Dashboard
Accurate Dashboard
>>>>>>> b70b14af6b63f010b8a8cdeaae5427021055ed73
