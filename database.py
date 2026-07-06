"""数据库操作模块"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "users.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"

DEFAULT_USERS = (
    ("user001", "张三", 28, "华为技术有限公司"),
    ("user002", "李四", 32, "浙江大学"),
)


def init_db():
    """初始化数据库，执行建表脚本，并在空库时写入默认用户"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(schema)
        _seed_default_users(conn)
        conn.commit()


def _seed_default_users(conn):
    """仅在用户表为空时插入默认数据"""
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count > 0:
        return
    conn.executemany(
        "INSERT INTO users (id, name, age, work_unit) VALUES (?, ?, ?, ?)",
        DEFAULT_USERS,
    )


@contextmanager
def get_connection():
    """获取数据库连接（上下文管理器）"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def row_to_dict(row):
    """将 sqlite3.Row 转换为字典"""
    if row is None:
        return None
    return dict(row)


def create_user(user_id, name, age, work_unit):
    """创建用户"""
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO users (id, name, age, work_unit) VALUES (?, ?, ?, ?)",
            (user_id, name, age, work_unit),
        )
        conn.commit()
        return cursor.rowcount > 0


def get_all_users():
    """查询所有用户"""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, name, age, work_unit, created_at, updated_at FROM users ORDER BY created_at DESC"
        ).fetchall()
        return [row_to_dict(row) for row in rows]


def get_user_by_id(user_id):
    """按 ID 查询单个用户"""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, name, age, work_unit, created_at, updated_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        return row_to_dict(row)


def update_user(user_id, name, age, work_unit):
    """更新用户信息"""
    with get_connection() as conn:
        cursor = conn.execute(
            """UPDATE users
               SET name = ?, age = ?, work_unit = ?,
                   updated_at = datetime('now', 'localtime')
               WHERE id = ?""",
            (name, age, work_unit, user_id),
        )
        conn.commit()
        return cursor.rowcount > 0


def delete_user(user_id):
    """删除用户"""
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        return cursor.rowcount > 0
