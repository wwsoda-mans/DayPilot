import sqlite3
from datetime import datetime
from config import DATABASE_PATH


def connect():
    db = sqlite3.connect(DATABASE_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                deadline TEXT,
                duration INTEGER NOT NULL DEFAULT 60,
                priority INTEGER NOT NULL DEFAULT 2,
                completed INTEGER NOT NULL DEFAULT 0,
                reminder_sent INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS schedule_blocks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                weekday INTEGER NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                activity TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id INTEGER PRIMARY KEY,
                timezone TEXT NOT NULL DEFAULT 'Asia/Almaty'
            )
        """)

        # Мягкая миграция старой базы, созданной в предыдущих версиях DayPilot.
        columns = {
            row["name"] for row in db.execute("PRAGMA table_info(tasks)").fetchall()
        }
        additions = {
            "duration": "INTEGER NOT NULL DEFAULT 60",
            "priority": "INTEGER NOT NULL DEFAULT 2",
            "reminder_sent": "INTEGER NOT NULL DEFAULT 0",
            "created_at": "TEXT",
        }
        for name, definition in additions.items():
            if name not in columns:
                db.execute(f"ALTER TABLE tasks ADD COLUMN {name} {definition}")

        db.execute(
            "UPDATE tasks SET created_at = ? WHERE created_at IS NULL",
            (datetime.now().isoformat(timespec="seconds"),)
        )


def add_task(user_id, title, deadline=None, duration=60, priority=2):
    with connect() as db:
        cursor = db.execute("""
            INSERT INTO tasks
            (user_id, title, deadline, duration, priority, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id, title, deadline, duration, priority,
            datetime.now().isoformat(timespec="seconds")
        ))
        return cursor.lastrowid


def get_tasks(user_id, include_completed=True):
    query = """
        SELECT * FROM tasks
        WHERE user_id = ?
    """
    params = [user_id]
    if not include_completed:
        query += " AND completed = 0"
    query += " ORDER BY completed ASC, priority DESC, id DESC"
    with connect() as db:
        return db.execute(query, params).fetchall()


def complete_task(task_id, user_id):
    with connect() as db:
        cursor = db.execute(
            "UPDATE tasks SET completed = 1 WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        return cursor.rowcount


def delete_task(task_id, user_id):
    with connect() as db:
        cursor = db.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        return cursor.rowcount


def get_due_tasks():
    with connect() as db:
        return db.execute("""
            SELECT id, user_id, title, deadline
            FROM tasks
            WHERE completed = 0
              AND reminder_sent = 0
              AND deadline IS NOT NULL
              AND deadline != ''
              AND deadline != 'Без срока'
        """).fetchall()


def mark_reminded(task_id):
    with connect() as db:
        db.execute(
            "UPDATE tasks SET reminder_sent = 1 WHERE id = ?",
            (task_id,)
        )


def replace_schedule(user_id, blocks):
    with connect() as db:
        db.execute("DELETE FROM schedule_blocks WHERE user_id = ?", (user_id,))
        for block in blocks:
            db.execute("""
                INSERT INTO schedule_blocks
                (user_id, weekday, start_time, end_time, activity)
                VALUES (?, ?, ?, ?, ?)
            """, (
                user_id, block["weekday"], block["start"],
                block["end"], block["activity"]
            ))


def get_schedule(user_id):
    with connect() as db:
        return db.execute("""
            SELECT * FROM schedule_blocks
            WHERE user_id = ?
            ORDER BY weekday, start_time
        """, (user_id,)).fetchall()


def get_schedule_for_day(user_id, weekday):
    with connect() as db:
        return db.execute("""
            SELECT * FROM schedule_blocks
            WHERE user_id = ? AND weekday = ?
            ORDER BY start_time
        """, (user_id, weekday)).fetchall()


def set_timezone(user_id, timezone_name):
    with connect() as db:
        db.execute("""
            INSERT INTO user_settings (user_id, timezone)
            VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET timezone = excluded.timezone
        """, (user_id, timezone_name))


def get_timezone(user_id):
    with connect() as db:
        row = db.execute(
            "SELECT timezone FROM user_settings WHERE user_id = ?",
            (user_id,)
        ).fetchone()
    return row["timezone"] if row else "Asia/Almaty"
