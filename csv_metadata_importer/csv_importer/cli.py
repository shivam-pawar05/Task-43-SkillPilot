"""Command-line interface."""
import argparse
import logging
from pathlib import Path
from .database import SQLiteDatabase, OracleDatabase
from .importer import import_csv, read_csv_metadata
from .sql_builder import validate_identifier

def configure_logging():
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler("logs/import.log", encoding="utf-8"),
            logging.StreamHandler()
        ],
    )

def main():
    parser = argparse.ArgumentParser(description="Import CSV rows using header metadata.")
    parser.add_argument("--csv", required=True, help="Path to input CSV file")
    parser.add_argument("--table", required=True, help="Destination table name")
    parser.add_argument("--database", choices=("sqlite", "oracle"), default="sqlite")
    parser.add_argument("--db", default="import.db", help="SQLite database file")
    parser.add_argument("--batch-size", type=int, default=100)
    parser.add_argument("--create-table", action="store_true",
                        help="Create a basic SQLite table from CSV headers")
    args = parser.parse_args()

    configure_logging()
    if args.batch_size < 1:
        parser.error("--batch-size must be at least 1")
    validate_identifier(args.table, "table name")

    database = SQLiteDatabase(args.db) if args.database == "sqlite" else OracleDatabase()
    try:
        if args.create_table:
            if args.database != "sqlite":
                parser.error("--create-table is currently supported only for SQLite.")
            columns, _ = read_csv_metadata(args.csv)
            database.create_table(args.table, columns)
        success, failed = import_csv(
            args.csv, args.table, database, dialect=args.database,
            batch_size=args.batch_size
        )
        logging.info("Import complete. Successful rows: %d; failed rows: %d", success, failed)
        print(f"Import complete: {success} successful, {failed} failed.")
    finally:
        database.close()
