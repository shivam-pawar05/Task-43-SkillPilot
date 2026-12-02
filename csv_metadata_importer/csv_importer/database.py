"""Database adapters for SQLite and optional Oracle."""
import os
import sqlite3

class SQLiteDatabase:
    def __init__(self, path: str):
        self.connection = sqlite3.connect(path)

    def create_table(self, table: str, columns: list[str]) -> None:
        from .sql_builder import validate_identifier
        table = validate_identifier(table, "table name")
        cols = ", ".join(f'"{validate_identifier(c, "column name")}" TEXT' for c in columns)
        self.connection.execute(f'CREATE TABLE IF NOT EXISTS "{table}" ({cols})')
        self.connection.commit()

    def execute_batch(self, sql: str, rows: list[tuple]) -> tuple[int, list[str]]:
        try:
            self.connection.executemany(sql, rows)
            self.connection.commit()
            return len(rows), []
        except Exception as exc:
            self.connection.rollback()
            return 0, [str(exc)]

    def close(self):
        self.connection.close()


class OracleDatabase:
    def __init__(self):
        try:
            import oracledb
        except ImportError as exc:
            raise RuntimeError("Oracle support requires: pip install oracledb") from exc
        user = os.getenv("ORACLE_USER")
        password = os.getenv("ORACLE_PASSWORD")
        dsn = os.getenv("ORACLE_DSN")
        if not all((user, password, dsn)):
            raise RuntimeError("Set ORACLE_USER, ORACLE_PASSWORD, and ORACLE_DSN.")
        self.connection = oracledb.connect(user=user, password=password, dsn=dsn)

    def execute_batch(self, sql: str, rows: list[tuple]) -> tuple[int, list[str]]:
        cursor = self.connection.cursor()
        try:
            cursor.executemany(sql, rows, batcherrors=True)
            errors = [f"row offset {e.offset}: {e.message}" for e in cursor.getbatcherrors()]
            self.connection.commit()
            return len(rows) - len(errors), errors
        except Exception as exc:
            self.connection.rollback()
            return 0, [str(exc)]
        finally:
            cursor.close()

    def close(self):
        self.connection.close()
