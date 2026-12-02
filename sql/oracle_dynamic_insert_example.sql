-- PL/SQL illustration of metadata-driven dynamic INSERT using EXECUTE IMMEDIATE.
-- This example shows the core pattern for a known three-column row.
-- In the Python Oracle adapter, the CSV header creates the INSERT statement and
-- python-oracledb executemany() supplies bind values safely for variable columns.

DECLARE
    v_table_name VARCHAR2(30) := 'EMPLOYEES';
    v_sql        VARCHAR2(4000);
    v_id         NUMBER := 106;
    v_name       VARCHAR2(100) := 'Neha Deshmukh';
    v_department VARCHAR2(50) := 'IT';
BEGIN
    v_sql := 'INSERT INTO ' || DBMS_ASSERT.SIMPLE_SQL_NAME(v_table_name) ||
             ' (EMPLOYEE_ID, EMPLOYEE_NAME, DEPARTMENT) VALUES (:1, :2, :3)';

    EXECUTE IMMEDIATE v_sql USING v_id, v_name, v_department;
    COMMIT;
END;
/
