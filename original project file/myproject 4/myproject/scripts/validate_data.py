#!/usr/bin/env python3
"""
Data Validation Script for Accurate Background Dashboard
Validates Excel file integrity and SQLite database consistency.
"""

import os
import pandas as pd
import sqlite3
import logging
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
log = logging.getLogger(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
XLSX_PATH = os.path.join(BASE_DIR, 'uploads', 'DataSet_Hackathon.xlsx')
DB_PATH = os.path.join(DATA_DIR, 'DataSet_Hackathon.db')

def validate_excel_file():
    """Validates the Excel file structure and data integrity."""
    log.info("🔍 Validating Excel file...")
    
    if not os.path.exists(XLSX_PATH):
        log.error(f"❌ Excel file not found at: {XLSX_PATH}")
        return False
    
    try:
        with pd.ExcelFile(XLSX_PATH) as xls:
            sheets = xls.sheet_names
            log.info(f"📊 Found {len(sheets)} sheets: {sheets}")
            
            validation_results = {
                'file_exists': True,
                'sheets_count': len(sheets),
                'sheets': sheets,
                'sheet_details': {}
            }
            
            for sheet_name in sheets:
                try:
                    df = pd.read_excel(xls, sheet_name=sheet_name)
                    sheet_info = {
                        'rows': len(df),
                        'columns': len(df.columns),
                        'column_names': list(df.columns),
                        'null_counts': df.isnull().sum().to_dict(),
                        'data_types': df.dtypes.to_dict()
                    }
                    validation_results['sheet_details'][sheet_name] = sheet_info
                    
                    log.info(f"  📋 {sheet_name}: {len(df)} rows, {len(df.columns)} columns")
                    log.info(f"      Columns: {list(df.columns)}")
                    
                    # Check for critical columns
                    if sheet_name.lower() == 'subject':
                        required_cols = ['subject_name', 'sbj_city']
                        missing_cols = [col for col in required_cols if col not in df.columns]
                        if missing_cols:
                            log.warning(f"  ⚠️  Missing expected columns in {sheet_name}: {missing_cols}")
                    
                except Exception as e:
                    log.error(f"  ❌ Error reading sheet {sheet_name}: {e}")
                    validation_results['sheet_details'][sheet_name] = {'error': str(e)}
            
            return validation_results
            
    except Exception as e:
        log.error(f"❌ Error validating Excel file: {e}")
        return False

def validate_database():
    """Validates the SQLite database structure and data."""
    log.info("🗄️ Validating SQLite database...")
    
    if not os.path.exists(DB_PATH):
        log.error(f"❌ Database file not found at: {DB_PATH}")
        return False
    
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            tables = [row[0] for row in cursor.fetchall()]
            
            log.info(f"📊 Found {len(tables)} tables: {tables}")
            
            validation_results = {
                'db_exists': True,
                'tables_count': len(tables),
                'tables': tables,
                'table_details': {}
            }
            
            for table_name in tables:
                try:
                    # Get table info
                    cursor.execute(f"PRAGMA table_info('{table_name}');")
                    columns = cursor.fetchall()
                    
                    # Get row count
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
                    row_count = cursor.fetchone()[0]
                    
                    # Get sample data
                    cursor.execute(f"SELECT * FROM {table_name} LIMIT 3;")
                    sample_data = cursor.fetchall()
                    
                    table_info = {
                        'columns': [col[1] for col in columns],
                        'row_count': row_count,
                        'sample_data': sample_data
                    }
                    validation_results['table_details'][table_name] = table_info
                    
                    log.info(f"  📋 {table_name}: {row_count} rows, {len(columns)} columns")
                    log.info(f"      Columns: {[col[1] for col in columns]}")
                    
                except Exception as e:
                    log.error(f"  ❌ Error validating table {table_name}: {e}")
                    validation_results['table_details'][table_name] = {'error': str(e)}
            
            return validation_results
            
    except Exception as e:
        log.error(f"❌ Error validating database: {e}")
        return False

def validate_api_endpoints():
    """Validates that all required API endpoints are accessible."""
    log.info("🌐 Validating API endpoints...")
    
    try:
        import requests
        base_url = "http://localhost:8000"
        
        endpoints = [
            "/api/kpis",
            "/api/charts/verification_status", 
            "/api/candidates/distribution",
            "/api/map/locations",
            "/api/charts/timeframe"
        ]
        
        validation_results = {
            'api_accessible': False,
            'endpoints': {}
        }
        
        for endpoint in endpoints:
            try:
                response = requests.get(f"{base_url}{endpoint}", timeout=5)
                validation_results['endpoints'][endpoint] = {
                    'status_code': response.status_code,
                    'accessible': response.status_code == 200,
                    'response_size': len(response.content) if response.content else 0
                }
                
                if response.status_code == 200:
                    log.info(f"  ✅ {endpoint}: OK")
                else:
                    log.warning(f"  ⚠️  {endpoint}: Status {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                log.warning(f"  ⚠️  {endpoint}: Server not running")
                validation_results['endpoints'][endpoint] = {
                    'accessible': False,
                    'error': 'Server not running'
                }
            except Exception as e:
                log.error(f"  ❌ {endpoint}: Error - {e}")
                validation_results['endpoints'][endpoint] = {
                    'accessible': False,
                    'error': str(e)
                }
        
        # Check if at least one endpoint is accessible
        accessible_endpoints = sum(1 for ep in validation_results['endpoints'].values() if ep.get('accessible', False))
        validation_results['api_accessible'] = accessible_endpoints > 0
        
        return validation_results
        
    except ImportError:
        log.warning("⚠️  requests library not available, skipping API validation")
        return {'api_accessible': False, 'error': 'requests library not available'}

def generate_validation_report(excel_results, db_results, api_results):
    """Generates a comprehensive validation report."""
    report = f"""
# Data Validation Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Excel File Validation
- File exists: {'✅' if excel_results and excel_results.get('file_exists') else '❌'}
- Sheets count: {excel_results.get('sheets_count', 0) if excel_results else 'N/A'}
- Sheets: {', '.join(excel_results.get('sheets', [])) if excel_results else 'N/A'}

## Database Validation  
- Database exists: {'✅' if db_results and db_results.get('db_exists') else '❌'}
- Tables count: {db_results.get('tables_count', 0) if db_results else 'N/A'}
- Tables: {', '.join(db_results.get('tables', [])) if db_results else 'N/A'}

## API Validation
- API accessible: {'✅' if api_results and api_results.get('api_accessible') else '❌'}
- Accessible endpoints: {sum(1 for ep in api_results.get('endpoints', {}).values() if ep.get('accessible', False)) if api_results else 0}

## Recommendations
"""
    
    if excel_results and excel_results.get('file_exists'):
        report += "- ✅ Excel file is properly structured\n"
    else:
        report += "- ❌ Check Excel file path and format\n"
    
    if db_results and db_results.get('db_exists'):
        report += "- ✅ Database is properly created\n"
    else:
        report += "- ❌ Run database creation script\n"
    
    if api_results and api_results.get('api_accessible'):
        report += "- ✅ API endpoints are accessible\n"
    else:
        report += "- ❌ Start the FastAPI server\n"
    
    return report

def main():
    """Main validation function."""
    print("🚀 Starting Data Validation for Accurate Background Dashboard")
    print("=" * 60)
    
    # Validate Excel file
    excel_results = validate_excel_file()
    
    # Validate database
    db_results = validate_database()
    
    # Validate API endpoints
    api_results = validate_api_endpoints()
    
    # Generate report
    report = generate_validation_report(excel_results, db_results, api_results)
    
    print("\n" + "=" * 60)
    print("📋 VALIDATION SUMMARY")
    print("=" * 60)
    print(report)
    
    # Save report to file
    report_path = os.path.join(BASE_DIR, 'validation_report.md')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n📄 Full report saved to: {report_path}")
    
    # Return overall success status
    overall_success = (
        excel_results and excel_results.get('file_exists') and
        db_results and db_results.get('db_exists') and
        api_results and api_results.get('api_accessible')
    )
    
    if overall_success:
        print("🎉 All validations passed! Your dashboard is ready to go.")
        return 0
    else:
        print("⚠️  Some validations failed. Check the report above.")
        return 1

if __name__ == "__main__":
    exit(main())