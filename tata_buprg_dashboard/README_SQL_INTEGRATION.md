# 🏭 BUPRG Proposal Dashboard - SQL Server Integration Guide

## Overview

The BUPRG Proposal Dashboard has been updated to connect to **SQL Server** instead of relying solely on Excel files. This enables:

- ✅ Real-time data from SQL Server database
- ✅ Better performance and scalability
- ✅ Multi-user access
- ✅ Automatic data refresh
- ✅ Excel fallback if SQL is unavailable

## 📋 Quick Start (3 Steps)

### Step 1: Install SQL Server & ODBC Driver

**Windows:**
1. Download [SQL Server Express](https://www.microsoft.com/en-us/sql-server/sql-server-downloads) (free)
2. Download [ODBC Driver 17](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
3. Run both installers and restart your computer

**macOS:**
```bash
brew install microsoft-odbc-driver-mssql
```

**Linux (Ubuntu):**
```bash
sudo apt-get install unixodbc-dev
curl https://packages.microsoft.com/keys/microsoft.asc | sudo apt-key add -
sudo apt-get update && sudo apt-get install msodbcsql17
```

### Step 2: Create Database and Import Data

**Option A: Using import_data.py (Recommended)**

```bash
# Edit import_data.py and update these variables:
# SERVER = "localhost"
# DATABASE = "BUPRG_DB"
# USERNAME = "sa"
# PASSWORD = "YourPassword"  # Your SQL Server password

python import_data.py
```

**Option B: Manual SQL Setup**

See [SQL_SETUP_GUIDE.md](SQL_SETUP_GUIDE.md) for step-by-step instructions.

### Step 3: Configure Streamlit App

Create `.streamlit/secrets.toml` in the project root:

```toml
[sql_server]
server = "localhost"
database = "BUPRG_DB"
username = "sa"
password = "YourPassword123"
use_windows_auth = false
```

**For Windows Authentication:**
```toml
[sql_server]
server = "localhost"
database = "BUPRG_DB"
use_windows_auth = true
```

## ▶️ Running the App

```bash
streamlit run app.py
```

The app will:
1. Try to connect to SQL Server
2. Load data from database
3. Fall back to Excel file if SQL connection fails
4. Display a message indicating the data source

## 📁 Project Structure

```
tata_buprg_dashboard/
├── app.py                      # Main Streamlit app
├── db_config.py               # SQL Server connection handler
├── import_data.py             # Data import script
├── requirements.txt           # Python dependencies
├── SQL_SETUP_GUIDE.md        # Detailed SQL setup instructions
├── README_SQL_INTEGRATION.md  # This file
├── data.csv                   # Sample data (CSV format)
├── 2303_CEP_FY27-Mastersheet.xlsx  # Sample data (Excel format)
└── .streamlit/
    └── secrets.toml.example   # Example secrets configuration
```

## 🔧 Files Modified/Created

### New Files:
- **db_config.py** - SQL Server connection manager
- **import_data.py** - Data import utility
- **SQL_SETUP_GUIDE.md** - Detailed SQL setup guide
- **.streamlit/secrets.toml.example** - Secrets template

### Updated Files:
- **app.py** - Added SQL Server connectivity with Excel fallback
- **requirements.txt** - Added `pyodbc` and `sqlalchemy`

## 🌐 SQL Server Requirements

### Supported Versions:
- SQL Server 2019 or later
- SQL Server Express (Free)
- Azure SQL Database
- SQL Server on Docker

### Database Schema:

The app expects a table named `dbo.Proposals` with these columns:

```sql
CREATE TABLE dbo.Proposals (
    SL INT PRIMARY KEY,
    CEP NVARCHAR(50),
    WRENCH NVARCHAR(50),
    BUPRG NVARCHAR(255),
    [Proposal Description] NVARCHAR(MAX),
    KPI NVARCHAR(255),
    Category NVARCHAR(255),
    [Business Area] NVARCHAR(255),
    [Business Location] NVARCHAR(255),
    Status NVARCHAR(100),
    [Priority 1] NVARCHAR(50),
    [CAF Category] NVARCHAR(255),
    KAM NVARCHAR(100),
    [Execution Agency] NVARCHAR(255),
    [Linked Proposals] NVARCHAR(MAX),
    [Proj Owner] NVARCHAR(100),
    [Proj Mgr] NVARCHAR(100),
    [Engg Mgr] NVARCHAR(100),
    [Comm Mgr] NVARCHAR(100),
    Capex DECIMAL(10, 2),
    FY27 DECIMAL(10, 2),
    FY28 DECIMAL(10, 2),
    FY29 DECIMAL(10, 2),
    FY30 DECIMAL(10, 2),
    [Final Approver] NVARCHAR(255),
    [Top 40] NVARCHAR(50)
);
```

## 🚀 Advanced Configuration

### Using Different SQL Server Instance:

```toml
[sql_server]
server = "192.168.1.100"  # Remote server IP
database = "BUPRG_DB"
username = "sqluser"
password = "SecurePassword"
use_windows_auth = false
```

### Using SQL Server on Azure:

```toml
[sql_server]
server = "myserver.database.windows.net"
database = "BUPRG_DB"
username = "sqladmin@myserver"
password = "Azure_Password123"
use_windows_auth = false
```

### Using Docker:

```bash
# Start SQL Server in Docker
docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=Password123" \
  -p 1433:1433 \
  -d mcr.microsoft.com/mssql/server:2019-latest
```

Then use in secrets.toml:
```toml
[sql_server]
server = "localhost"
database = "BUPRG_DB"
username = "sa"
password = "Password123"
use_windows_auth = false
```

## 🔍 Troubleshooting

### Connection Issues

**Error: "ODBC Driver 17 not found"**
- Install ODBC Driver 17: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
- Verify installation with `odbcinst -j` (Linux/macOS)

**Error: "Login failed for user 'sa'"**
- Verify username and password in `secrets.toml`
- Ensure SQL Server authentication is enabled
- Check user permissions on the database

**Error: "Connection refused"**
- Verify SQL Server is running
- Check firewall settings on port 1433
- Ensure TCP/IP protocol is enabled in SQL Server Configuration Manager

**Error: "Table or object name 'Proposals' doesn't exist"**
- Run `python import_data.py` to create and populate the table
- Or manually import data using SQL Server Management Studio

### Performance Issues

**Slow initial load:**
- The app caches data for 1 hour (configurable in `db_config.py`)
- Add database indexes for frequently filtered columns:
  ```sql
  CREATE INDEX idx_Status ON dbo.Proposals(Status);
  CREATE INDEX idx_Location ON dbo.Proposals([Business Location]);
  ```

## 📊 Data Import Options

### From CSV:
```bash
python import_data.py
```

### From Excel:
```bash
# Edit import_data.py and change file path
# Then run:
python import_data.py
```

### Manual SQL Import:
See [SQL_SETUP_GUIDE.md](SQL_SETUP_GUIDE.md) for SSMS import wizard instructions.

## 🔐 Security Best Practices

1. **Never commit secrets.toml to version control**
   - Add to `.gitignore`
   - Use `.streamlit/secrets.toml.example` for template

2. **Use Windows Authentication when possible**
   - More secure than SQL passwords
   - Set `use_windows_auth = true` in secrets.toml

3. **For Production:**
   - Use Azure Key Vault or similar for credentials
   - Use connection pooling
   - Enable encryption on network connections

4. **Database User Permissions:**
   ```sql
   -- Create limited user for app (not SA)
   CREATE USER app_user WITH PASSWORD = 'StrongPassword123';
   GRANT SELECT, INSERT, UPDATE ON dbo.Proposals TO app_user;
   ```

## 📈 Next Steps

1. ✅ Set up SQL Server
2. ✅ Import proposal data
3. ✅ Configure `secrets.toml`
4. ✅ Run `streamlit run app.py`
5. 📊 Access at http://localhost:8501
6. 🎨 Customize dashboard as needed
7. 🚀 Deploy to production

## 💡 Common Tasks

### Update Data in SQL Server:

```python
from db_config import SQLServerConnection
import pandas as pd

conn = SQLServerConnection(...)
df = pd.read_csv('new_data.csv')
engine = conn.get_engine()
df.to_sql('Proposals', engine, if_exists='replace', index=False)
```

### Query Data Directly:

```python
from db_config import SQLServerConnection

conn = SQLServerConnection(...)
engine = conn.get_engine()
result = pd.read_sql("SELECT * FROM dbo.Proposals WHERE Status='Approved'", engine)
```

### Schedule Data Refresh:

Use Windows Task Scheduler or similar to run `python import_data.py` periodically.

## 📚 Resources

- [SQL Server Documentation](https://learn.microsoft.com/en-us/sql/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Streamlit Secrets Management](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)
- [ODBC Driver for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/microsoft-odbc-driver-for-sql-server)

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review [SQL_SETUP_GUIDE.md](SQL_SETUP_GUIDE.md)
3. Check application logs in terminal
4. Verify database connection with `python import_data.py`

---

**Last Updated:** May 2026  
**Version:** 1.0 with SQL Server Integration
