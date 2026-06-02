# SQL Server Integration Architecture

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    User Browser                             │
│              (http://localhost:8501)                         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                 Streamlit App                               │
│                   (app.py)                                  │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Data Loading Logic:                                  │ │
│  │  1. Try SQL Server first                              │ │
│  │  2. Fallback to Excel if SQL unavailable             │ │
│  │  3. Cache data for 1 hour                            │ │
│  └───────────────────────────────────────────────────────┘ │
└──┬────────────────────────────┬────────────────────────────┘
   │                            │
   ▼ (Primary)                  ▼ (Fallback)
┌──────────────────────┐    ┌──────────────────────┐
│   SQL Server 2019+   │    │   Excel File         │
│   (db_config.py)     │    │ (Excel or CSV)       │
│                      │    │                      │
│ ┌──────────────────┐ │    └──────────────────────┘
│ │ dbo.Proposals    │ │
│ │ (100+ proposals) │ │
│ └──────────────────┘ │
│                      │
│ ┌──────────────────┐ │
│ │ Real-time        │ │
│ │ Multi-user       │ │
│ │ Indexed queries  │ │
│ └──────────────────┘ │
└──────────────────────┘
        ▲
        │ (Daily)
        │
┌───────┴────────────────────────────────────────┐
│          Data Import Process                   │
│           (import_data.py)                     │
│                                                │
│  Source: data.csv or .xlsx                     │
│  ↓                                             │
│  Python Script                                 │
│  ↓                                             │
│  Transform & Clean                             │
│  ↓                                             │
│  Load to SQL Server                            │
└────────────────────────────────────────────────┘
```

## Component Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                   BUPRG Dashboard Application                     │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │
│  │   Frontend   │  │  Data Layer  │  │    Config    │            │
│  │ (Streamlit)  │  │ (db_config)  │  │ (secrets)    │            │
│  ├──────────────┤  ├──────────────┤  ├──────────────┤            │
│  │ • Dashboard  │  │ • SQL Conn   │  │ • Server     │            │
│  │ • Filters    │  │ • Excel Read │  │ • Database   │            │
│  │ • Charts     │  │ • Caching    │  │ • Username   │            │
│  │ • Analytics  │  │ • Fallback   │  │ • Password   │            │
│  └──────────────┘  └──────────────┘  └──────────────┘            │
│        │                   │                   │                  │
│        └───────────────────┴───────────────────┘                  │
│                           │                                        │
│                    ┌──────▼──────┐                                │
│                    │   app.py    │                                │
│                    └──────┬──────┘                                │
│                           │                                        │
└───────────────────────────┼────────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
            ▼               ▼               ▼
      ┌────────────┐  ┌────────────┐  ┌────────────┐
      │   Excel    │  │  SQL Svr   │  │   Groq     │
      │   Files    │  │  Database  │  │   AI       │
      └────────────┘  └────────────┘  └────────────┘
```

## Deployment Options

```
                    BUPRG Proposal Dashboard
                              │
                ┌─────────────┼─────────────┐
                │             │             │
                ▼             ▼             ▼
            ┌─────────┐   ┌─────────┐   ┌─────────┐
            │ Local   │   │ Azure   │   │ Docker  │
            │ (Dev)   │   │ Cloud   │   │ (Cloud) │
            └─────────┘   └─────────┘   └─────────┘
                │             │             │
         ┌──────┴──────┐  ┌──────┴────┐  ┌──┴──────┐
         │             │  │           │  │         │
    SQL Express   Azure SQL    Azure Container
    + Excel       Database      Registry
```

## Data Flow - Step by Step

### Scenario 1: SQL Server Available ✅

```
1. User opens http://localhost:8501
                    │
2. app.py loads     │
    @st.cache_data  │
        │           │
3. Check secrets.toml
        │
4. Connect to SQL Server
        │
5. Query: SELECT * FROM dbo.Proposals
        │
6. Cache data (1 hour TTL)
        │
7. Render Dashboard with SQL data
        │
8. User applies filters
        │
9. Streamlit rerenders with filtered data
```

### Scenario 2: SQL Server Not Available ⚠️

```
1. User opens http://localhost:8501
                    │
2. app.py loads     │
    @st.cache_data  │
        │           │
3. Check secrets.toml (not found/invalid)
        │
4. Try SQL connection (fails)
        │
5. Fallback: pd.read_excel()
        │
6. Load from 2303_CEP_FY27-Mastersheet.xlsx
        │
7. Cache data (1 hour TTL)
        │
8. Render Dashboard with Excel data
        │
9. Display: "Loading from Excel fallback"
```

## File Organization

```
tata_buprg_dashboard/
│
├── Core Application
│   ├── app.py ..................... Main Streamlit application
│   ├── db_config.py ............... SQL connection handler
│   ├── import_data.py ............. Data import utility
│   └── verify_setup.py ............ Setup verification
│
├── Configuration
│   ├── requirements.txt ........... Python dependencies
│   └── .streamlit/
│       ├── secrets.toml ........... YOUR SQL credentials (NOT in git)
│       └── secrets.toml.example ... Template for secrets
│
├── Documentation
│   ├── SQL_SETUP_GUIDE.md ......... Detailed SQL setup
│   ├── README_SQL_INTEGRATION.md .. Integration reference
│   ├── SETUP_SUMMARY.md ........... Quick start guide
│   └── ARCHITECTURE.md ............ This file
│
├── Data
│   ├── data.csv ................... Sample proposals (CSV)
│   └── 2303_CEP_FY27-Mastersheet.xlsx Sample proposals (Excel)
│
├── Virtual Environment
│   └── .venv/ ..................... Python packages
│
└── Database (when configured)
    └── SQL Server BUPRG_DB
        └── dbo.Proposals .......... Proposal data table
```

## Connection Methods

### 1. SQL Authentication
```python
# In secrets.toml
[sql_server]
server = "localhost"
database = "BUPRG_DB"
username = "sa"
password = "MyPassword"
use_windows_auth = false
```

### 2. Windows Authentication
```python
# In secrets.toml
[sql_server]
server = "localhost"
database = "BUPRG_DB"
use_windows_auth = true
```

### 3. Azure SQL Database
```python
# In secrets.toml
[sql_server]
server = "myserver.database.windows.net"
database = "BUPRG_DB"
username = "sqladmin@myserver"
password = "Azure_Password"
use_windows_auth = false
```

## Caching Strategy

```
┌─────────────────────────────────────────┐
│        Data Request from User            │
└──────────────────┬──────────────────────┘
                   │
           ┌───────▼────────┐
           │ Cache Check    │
           └───────┬────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
    ┌───▼───┐            ┌────▼────┐
    │ Cache │            │ Cache   │
    │ HIT   │            │ MISS    │
    └───┬───┘            └────┬────┘
        │                     │
        │               ┌─────▼──────┐
        │               │ Query SQL  │
        │               │ or Excel   │
        │               └─────┬──────┘
        │                     │
        │               ┌─────▼──────┐
        │               │ Store in   │
        │               │ Cache      │
        │               │ TTL=3600s  │
        │               └─────┬──────┘
        │                     │
        └─────────┬───────────┘
                  │
          ┌───────▼────────┐
          │ Return Data    │
          │ to Dashboard   │
          └────────────────┘
```

## Performance Optimization

```
                Proposal Data Request
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
    ┌────────┐     ┌────────┐     ┌────────┐
    │ Memory │     │Database│     │ File I/O
    │ Cache  │     │ Indexes│     │ Compression
    │ (1hr)  │     │ (SQL)  │     │ (Excel)
    └────────┘     └────────┘     └────────┘
        │               │               │
        └───────────────┼───────────────┘
                        │
                  ┌─────▼─────┐
                  │ Dashboard │
                  │ Rendering │
                  └───────────┘
```

## Security Architecture

```
┌─────────────────────────────────────────────────────┐
│              Secrets Management                      │
├─────────────────────────────────────────────────────┤
│                                                     │
│  .streamlit/secrets.toml (NOT in Git)               │
│  ↓                                                  │
│  Streamlit Secret Manager                           │
│  ↓                                                  │
│  Environment Variables                              │
│  ↓                                                  │
│  db_config.py (reads via st.secrets)               │
│  ↓                                                  │
│  SQL Connection String (built dynamically)          │
│  ↓                                                  │
│  pyodbc Connection                                  │
│  ↓                                                  │
│  SQL Server (encrypted connection)                  │
│                                                     │
└─────────────────────────────────────────────────────┘
```

## Update Workflow

```
                Proposal Updates
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
    CSV File      Excel File       Manual SQL
    (From PM)     (From PM)        (DBA)
        │               │               │
        └───────────────┼───────────────┘
                        │
            ┌───────────▼────────────┐
            │ python import_data.py  │
            │ or SQL INSERT/UPDATE   │
            └───────────┬────────────┘
                        │
            ┌───────────▼────────────┐
            │ dbo.Proposals Table    │
            │ (Updated)              │
            └───────────┬────────────┘
                        │
            ┌───────────▼────────────┐
            │ Cache Invalidated      │
            │ (TTL expires)          │
            └───────────┬────────────┘
                        │
            ┌───────────▼────────────┐
            │ Streamlit Auto-Reloads │
            │ New Data Fetched       │
            └───────────┬────────────┘
                        │
            ┌───────────▼────────────┐
            │ Dashboard Updated      │
            │ Next Refresh           │
            └────────────────────────┘
```

---

**Architecture v1.0** - May 2026  
BUPRG Proposal Dashboard with SQL Server Integration
