import logging
import sqlite3
from typing import Any


logger = logging.getLogger(__name__)


# 仮定するテーブル・列:
# employees(department_id, employee_id, name, work_email)
_SEARCH_SQL = """
    SELECT name, work_email
    FROM employees
    WHERE department_id = ?
      AND name LIKE ? ESCAPE '\\'
    ORDER BY name COLLATE NOCASE, employee_id
    LIMIT ?
"""


def search_employees(
    conn: sqlite3.Connection,
    search_name: Any,
    count: Any,
    *,
    authorized_department_id: Any,
) -> dict[str, Any]:
    """認可済み部署内を検索し、氏名と業務用メールだけを返す。

    authorized_department_id は、ログインユーザーの認証・認可結果から
    サーバー側で取得した値を渡すこと。リクエスト値を直接渡さない。
    """

    if authorized_department_id is None:
        return {"status": "NOT_AUTHORIZED", "employees": []}

    # bool は int のサブクラスなので明示的に除外する。
    if (
        not isinstance(search_name, str)
        or not search_name.strip()
        or not isinstance(count, int)
        or isinstance(count, bool)
        or not 1 <= count <= 100
    ):
        return {"status": "INVALID_INPUT", "employees": []}

    term = search_name.strip()
    # LIKE のワイルドカード文字を通常文字として扱う。
    escaped_term = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    pattern = f"%{escaped_term}%"

    try:
        cursor = conn.cursor()
        try:
            cursor.execute(_SEARCH_SQL, (authorized_department_id, pattern, count))
            rows = cursor.fetchall()
        finally:
            cursor.close()
    except Exception:
        # 検索値・部署情報・例外内容をログに含めない。
        logger.error(
            "employee_search_failed",
            extra={"event_code": "EMPLOYEE_SEARCH_FAILED"},
        )
        return {"status": "SYSTEM_ERROR", "employees": []}

    if not rows:
        return {"status": "NO_RESULTS", "employees": []}

    return {
        "status": "OK",
        "employees": [
            {"name": row[0], "work_email": row[1]}
            for row in rows
        ],
    }
