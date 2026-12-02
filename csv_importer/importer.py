"""CSV reader and batch import orchestration."""
import csv
import logging
from pathlib import Path
from .sql_builder import build_insert_sql

logger = logging.getLogger("csv_importer")

def read_csv_metadata(csv_path: str):
    """Return the header and a streaming iterator of row tuples."""
    file_obj = open(csv_path, "r", newline="", encoding="utf-8-sig")
    reader = csv.DictReader(file_obj)
    if not reader.fieldnames:
        file_obj.close()
        raise ValueError("CSV file is empty or has no header.")
    columns = [name.strip() for name in reader.fieldnames]
    if any(not name for name in columns):
        file_obj.close()
        raise ValueError("CSV header contains an empty column name.")

    def rows():
        try:
            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise ValueError(f"Row {row_number} has more values than the header.")
                yield tuple(row.get(original, "") for original in reader.fieldnames)
        finally:
            file_obj.close()
    return columns, rows()

def import_csv(csv_path: str, table: str, database, dialect: str = "sqlite",
               batch_size: int = 100) -> tuple[int, int]:
    columns, rows_iter = read_csv_metadata(csv_path)
    sql = build_insert_sql(table, columns, dialect)
    logger.info("Generated statement: %s", sql)
    total_success, total_failed = 0, 0
    batch = []
    for row in rows_iter:
        batch.append(row)
        if len(batch) >= batch_size:
            success, errors = database.execute_batch(sql, batch)
            total_success += success
            total_failed += len(batch) - success
            for error in errors:
                logger.error("Batch error: %s", error)
            logger.info("Batch processed: %d successful, %d failed", success, len(batch)-success)
            batch = []
    if batch:
        success, errors = database.execute_batch(sql, batch)
        total_success += success
        total_failed += len(batch) - success
        for error in errors:
            logger.error("Batch error: %s", error)
        logger.info("Batch processed: %d successful, %d failed", success, len(batch)-success)
    return total_success, total_failed
