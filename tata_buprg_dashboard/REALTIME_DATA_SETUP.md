# Real-Time Data Access Setup Guide

## Overview
Your BUPRG Proposal Dashboard can fetch live data from either **SQL Server** or **Snowflake** instead of relying on the static Excel file. This guide walks you through the setup process.

---

## Option 1: SQL Server (Recommended for On-Premise)

### Prerequisites
- SQL Server instance running with BUPRG database
- SQL Server ODBC Driver 17 installed on your machine
- Database credentials

### Setup Steps

1. **Update `.streamlit/secrets.toml`:**
   ```toml
   [sql_server]
   server = "192.168.1.100"              # Your SQL Server hostname/IP
   database = "BUPRG_DB"                 # Database name
   username = "sa"                       # SQL login username
   password = "YourPassword123"          # SQL login password
   use_windows_auth = false              # Set to true for Windows Auth
   timeout = 30
   ```

2. **Alternative: Windows Authentication**
   If your SQL Server uses Windows Authentication:
   ```toml
   [sql_server]
   server = "your-sql-server"
   database = "BUPRG_DB"
   use_windows_auth = true               # Use Windows credentials
   timeout = 30
   ```

3. **Verify Database Table:**
   The app expects a table named `dbo.Proposals` with these columns:
   - SL, CEP, WRENCH, BUPRG, Proposal Description, KPI, Category
   - Business Area, Business Location, Status, Priority 1
   - CAF Category, KAM, Execution Agency, Linked Proposals
   - Proj Owner, Proj Mgr, Engg Mgr, Comm Mgr
   - Capex, FY27, FY28, FY29, FY30, Final Approver, Top 40

4. **Test Connection:**
   Run the dashboard and check the sidebar for data source confirmation.

---

## Option 2: Snowflake (Recommended for Cloud)

### Prerequisites
- Snowflake account with BUPRG database
- Snowflake user account with appropriate permissions
- Network access to Snowflake

### Setup Steps

1. **Uncomment and Update `.streamlit/secrets.toml`:**
   ```toml
   [snowflake]
   account = "xy12345.us-east-1"         # Your Snowflake account identifier
   user = "buprg_user"                   # Snowflake username
   password = "YourPassword123"          # Snowflake password
   database = "BUPRG_DATABASE"           # Database name in Snowflake
   schema = "PUBLIC"                     # Schema name
   warehouse = "COMPUTE_WH"              # Compute warehouse
   ```

2. **Find Your Account Identifier:**
   - Log in to Snowflake
   - Look at the URL: `https://xy12345.us-east-1.snowflakecomputing.com`
   - Extract: `xy12345.us-east-1`

3. **Verify Database Table:**
   The app expects a table named `PROPOSALS` with similar columns as SQL Server.

4. **Test Connection:**
   Run the dashboard and check the sidebar for data source confirmation.

---

## Data Load Priority

The app uses this priority order:
1. ❄️ **Snowflake** (if configured and accessible)
2. 📊 **SQL Server** (if configured and accessible)
3. 📄 **Excel Fallback** (2303_CEP_FY27-Mastersheet.xlsx)

---

## Key Features Unlocked with Real-Time Data

✅ **Live Updates:** Data refreshes every hour automatically  
✅ **Safety Proposals Filter:** Query proposals by category (including safety)  
✅ **Dynamic Insights:** AI can analyze current data and provide accurate recommendations  
✅ **Export Capabilities:** Download filtered datasets with real-time values  

---

## Troubleshooting

### "Connection failed" Error
- Verify SQL Server/Snowflake credentials
- Check network connectivity to the database
- Ensure database/table names are correct
- For SQL Server, confirm ODBC Driver 17 is installed

### Data Not Loading
- Check `.streamlit/secrets.toml` file syntax
- Ensure table names and column names match exactly
- Run database query manually to verify data exists
- Check Streamlit logs for detailed errors

### Performance Issues
- Data is cached for 1 hour, refresh manually if needed
- Consider adding database indexes on Status, Category, Location columns
- Reduce data scope in queries if dataset is very large

---

## Next Steps

1. **Choose your data source** (SQL Server or Snowflake)
2. **Update `.streamlit/secrets.toml`** with your credentials
3. **Restart the Streamlit app**
4. **Verify data loads** in the sidebar ("Data loaded from SQL Server" or "❄️ Loading data from Snowflake")
5. **Test the AI Analyst** - Ask for "List safety proposals above ₹10 Cr"

---

## Questions?

For detailed setup help, refer to:
- SQL Server: Check `db_config.py` for `SQLServerConnection` class
- Snowflake: Check `db_config.py` for `SnowflakeConnection` class
- Streamlit Secrets: https://docs.streamlit.io/streamlit-community-cloud/deploy-your-app/secrets-management
