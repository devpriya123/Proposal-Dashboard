"""
Data Import Script - Import proposals from CSV to SQL Server
Usage: python import_data.py
"""

import pandas as pd
import os
import sys
from sqlalchemy import create_engine, text
from db_config import SQLServerConnection

def import_from_csv_to_sql(csv_file: str, server: str, database: str, username: str, password: str, use_windows_auth: bool = False):
    """
    Import CSV data to SQL Server Proposals table
    
    Args:
        csv_file: Path to CSV file
        server: SQL Server hostname
        database: Database name
        username: SQL login username
        password: SQL login password
        use_windows_auth: Use Windows Authentication
    """
    
    print(f"📂 Reading CSV file: {csv_file}")
    
    # Read CSV
    try:
        df = pd.read_csv(csv_file)
        print(f"✅ Loaded {len(df)} rows from CSV")
    except FileNotFoundError:
        print(f"❌ File not found: {csv_file}")
        return False
    except Exception as e:
        print(f"❌ Error reading CSV: {str(e)}")
        return False
    
    # Clean column names - remove spaces and special characters
    df.columns = df.columns.str.strip()
    
    print(f"📊 Columns found: {list(df.columns)}")
    
    # Create connection
    try:
        conn = SQLServerConnection(
            server=server,
            database=database,
            username=username,
            password=password,
            use_windows_auth=use_windows_auth
        )
        
        print("🔌 Testing connection...")
        if not conn.test_connection():
            print("❌ Failed to connect to SQL Server")
            return False
        
        print("✅ Connection successful")
        
        # Get engine
        engine = conn.get_engine()
        if engine is None:
            return False
        
        # Drop existing table if exists
        print("🗑️  Checking for existing table...")
        with engine.connect() as connection:
            connection.execute(text("DROP TABLE IF EXISTS dbo.Proposals"))
            connection.commit()
        
        # Create table from DataFrame
        print("📝 Creating table schema...")
        df.to_sql('Proposals', engine, schema='dbo', if_exists='replace', index=False)
        
        print(f"✅ Successfully imported {len(df)} proposals to SQL Server")
        print(f"   Database: {database}")
        print(f"   Table: dbo.Proposals")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during import: {str(e)}")
        return False


def import_from_excel_to_sql(excel_file: str, sheet_name: str, server: str, database: str, username: str, password: str, use_windows_auth: bool = False):
    """
    Import Excel data to SQL Server Proposals table
    
    Args:
        excel_file: Path to Excel file
        sheet_name: Sheet name to import
        server: SQL Server hostname
        database: Database name
        username: SQL login username
        password: SQL login password
        use_windows_auth: Use Windows Authentication
    """
    
    print(f"📂 Reading Excel file: {excel_file}")
    
    # Read Excel
    try:
        df = pd.read_excel(excel_file, sheet_name=sheet_name)
        print(f"✅ Loaded {len(df)} rows from Excel sheet '{sheet_name}'")
    except FileNotFoundError:
        print(f"❌ File not found: {excel_file}")
        return False
    except Exception as e:
        print(f"❌ Error reading Excel: {str(e)}")
        return False
    
    # Clean column names
    df.columns = df.columns.str.strip()
    df = df.dropna(subset=["Status"], how='all')  # Remove completely empty rows
    
    print(f"📊 Columns found: {list(df.columns)}")
    
    # Create connection
    try:
        conn = SQLServerConnection(
            server=server,
            database=database,
            username=username,
            password=password,
            use_windows_auth=use_windows_auth
        )
        
        print("🔌 Testing connection...")
        if not conn.test_connection():
            print("❌ Failed to connect to SQL Server")
            return False
        
        print("✅ Connection successful")
        
        # Get engine
        engine = conn.get_engine()
        if engine is None:
            return False
        
        # Drop existing table if exists
        print("🗑️  Checking for existing table...")
        with engine.connect() as connection:
            connection.execute(text("DROP TABLE IF EXISTS dbo.Proposals"))
            connection.commit()
        
        # Create table from DataFrame
        print("📝 Creating table schema...")
        df.to_sql('Proposals', engine, schema='dbo', if_exists='replace', index=False)
        
        print(f"✅ Successfully imported {len(df)} proposals to SQL Server")
        print(f"   Database: {database}")
        print(f"   Table: dbo.Proposals")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during import: {str(e)}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("BUPRG Proposal Dashboard - Data Import Tool")
    print("=" * 60)
    
    # Configuration
    SERVER = "localhost"
    DATABASE = "BUPRG_DB"
    USERNAME = "sa"
    PASSWORD = "YourPassword123"  # Change this to your SQL password
    USE_WINDOWS_AUTH = False
    
    # Try to load from CSV first
    csv_path = "data.csv"
    excel_path = "2303_CEP_FY27-Mastersheet.xlsx"
    
    if os.path.exists(csv_path):
        print(f"\n📋 CSV file found: {csv_path}")
        success = import_from_csv_to_sql(csv_path, SERVER, DATABASE, USERNAME, PASSWORD, USE_WINDOWS_AUTH)
    elif os.path.exists(excel_path):
        print(f"\n📋 Excel file found: {excel_path}")
        success = import_from_excel_to_sql(excel_path, "Master Sheet", SERVER, DATABASE, USERNAME, PASSWORD, USE_WINDOWS_AUTH)
    else:
        print(f"\n❌ No data file found. Looking for:")
        print(f"   - {csv_path}")
        print(f"   - {excel_path}")
        success = False
    
    print("=" * 60)
    
    if success:
        print("\n✅ Data import completed successfully!")
        print("\n📝 Next steps:")
        print("   1. Update .streamlit/secrets.toml with your SQL Server details")
        print("   2. Run: streamlit run app.py")
    else:
        print("\n❌ Data import failed. Check the errors above.")
        print("\n💡 Troubleshooting:")
        print("   1. Verify SQL Server is running")
        print("   2. Check username and password")
        print("   3. Ensure ODBC Driver 17 is installed")
        print("   4. See SQL_SETUP_GUIDE.md for detailed instructions")
    
    sys.exit(0 if success else 1)
