# SQL Server Setup Guide for BUPRG Proposal Dashboard

## Prerequisites

- SQL Server 2019 or later (SQL Express is free)
- ODBC Driver 17 for SQL Server installed on your machine
- Sample data file: `data.csv` or Excel file

## Installation Steps

### 1. Download & Install SQL Server (if not already installed)

**Windows Option 1: SQL Server Express (Free)**
- Download: https://www.microsoft.com/en-us/sql-server/sql-server-downloads
- Choose "Express" edition
- During installation, keep default settings for Developer mode

**Windows Option 2: Using Docker**
```bash
docker run -e "ACCEPT_EULA=Y" -e "SA_PASSWORD=YourPassword123" `
  -p 1433:1433 `
  --name mssql `
  -d mcr.microsoft.com/mssql/server:2019-latest
```

### 2. Install ODBC Driver 17

**Windows:**
- Download: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
- Run the installer and select "Complete" installation
- Restart your computer after installation

**macOS:**
```bash
brew install microsoft-odbc-driver-mssql
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install odbcinst unixodbc-dev
curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add -
curl https://packages.microsoft.com/config/ubuntu/20.04/prod.list > /etc/apt/sources.list.d/mssql-release.list
apt-get update
apt-get install -y msodbcsql17
```

### 3. Create Database and Table

**Using SQL Server Management Studio (SSMS):**

```sql
-- Create database
CREATE DATABASE BUPRG_DB;
GO

-- Use the new database
USE BUPRG_DB;
GO

-- Create Proposals table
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
GO

-- Create index for common queries
CREATE INDEX idx_Status ON dbo.Proposals(Status);
CREATE INDEX idx_Location ON dbo.Proposals([Business Location]);
CREATE INDEX idx_BUPRG ON dbo.Proposals(BUPRG);
GO
```

### 4. Import Data from CSV

**Using SQL Server Management Studio:**

1. Right-click on database → Tasks → Import Data
2. Select "Flat File Source" and choose your `data.csv`
3. Map columns to the Proposals table
4. Complete the wizard

**Using Python:**

```python
import pandas as pd
from sqlalchemy import create_engine

# Read CSV
df = pd.read_csv('data.csv')

# Create connection
engine = create_engine('mssql+pyodbc://sa:YourPassword@localhost/BUPRG_DB?driver=ODBC+Driver+17+for+SQL+Server')

# Load data
df.to_sql('Proposals', engine, if_exists='replace', index=False)
print("Data imported successfully!")
```

### 5. Configure Streamlit App

Create `.streamlit/secrets.toml` in your project folder:

```toml
[sql_server]
server = "localhost"
database = "BUPRG_DB"
username = "sa"
password = "YourPassword123"
use_windows_auth = false
```

**For Windows Authentication (if applicable):**

```toml
[sql_server]
server = "localhost"
database = "BUPRG_DB"
use_windows_auth = true
```

### 6. Install Required Python Packages

```bash
pip install pyodbc sqlalchemy
```

### 7. Test Connection

```python
python
from db_config import SQLServerConnection

conn = SQLServerConnection(
    server="localhost",
    database="BUPRG_DB",
    username="sa",
    password="YourPassword123",
    use_windows_auth=False
)

if conn.test_connection():
    print("✅ Connection successful!")
else:
    print("❌ Connection failed!")
```

## Running the App

```bash
streamlit run app.py
```

## Troubleshooting

### "ODBC Driver 17 not found"
- Ensure ODBC Driver 17 is installed
- Verify installation: `odbcinst -j` (Linux/macOS) or check Programs in Windows

### "Connection refused"
- Verify SQL Server is running
- Check firewall settings on port 1433
- Ensure TCP/IP protocol is enabled in SQL Server

### "Login failed"
- Verify username and password in secrets.toml
- Ensure user has permissions on BUPRG_DB

### "Column 'XXX' does not exist"
- Verify table schema matches query in db_config.py
- Check column names and spelling (case-sensitive in some databases)

## References

- [SQL Server Download](https://www.microsoft.com/en-us/sql-server/sql-server-downloads)
- [ODBC Driver Download](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Streamlit Secrets](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)
