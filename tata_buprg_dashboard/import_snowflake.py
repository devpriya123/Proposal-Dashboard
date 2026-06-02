"""
Import proposal data from Excel to Snowflake
"""

import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
import sys

def import_data_to_snowflake():
    """Import Excel data to Snowflake"""
    
    print("🔄 Reading Excel file...")
    try:
        df = pd.read_excel("2303_CEP_FY27-Mastersheet.xlsx", sheet_name="Master Sheet", header=1)
        print(f"✅ Read {len(df)} rows from Excel")
    except FileNotFoundError:
        print("❌ Excel file not found!")
        return False
    
    # Connect to Snowflake
    print("\n❄️ Connecting to Snowflake...")
    
    account = input("Enter Snowflake Account ID (e.g., xy12345.us-east-1): ").strip()
    user = input("Enter Snowflake Username: ").strip()
    password = input("Enter Snowflake Password: ").strip()
    
    try:
        conn = snowflake.connector.connect(
            account=account,
            user=user,
            password=password,
            warehouse="COMPUTE_WH",
            database="BUPRG_DB",
            schema="PUBLIC"
        )
        print("✅ Connected to Snowflake")
    except Exception as e:
        print(f"❌ Connection failed: {str(e)}")
        return False
    
    # Create table
    print("\n📊 Creating PROPOSALS table...")
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS PROPOSALS (
                SL INT,
                CEP VARCHAR,
                WRENCH VARCHAR,
                BUPRG VARCHAR,
                "Proposal Description" VARCHAR,
                KPI VARCHAR,
                Category VARCHAR,
                "Business Area" VARCHAR,
                "Business Location" VARCHAR,
                Status VARCHAR,
                "Priority 1" VARCHAR,
                "CAF Category" VARCHAR,
                KAM VARCHAR,
                "Execution Agency" VARCHAR,
                "Linked Proposals" VARCHAR,
                "Proj Owner" VARCHAR,
                "Proj Mgr" VARCHAR,
                "Engg Mgr" VARCHAR,
                "Comm Mgr" VARCHAR,
                Capex DECIMAL(10,2),
                FY27 DECIMAL(10,2),
                FY28 DECIMAL(10,2),
                FY29 DECIMAL(10,2),
                FY30 DECIMAL(10,2),
                "Final Approver" VARCHAR,
                "Top 40" VARCHAR
            )
        """)
        print("✅ Table created/verified")
    except Exception as e:
        print(f"⚠️  Table creation note: {str(e)}")
    
    # Clean and prepare data
    print("\n🧹 Cleaning data...")
    df = df.dropna(subset=["Status"])
    
    # Rename columns to match table
    num_cols = {
        "Capex \n(Rs. Cr)": "Capex",
        "FY-27 ": "FY27",
        "FY-28": "FY28",
        "FY-29": "FY29",
        "FY-30 Beyond": "FY30"
    }
    df = df.rename(columns=num_cols)
    
    # Convert numeric columns
    for col in ["Capex", "FY27", "FY28", "FY29", "FY30"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    
    print(f"✅ Cleaned {len(df)} rows")
    
    # Write to Snowflake
    print("\n📤 Writing data to Snowflake...")
    try:
        success, nrows, nchunks, _ = write_pandas(conn, df, "PROPOSALS", auto_create_table=False)
        print(f"✅ Inserted {nrows} rows successfully!")
    except Exception as e:
        print(f"❌ Insert failed: {str(e)}")
        return False
    
    conn.close()
    print("\n✨ Import complete!")
    return True

if __name__ == "__main__":
    success = import_data_to_snowflake()
    sys.exit(0 if success else 1)
