# Accurate Background Dashboard 🚀

A comprehensive background verification system with dynamic report generation, interactive visualizations, and natural language query processing powered by Gemini AI, built for the hackathon prototype.

## Features ✨

### 📊 Dynamic Report Generation
- **Multiple Time Frames**: Supports data visualization based on available data (last 3 days, last 1 month, etc.)
- **Interactive Visualizations**: Bar charts, line charts, pie charts, and trend analysis
- **Real-time Statistics**: Orders, searches, and candidate metrics with live updates

### 🤖 Natural Language Processing
- **Gemini 2.0 Flash Integration**: Ask questions in natural language like "last 3 days stats"
- **Smart Query Processing**: Generates SQL queries or direct responses automatically
- **Contextual Responses**: Adapts to data queries or general questions about the system

### 📈 Interactive Dashboard
- **Modern UI**: Dark theme with Tailwind CSS and responsive design
- **Real-time Updates**: Dynamic KPIs and charts that refresh automatically
- **AI Chat**: Interactive query input with dynamic chart rendering
- **World Map**: Visual representation of candidate locations globally

### 🗄️ Comprehensive Data Model
- **Subject**: Candidate Information (names, cities, locations)
- **Company**: Employer Company Information
- **Package**: Background Verification Package Details
- **Order_Request**: Candidate Background Verification Order Details
- **Search**: Background Verification Order - Component Details
- **Search_Status**: Order/Component Status Codes and Description

## Quick Start 🏃‍♂️

### 1. Install Dependencies
```bash
### 2. Set Up Environment Variables
Create a `.env` file in the `scripts` folder with your Gemini API key:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Run the Application
```bash
python run_app.py
```

The dashboard will automatically open in your browser at `http://localhost:8000`

## Project Structure 📁

```
myproject/
├── data/                          # SQLite database storage
│   └── DataSet_Hackathon.db
├── frontend/                      # Frontend assets
│   ├── dashboard.html            # Main dashboard interface
│   └── style.css                 # Custom styling
├── scripts/                       # Backend Python modules
│   ├── api.py                    # FastAPI application
│   ├── enhanced_report_generator.py  # Database operations
│   ├── main.py                   # AI query processing
│   ├── call_api.py               # Gemini API integration
│   └── validate_data.py          # Data validation script
├── uploads/                       # Data source files
│   └── DataSet_Hackathon.xlsx   # Excel data source
├── requirements.txt              # Python dependencies
├── run_app.py                    # Application launcher
└── README.md                     # This file
```

## API Endpoints 🌐

### Dashboard Data
- `GET /` - Main dashboard page
- `GET /api/kpis` - Key Performance Indicators
- `GET /api/charts/verification_status` - Verification status chart data
- `GET /api/candidates/distribution` - Candidate distribution data
- `GET /api/map/locations` - Candidate locations for world map
- `GET /api/charts/timeframe` - Time-based chart data

### AI Integration
- `POST /api/query` - Natural language query processing
  ```json
  {
    "query": "last 3 days stats"
  }
  ```

## Usage Examples 💡

### Natural Language Queries
Try these example queries in the AI chat:
- "last 3 days stats"
- "last 1 month verification status"
- "show me candidates from Irvine"
- "what's the average turnaround time?"

### Dashboard Features
- **KPI Cards**: Real-time metrics for candidates screened, clearance rates, turnaround times
- **Risk Score**: Circular progress indicator showing overall risk assessment
- **Turnaround Trend**: Line chart showing processing times over time
- **Verification Status**: Stacked bar chart by month and status
- **World Map**: Interactive map showing candidate locations
- **Candidate List**: Scrollable list of recent candidates

## Data Validation 🔍

Run the validation script to check data integrity:
```bash
python scripts/validate_data.py
```

This will validate:
- Excel file structure and data
- SQLite database integrity
- API endpoint accessibility
- Generate a comprehensive report

## Troubleshooting 🛠️

### Common Issues

1. **"No response from AI"**
   - Check your `.env` file has the correct `GEMINI_API_KEY`
   - Verify internet connection
   - Check server logs for API errors

2. **Database not loading**
   - Ensure `DataSet_Hackathon.xlsx` is in the `uploads/` folder
   - Check file permissions
   - Run validation script to diagnose issues

3. **Charts not rendering**
   - Check browser console for JavaScript errors
   - Verify API endpoints are responding
   - Ensure Plotly.js is loading correctly

4. **Server won't start**
   - Check if port 8000 is available
   - Verify all dependencies are installed
   - Check Python version compatibility

### Debug Commands

Test Gemini API connection:
```bash
python -c "from scripts.call_api import call_gemini; print(call_gemini('Test'))"
```

Check database schema:
```bash
python -c "from scripts.enhanced_report_generator import get_db_schema; print(get_db_schema())"
```

## Technology Stack 🛠️

- **Backend**: FastAPI, SQLite, Pandas
- **Frontend**: HTML5, Tailwind CSS, Plotly.js, Font Awesome
- **AI**: Google Gemini 2.0 Flash API
- **Data**: Excel to SQLite conversion with automatic schema generation

## Development Notes 📝

- The system automatically converts Excel data to SQLite on startup
- AI queries are processed through Gemini API with intelligent response parsing
- Charts are dynamically generated based on AI responses
- The dashboard is fully responsive and works on mobile devices
- All data processing is done server-side for security

## License 📄

This project is developed for hackathon purposes. Please ensure you have proper licensing for all dependencies and data sources.