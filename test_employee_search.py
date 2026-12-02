import sqlite3

from employee_search import search_employees


def make_connection():
    conn = sqlite3.connect(":memory:")
    conn.execute("""
        CREATE TABLE employees (
            department_id INTEGER NOT NULL,
            employee_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            work_email TEXT NOT NULL
        )
    """)
    conn.executemany(
        "INSERT INTO employees VALUES (?, ?, ?, ?)",
        [
            (10, 1, "山田 太郎", "yamada@example.com"),
            (10, 2, "佐藤 花子", "sato@example.com"),
            (20, 3, "鈴木 一郎", "suzuki@example.com"),
        ],
    )
    return conn


def test_search_is_limited_to_authorized_department():
    conn = make_connection()
    result = search_employees(conn, "山田", 10, authorized_department_id=10)

    assert result == {
        "status": "OK",
        "employees": [{"name": "山田 太郎", "work_email": "yamada@example.com"}],
    }
    conn.close()


def test_search_result_is_no_results():
    conn = make_connection()
    result = search_employees(conn, "鈴木", 10, authorized_department_id=10)

    assert result == {"status": "NO_RESULTS", "employees": []}
    conn.close()


def test_invalid_count_is_distinguished():
    conn = make_connection()
    result = search_employees(conn, "山田", 101, authorized_department_id=10)

    assert result == {"status": "INVALID_INPUT", "employees": []}
    conn.close()


def test_missing_authorization_is_distinguished():
    conn = make_connection()
    result = search_employees(conn, "山田", 10, authorized_department_id=None)

    assert result == {"status": "NOT_AUTHORIZED", "employees": []}
    conn.close()
