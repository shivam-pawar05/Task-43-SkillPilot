# CSV Metadata Import Utility

A command-line project that imports CSV files into database tables by using the CSV header as column metadata.

## Features
1. Reads the CSV header to determine the destination columns.
2. Builds parameterized `INSERT` statements from the header.
3. Executes rows in batches and logs successful and failed rows.
4. Provides a simple CLI wrapper.
5. Includes a SQLite demo adapter (works immediately) and an optional Oracle adapter.

> Oracle note: the Oracle adapter uses bind variables with `python-oracledb`. The included `sql/oracle_dynamic_insert_example.sql` demonstrates the corresponding PL/SQL `EXECUTE IMMEDIATE` pattern. Bind variables are used rather than concatenating CSV values into SQL.

## Requirements
- Python 3.10+
- SQLite is included with Python.
- Optional Oracle: install `python-oracledb` and configure an Oracle connection.

## Quick start (SQLite)
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

python -m pip install -r requirements.txt
python -m csv_importer --csv sample_data/employees.csv --table employees --db demo.db --create-table
```

The command creates the `employees` table if needed, imports the CSV, and writes logs to `logs/import.log`.

## Oracle usage
Install the optional driver:
```bash
pip install oracledb
```
Set environment variables:
```text
ORACLE_USER=your_user
ORACLE_PASSWORD=your_password
ORACLE_DSN=host:1521/service_name
```
Then run:
```bash
python -m csv_importer --csv sample_data/employees.csv --table EMPLOYEES --database oracle --batch-size 100
```
The target Oracle table must already exist and its columns must match the CSV header.

## CLI options
```text
--csv          Input CSV file (required)
--table        Destination table name (required)
--database     sqlite (default) or oracle
--db           SQLite database file (default: import.db)
--batch-size   Number of rows per batch (default: 100)
--create-table Create a basic SQLite table using CSV headers
```

## Project structure
```text
csv_metadata_importer/
├── csv_importer/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── importer.py
│   ├── sql_builder.py
│   └── database.py
├── sample_data/employees.csv
├── sql/oracle_dynamic_insert_example.sql
├── logs/.gitkeep
├── tests/test_sql_builder.py
├── requirements.txt
└── README.md
```

## Safety and validation
- Table and column identifiers are validated before being placed in SQL.
- CSV values are passed as bind parameters, not interpolated into SQL.
- Each batch is committed independently. Failed batches are rolled back and logged.
