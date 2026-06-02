"""
SQL Server & Snowflake Database Configuration and Connection Handler
For BUPRG Proposal Dashboard
"""

import pyodbc
import pandas as pd
from sqlalchemy import create_engine, text
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError
from typing import Optional

try:
    from snowflake.connector.pandas_tools import write_pandas
except ImportError:
    write_pandas = None

class SQLServerConnection:
    """Handle SQL Server connections and queries for proposal data"""
    
    def __init__(self, server: str, database: str, username: str = None, password: str = None, use_windows_auth: bool = False):
        """
        Initialize SQL Server connection
        
        Args:
            server: SQL Server hostname or IP
            database: Database name
            username: SQL login username (if not using Windows Auth)
            password: SQL login password (if not using Windows Auth)
            use_windows_auth: Use Windows Authentication (default: False)
        """
        self.server = server
        self.database = database
        self.username = username
        self.password = password
        self.use_windows_auth = use_windows_auth
        self.connection_string = self._build_connection_string()
        
    def _build_connection_string(self) -> str:
        """Build connection string for pyodbc"""
        driver = "{ODBC Driver 17 for SQL Server}"
        
        if self.use_windows_auth:
            # Windows Authentication
            connection_string = f"Driver={driver};Server={self.server};Database={self.database};Trusted_Connection=yes;"
        else:
            # SQL Authentication
            connection_string = f"Driver={driver};Server={self.server};Database={self.database};UID={self.username};PWD={self.password};"
        
        return connection_string
    
    def _build_sqlalchemy_url(self) -> str:
        """Build SQLAlchemy connection URL"""
        if self.use_windows_auth:
            url = f"mssql+pyodbc://@{self.server}/{self.database}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
        else:
            url = f"mssql+pyodbc://{self.username}:{self.password}@{self.server}/{self.database}?driver=ODBC+Driver+17+for+SQL+Server"
        
        return url
    
    @st.cache_resource
    def get_engine(self):
        """Get SQLAlchemy engine (cached)"""
        try:
            engine = create_engine(self._build_sqlalchemy_url())
            return engine
        except Exception as e:
            st.error(f"Failed to create database engine: {str(e)}")
            return None
    
    def test_connection(self) -> bool:
        """Test the database connection"""
        try:
            conn = pyodbc.connect(self.connection_string)
            conn.close()
            return True
        except pyodbc.Error as e:
            st.error(f"Connection failed: {str(e)}")
            return False
    
    @st.cache_data(ttl=3600)
    def load_proposals_data(self) -> pd.DataFrame:
        """
        Load proposal data from SQL Server
        Expected table: dbo.Proposals or dbo.BUPRG_Proposals
        """
        try:
            engine = self.get_engine()
            if engine is None:
                return pd.DataFrame()
            
            query = """
            SELECT 
                SL, CEP, WRENCH, BUPRG, [Proposal Description], KPI, Category,
                [Business Area], [Business Location], Status, [Priority 1],
                [CAF Category], KAM, [Execution Agency], [Linked Proposals],
                [Proj Owner], [Proj Mgr], [Engg Mgr], [Comm Mgr],
                Capex, FY27, FY28, FY29, FY30, [Final Approver], [Top 40]
            FROM dbo.Proposals
            ORDER BY SL
            """
            
            df = pd.read_sql(query, engine)
            
            # Data cleaning
            df = df.dropna(subset=["Status"])
            
            # Rename columns for consistency
            num_cols = {
                "Capex": "Capex",
                "FY27": "FY27",
                "FY28": "FY28",
                "FY29": "FY29",
                "FY30": "FY30"
            }
            df = df.rename(columns=num_cols)
            
            # Convert numeric columns
            for col in ["Capex", "FY27", "FY28", "FY29", "FY30"]:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors="coerce")
            
            # Clean category and BUPRG names
            if "Category" in df.columns:
                df["Category_clean"] = df["Category"].str.replace(r"^\d+\.\s*", "", regex=True)
            if "BUPRG" in df.columns:
                df["BUPRG_clean"] = df["BUPRG"].str.replace(r"^\d+\.\s*", "", regex=True)
            
            return df
            
        except Exception as e:
            st.error(f"Error loading data from database: {str(e)}")
            return pd.DataFrame()
    
    def get_unique_values(self, column: str) -> list:
        """Get unique values for a column"""
        try:
            engine = self.get_engine()
            if engine is None:
                return []
            
            query = f"SELECT DISTINCT [{column}] FROM dbo.Proposals WHERE [{column}] IS NOT NULL ORDER BY [{column}]"
            df = pd.read_sql(query, engine)
            return df[column].tolist()
            
        except Exception as e:
            st.warning(f"Error fetching unique values for {column}: {str(e)}")
            return []


def get_sql_connection_from_config() -> Optional[SQLServerConnection]:
    """
    Get SQL Server connection from Streamlit secrets or environment
    
    Expected secrets configuration in .streamlit/secrets.toml:
    [sql_server]
    server = "localhost"
    database = "BUPRG_DB"
    username = "sa"
    password = "YourPassword"
    use_windows_auth = false
    """
    try:
        # Try to get SQL Server config from secrets
        config = st.secrets["sql_server"]
        
        conn = SQLServerConnection(
            server=config.get("server", "localhost"),
            database=config.get("database", "BUPRG_DB"),
            username=config.get("username"),
            password=config.get("password"),
            use_windows_auth=config.get("use_windows_auth", False)
        )
        
        return conn
    except (StreamlitSecretNotFoundError, KeyError, AttributeError):
        # No secrets file or sql_server key not found - use Excel fallback
        return None
    except Exception as e:
        # Catch any other exceptions
        return None


class SnowflakeConnection:
    """Handle Snowflake connections and queries"""
    
    def __init__(self, account: str, user: str, password: str, database: str, schema: str, warehouse: str):
        """Initialize Snowflake connection"""
        self.account = account
        self.user = user
        self.password = password
        self.database = database
        self.schema = schema
        self.warehouse = warehouse
    
    def _build_sqlalchemy_url(self) -> str:
        """Build SQLAlchemy connection URL for Snowflake"""
        url = f"snowflake://{self.user}:{self.password}@{self.account}/{self.database}/{self.schema}?warehouse={self.warehouse}"
        return url
    
    @st.cache_resource
    def get_engine(self):
        """Get SQLAlchemy engine (cached)"""
        try:
            engine = create_engine(self._build_sqlalchemy_url())
            return engine
        except Exception as e:
            st.error(f"Snowflake connection error: {str(e)}")
            return None
    
    @st.cache_data(ttl=3600)
    def load_proposals_data(self) -> pd.DataFrame:
        """Load proposal data from Snowflake"""
        try:
            engine = self.get_engine()
            if engine is None:
                return pd.DataFrame()
            
            query = "SELECT * FROM PROPOSALS ORDER BY SL"
            df = pd.read_sql(query, engine)
            
            if not df.empty:
                df = df.dropna(subset=["Status"]) if "Status" in df.columns else df
            
            return df
        except Exception as e:
            st.error(f"Snowflake data load error: {str(e)}")
            return pd.DataFrame()


def get_snowflake_connection_from_config() -> Optional[SnowflakeConnection]:
    """Get Snowflake connection from Streamlit secrets"""
    try:
        config = st.secrets.get("snowflake", {})
        
        if not config:
            return None
        
        conn = SnowflakeConnection(
            account=config.get("account"),
            user=config.get("user"),
            password=config.get("password"),
            database=config.get("database"),
            schema=config.get("schema"),
            warehouse=config.get("warehouse")
        )
        
        return conn
    except Exception as e:
        return None
