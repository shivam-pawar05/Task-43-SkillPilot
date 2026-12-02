"""Build safe, parameterized INSERT statements from CSV metadata."""
import re

_IDENTIFIER = re.compile(r"^[A-Za-z][A-Za-z0-9_$#]*$")

def validate_identifier(value: str, label: str = "identifier") -> str:
    value = value.strip()
    if not _IDENTIFIER.fullmatch(value):
        raise ValueError(f"Invalid {label}: {value!r}")
    return value

def build_insert_sql(table: str, columns: list[str], dialect: str = "sqlite") -> str:
    """Build an INSERT statement using header names and bind placeholders."""
    table = validate_identifier(table, "table name")
    if not columns:
        raise ValueError("CSV must contain at least one column in its header.")
    clean_columns = [validate_identifier(c, "column name") for c in columns]
    if len(set(c.lower() for c in clean_columns)) != len(clean_columns):
        raise ValueError("CSV header contains duplicate column names.")
    if dialect == "oracle":
        placeholders = ", ".join(f":{i}" for i in range(1, len(clean_columns) + 1))
    else:
        placeholders = ", ".join("?" for _ in clean_columns)
    return (
        f"INSERT INTO {table} ({', '.join(clean_columns)}) "
        f"VALUES ({placeholders})"
    )
