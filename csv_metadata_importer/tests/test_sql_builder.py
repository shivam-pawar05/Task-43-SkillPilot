import unittest
from csv_importer.sql_builder import build_insert_sql, validate_identifier

class SQLBuilderTests(unittest.TestCase):
    def test_sqlite_insert(self):
        self.assertEqual(
            build_insert_sql("employees", ["id", "name"]),
            "INSERT INTO employees (id, name) VALUES (?, ?)"
        )

    def test_oracle_insert(self):
        self.assertEqual(
            build_insert_sql("EMPLOYEES", ["ID", "NAME"], "oracle"),
            "INSERT INTO EMPLOYEES (ID, NAME) VALUES (:1, :2)"
        )

    def test_reject_invalid_identifier(self):
        with self.assertRaises(ValueError):
            validate_identifier("employees; DROP TABLE users")

    def test_reject_duplicate_columns(self):
        with self.assertRaises(ValueError):
            build_insert_sql("employees", ["id", "ID"])

if __name__ == "__main__":
    unittest.main()
