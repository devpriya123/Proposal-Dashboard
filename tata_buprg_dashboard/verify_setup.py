"""
Setup Verification Script - Check if all dependencies and SQL Server are ready
"""

import sys
import subprocess
from pathlib import Path

def check_module(module_name: str, import_name: str = None) -> bool:
    """Check if a Python module is installed"""
    if import_name is None:
        import_name = module_name
    
    try:
        __import__(import_name)
        print(f"✅ {module_name:<20} - Installed")
        return True
    except ImportError:
        print(f"❌ {module_name:<20} - Not installed")
        return False

def check_odbc_driver() -> bool:
    """Check if ODBC Driver 17 is installed"""
    try:
        import pyodbc
        drivers = pyodbc.drivers()
        
        if any('17' in driver for driver in drivers):
            print(f"✅ {'ODBC Driver 17':<20} - Installed")
            return True
        else:
            print(f"❌ {'ODBC Driver 17':<20} - Not found (installed drivers: {', '.join(drivers)})")
            return False
    except Exception as e:
        print(f"❌ {'ODBC Driver 17':<20} - Error checking: {str(e)}")
        return False

def check_sql_connection() -> bool:
    """Try to connect to SQL Server"""
    try:
        import streamlit as st
        from db_config import get_sql_connection_from_config
        
        conn = get_sql_connection_from_config()
        if conn and conn.test_connection():
            print(f"✅ {'SQL Server Connection':<20} - Connected")
            return True
        else:
            print(f"⚠️ {'SQL Server Connection':<20} - Not configured (will use Excel fallback)")
            return False
    except Exception as e:
        print(f"⚠️ {'SQL Server Connection':<20} - Not available: {str(e)}")
        return False

def check_files() -> bool:
    """Check if required files exist"""
    files_to_check = [
        'app.py',
        'db_config.py',
        'import_data.py',
        'requirements.txt',
        'SQL_SETUP_GUIDE.md',
    ]
    
    data_files = [
        'data.csv',
        '2303_CEP_FY27-Mastersheet.xlsx',
    ]
    
    all_ok = True
    
    # Check required files
    for file in files_to_check:
        if Path(file).exists():
            print(f"✅ {file:<30} - Found")
        else:
            print(f"❌ {file:<30} - Not found")
            all_ok = False
    
    # Check data files
    has_data = False
    for file in data_files:
        if Path(file).exists():
            print(f"✅ {file:<30} - Found")
            has_data = True
        else:
            print(f"⚠️ {file:<30} - Not found")
    
    if not has_data:
        print("⚠️ No data files found (CSV or Excel). Run python import_data.py when ready.")
    
    return all_ok

def print_header():
    print("\n" + "="*60)
    print("BUPRG Dashboard - Setup Verification")
    print("="*60 + "\n")

def print_recommendations():
    print("\n" + "="*60)
    print("Next Steps:")
    print("="*60)
    print("""
1. ✅ Python Packages
   All required packages are installed. Great!

2. 🗄️  SQL Server Setup
   Option A (Recommended): 
     - Download SQL Server Express: https://microsoft.com/sql-server/sql-server-downloads
     - Download ODBC Driver 17: https://microsoft.com/sql-driver
     - See SQL_SETUP_GUIDE.md for detailed instructions
   
   Option B (Docker):
     - docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=Password123" \\
       -p 1433:1433 -d mcr.microsoft.com/mssql/server:2019-latest

3. 📤 Import Data
   - Run: python import_data.py
   - Or follow SQL_SETUP_GUIDE.md for manual import

4. 🔐 Configure Secrets
   - Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml
   - Update with your SQL Server details

5. ▶️  Run the App
   - streamlit run app.py
   - Open http://localhost:8501
    """)
    print("="*60 + "\n")

if __name__ == "__main__":
    print_header()
    
    print("📦 Python Packages:")
    print("-" * 60)
    packages_ok = True
    packages_ok &= check_module("streamlit")
    packages_ok &= check_module("pandas")
    packages_ok &= check_module("plotly")
    packages_ok &= check_module("sqlalchemy")
    packages_ok &= check_module("pyodbc")
    packages_ok &= check_module("groq")
    
    print("\n🛠️  System Components:")
    print("-" * 60)
    odbc_ok = check_odbc_driver()
    sql_ok = check_sql_connection()
    
    print("\n📁 Project Files:")
    print("-" * 60)
    files_ok = check_files()
    
    # Summary
    print("\n" + "="*60)
    print("✅ Summary:")
    print("="*60)
    
    if packages_ok:
        print("✅ All Python packages installed")
    else:
        print("❌ Some packages are missing. Run: pip install -r requirements.txt")
    
    if odbc_ok:
        print("✅ ODBC Driver 17 is installed")
    else:
        print("⚠️  ODBC Driver 17 not found. Download from Microsoft.")
    
    if sql_ok:
        print("✅ SQL Server is configured and connected")
    else:
        print("⚠️  SQL Server not configured. Will use Excel fallback.")
    
    if files_ok:
        print("✅ All project files are present")
    else:
        print("⚠️  Some files are missing")
    
    print_recommendations()
    
    # Exit status
    sys.exit(0 if packages_ok and files_ok else 1)
