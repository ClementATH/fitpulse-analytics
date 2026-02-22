"""
DuckDB connection manager for FitPulse Analytics.
"""

import duckdb
from pathlib import Path
from config.settings import DB_PATH, PROJECT_ROOT


class Database:
    """Manages DuckDB connections and schema initialization."""

    def __init__(self, db_path: Path = None):
        self.db_path = db_path or DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> duckdb.DuckDBPyConnection:
        return duckdb.connect(str(self.db_path))

    def init_schema(self):
        """Create all tables from schema.sql."""
        schema_path = PROJECT_ROOT / "src" / "storage" / "schema.sql"
        sql = schema_path.read_text()
        with self.connect() as con:
            con.execute(sql)
        print(f"Schema initialized: {self.db_path}")

    def execute(self, sql: str, params=None):
        """Execute a SQL statement."""
        with self.connect() as con:
            if params:
                return con.execute(sql, params)
            return con.execute(sql)

    def query(self, sql: str, params=None):
        """Execute a query and return results as a list of tuples."""
        with self.connect() as con:
            if params:
                result = con.execute(sql, params)
            else:
                result = con.execute(sql)
            return result.fetchall()

    def query_df(self, sql: str, params=None):
        """Execute a query and return results as a pandas DataFrame."""
        with self.connect() as con:
            if params:
                result = con.execute(sql, params)
            else:
                result = con.execute(sql)
            return result.fetchdf()

    def table_exists(self, table_name: str) -> bool:
        """Check if a table exists in the database."""
        rows = self.query(
            "SELECT count(*) FROM information_schema.tables WHERE table_name = ?",
            [table_name]
        )
        return rows[0][0] > 0

    def row_count(self, table_name: str) -> int:
        """Get row count for a table."""
        rows = self.query(f"SELECT count(*) FROM {table_name}")
        return rows[0][0]
