
import sqlite3
from pathlib import Path
from datetime import date, datetime
from contextlib import contextmanager


# -----------------------------
# DATABASE PATH
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "habitmate.db"


# -----------------------------
# DATABASE CONNECTION
# -----------------------------

@contextmanager
def get_connection():
    """Open a database connection and close it safely."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


# -----------------------------
# INITIALIZE DATABASE
# -----------------------------

def initialize_database():
    """Create tables and safely update older database schemas."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'General',
                target_minutes INTEGER NOT NULL DEFAULT 30,
                created_at TEXT NOT NULL
            )
        """)

        # Add missing columns to an older habits table.
        habit_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(habits)"
            ).fetchall()
        }

        habit_migrations = {
            "category": "TEXT NOT NULL DEFAULT 'General'",
            "target_minutes": "INTEGER NOT NULL DEFAULT 30",
            "created_at": "TEXT"
        }

        for column, definition in habit_migrations.items():
            if column not in habit_columns:
                connection.execute(
                    f"ALTER TABLE habits ADD COLUMN {column} {definition}"
                )

        # Support the older app.py schema, which used target.
        habit_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(habits)"
            ).fetchall()
        }

        if "target" in habit_columns:
            connection.execute("""
                UPDATE habits
                SET target_minutes = target
                WHERE target_minutes IS NULL
                   OR target_minutes < 1
            """)

        connection.execute("""
            UPDATE habits
            SET category = 'General'
            WHERE category IS NULL OR category = ''
        """)

        connection.execute("""
            UPDATE habits
            SET target_minutes = 30
            WHERE target_minutes IS NULL OR target_minutes < 1
        """)

        connection.execute("""
            UPDATE habits
            SET created_at = ?
            WHERE created_at IS NULL OR created_at = ''
        """, (datetime.now().isoformat(timespec="seconds"),))

        # Standard activity table used throughout the application.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS habit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                activity_date TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL DEFAULT 0,
                completed INTEGER NOT NULL DEFAULT 1,
                notes TEXT DEFAULT '',
                FOREIGN KEY (habit_id) REFERENCES habits(id),
                UNIQUE (habit_id, activity_date)
            )
        """)

        # Add missing columns if habit_logs already existed.
        log_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(habit_logs)"
            ).fetchall()
        }

        log_migrations = {
            "habit_id": "INTEGER",
            "activity_date": "TEXT",
            "duration_minutes": "INTEGER NOT NULL DEFAULT 0",
            "completed": "INTEGER NOT NULL DEFAULT 1",
            "notes": "TEXT DEFAULT ''"
        }

        for column, definition in log_migrations.items():
            if column not in log_columns:
                connection.execute(
                    f"ALTER TABLE habit_logs ADD COLUMN {column} {definition}"
                )

        # One-time migration from the original app.py logs table.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                migration_name TEXT PRIMARY KEY,
                completed_at TEXT NOT NULL
            )
        """)

        migration = connection.execute("""
            SELECT migration_name
            FROM schema_migrations
            WHERE migration_name = 'legacy_logs_to_habit_logs'
        """).fetchone()

        legacy_table_exists = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = 'logs'
        """).fetchone()

        if legacy_table_exists and migration is None:

            old_columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(logs)"
                ).fetchall()
            }

            required_columns = {"habit_id", "minutes"}

            if required_columns.issubset(old_columns):

                old_logs = connection.execute(
                    "SELECT * FROM logs ORDER BY id"
                ).fetchall()

                for old_log in old_logs:

                    habit_id = old_log["habit_id"]

                    if habit_id is None:
                        continue

                    log_date = (
                        old_log["log_date"]
                        if "log_date" in old_columns
                        else date.today().isoformat()
                    )

                    minutes = int(old_log["minutes"] or 0)

                    note = (
                        old_log["note"] or ""
                        if "note" in old_columns
                        else ""
                    )

                    if not log_date:
                        log_date = date.today().isoformat()

                    connection.execute("""
                        INSERT INTO habit_logs (
                            habit_id,
                            activity_date,
                            duration_minutes,
                            completed,
                            notes
                        )
                        SELECT ?, ?, ?, 1, ?
                        WHERE EXISTS (
                            SELECT 1 FROM habits WHERE id = ?
                        )
                        ON CONFLICT(habit_id, activity_date)
                        DO UPDATE SET
                            duration_minutes =
                                habit_logs.duration_minutes
                                + excluded.duration_minutes,
                            notes = CASE
                                WHEN excluded.notes = ''
                                    THEN habit_logs.notes
                                WHEN habit_logs.notes = ''
                                    THEN excluded.notes
                                ELSE habit_logs.notes || '; ' || excluded.notes
                            END
                    """, (
                        habit_id,
                        log_date,
                        minutes,
                        note,
                        habit_id
                    ))

            connection.execute("""
                INSERT INTO schema_migrations (
                    migration_name,
                    completed_at
                )
                VALUES (?, ?)
            """, (
                "legacy_logs_to_habit_logs",
                datetime.now().isoformat(timespec="seconds")
            ))


# -----------------------------
# ADD A HABIT
# -----------------------------

def add_habit(name, category="General", target_minutes=30):
    """Create a new habit."""

    name = name.strip()
    category = (category or "General").strip()

    if not name:
        return None

    if target_minutes < 1 or target_minutes > 1440:
        return None

    with get_connection() as connection:

        existing = connection.execute("""
            SELECT id FROM habits
            WHERE LOWER(name) = LOWER(?)
        """, (name,)).fetchone()

        if existing:
            return None

        cursor = connection.execute("""
            INSERT INTO habits (
                name,
                category,
                target_minutes,
                created_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            name,
            category or "General",
            int(target_minutes),
            datetime.now().isoformat(timespec="seconds")
        ))

        return cursor.lastrowid


# -----------------------------
# GET ALL HABITS
# -----------------------------

def get_all_habits():
    """Return all habits as dictionaries."""

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT
                id,
                name,
                category,
                target_minutes,
                created_at
            FROM habits
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# -----------------------------
# LOG HABIT PROGRESS
# -----------------------------


def log_habit(
    habit_id,
    duration_minutes,
    notes="",
    activity_date=None,
    completed=False,
):
    from datetime import date

    if activity_date is None:
        activity_date = date.today()

    if hasattr(activity_date, "isoformat"):
        activity_date = activity_date.isoformat()

    try:
        duration_minutes = int(duration_minutes)
    except (TypeError, ValueError):
        return False

    if duration_minutes < 1 or duration_minutes > 1440:
        return False

    try:
        with get_connection() as conn:
            habit = conn.execute(
                "SELECT id FROM habits WHERE id = ?",
                (habit_id,),
            ).fetchone()

            if habit is None:
                return False

            conn.execute(
                """
                INSERT INTO habit_logs
                (habit_id, activity_date, duration_minutes, completed, notes)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(habit_id, activity_date)
                DO UPDATE SET
                    duration_minutes =
                        habit_logs.duration_minutes + excluded.duration_minutes,
                    completed =
                        MAX(habit_logs.completed, excluded.completed),
                    notes =
                        CASE
                            WHEN excluded.notes = '' THEN habit_logs.notes
                            WHEN habit_logs.notes = '' THEN excluded.notes
                            ELSE habit_logs.notes || '; ' || excluded.notes
                        END
                """,
                (
                    habit_id,
                    activity_date,
                    duration_minutes,
                    int(bool(completed)),
                    notes.strip() if notes else "",
                ),
            )

        return True

    except Exception as error:
        print(f"Error saving activity: {error}")
        return False

# -----------------------------
# GET ACTIVITY HISTORY
# -----------------------------

def get_habit_logs():
    """Return activity records with their habit names."""

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT
                habit_logs.id,
                habit_logs.habit_id,
                habits.name AS habit_name,
                habits.category,
                habit_logs.activity_date,
                habit_logs.duration_minutes,
                habit_logs.completed,
                habit_logs.notes

            FROM habit_logs

            JOIN habits
                ON habits.id = habit_logs.habit_id

            ORDER BY
                habit_logs.activity_date DESC,
                habit_logs.id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# -----------------------------
# DELETE A HABIT
# -----------------------------

def delete_habit(habit_id):
    """Delete a habit and its associated activity records."""

    with get_connection() as connection:

        connection.execute(
            "DELETE FROM habit_logs WHERE habit_id = ?",
            (habit_id,)
        )

        connection.execute(
            "DELETE FROM habits WHERE id = ?",
            (habit_id,)
        )


# -----------------------------
# INITIALIZE ON IMPORT
# -----------------------------

initialize_database()

import sqlite3
from pathlib import Path
from datetime import date, datetime
from contextlib import contextmanager


# -----------------------------
# DATABASE PATH
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "habitmate.db"


# -----------------------------
# DATABASE CONNECTION
# -----------------------------

@contextmanager
def get_connection():
    """Open a database connection and close it safely."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


# -----------------------------
# INITIALIZE DATABASE
# -----------------------------

def initialize_database():
    """Create tables and safely update older database schemas."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'General',
                target_minutes INTEGER NOT NULL DEFAULT 30,
                created_at TEXT NOT NULL
            )
        """)

        # Add missing columns to an older habits table.
        habit_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(habits)"
            ).fetchall()
        }

        habit_migrations = {
            "category": "TEXT NOT NULL DEFAULT 'General'",
            "target_minutes": "INTEGER NOT NULL DEFAULT 30",
            "created_at": "TEXT"
        }

        for column, definition in habit_migrations.items():
            if column not in habit_columns:
                connection.execute(
                    f"ALTER TABLE habits ADD COLUMN {column} {definition}"
                )

        # Support the older app.py schema, which used target.
        habit_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(habits)"
            ).fetchall()
        }

        if "target" in habit_columns:
            connection.execute("""
                UPDATE habits
                SET target_minutes = target
                WHERE target_minutes IS NULL
                   OR target_minutes < 1
            """)

        connection.execute("""
            UPDATE habits
            SET category = 'General'
            WHERE category IS NULL OR category = ''
        """)

        connection.execute("""
            UPDATE habits
            SET target_minutes = 30
            WHERE target_minutes IS NULL OR target_minutes < 1
        """)

        connection.execute("""
            UPDATE habits
            SET created_at = ?
            WHERE created_at IS NULL OR created_at = ''
        """, (datetime.now().isoformat(timespec="seconds"),))

        # Standard activity table used throughout the application.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS habit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                activity_date TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL DEFAULT 0,
                completed INTEGER NOT NULL DEFAULT 1,
                notes TEXT DEFAULT '',
                FOREIGN KEY (habit_id) REFERENCES habits(id),
                UNIQUE (habit_id, activity_date)
            )
        """)

        # Add missing columns if habit_logs already existed.
        log_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(habit_logs)"
            ).fetchall()
        }

        log_migrations = {
            "habit_id": "INTEGER",
            "activity_date": "TEXT",
            "duration_minutes": "INTEGER NOT NULL DEFAULT 0",
            "completed": "INTEGER NOT NULL DEFAULT 1",
            "notes": "TEXT DEFAULT ''"
        }

        for column, definition in log_migrations.items():
            if column not in log_columns:
                connection.execute(
                    f"ALTER TABLE habit_logs ADD COLUMN {column} {definition}"
                )

        # One-time migration from the original app.py logs table.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                migration_name TEXT PRIMARY KEY,
                completed_at TEXT NOT NULL
            )
        """)

        migration = connection.execute("""
            SELECT migration_name
            FROM schema_migrations
            WHERE migration_name = 'legacy_logs_to_habit_logs'
        """).fetchone()

        legacy_table_exists = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = 'logs'
        """).fetchone()

        if legacy_table_exists and migration is None:

            old_columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(logs)"
                ).fetchall()
            }

            required_columns = {"habit_id", "minutes"}

            if required_columns.issubset(old_columns):

                old_logs = connection.execute(
                    "SELECT * FROM logs ORDER BY id"
                ).fetchall()

                for old_log in old_logs:

                    habit_id = old_log["habit_id"]

                    if habit_id is None:
                        continue

                    log_date = (
                        old_log["log_date"]
                        if "log_date" in old_columns
                        else date.today().isoformat()
                    )

                    minutes = int(old_log["minutes"] or 0)

                    note = (
                        old_log["note"] or ""
                        if "note" in old_columns
                        else ""
                    )

                    if not log_date:
                        log_date = date.today().isoformat()

                    connection.execute("""
                        INSERT INTO habit_logs (
                            habit_id,
                            activity_date,
                            duration_minutes,
                            completed,
                            notes
                        )
                        SELECT ?, ?, ?, 1, ?
                        WHERE EXISTS (
                            SELECT 1 FROM habits WHERE id = ?
                        )
                        ON CONFLICT(habit_id, activity_date)
                        DO UPDATE SET
                            duration_minutes =
                                habit_logs.duration_minutes
                                + excluded.duration_minutes,
                            notes = CASE
                                WHEN excluded.notes = ''
                                    THEN habit_logs.notes
                                WHEN habit_logs.notes = ''
                                    THEN excluded.notes
                                ELSE habit_logs.notes || '; ' || excluded.notes
                            END
                    """, (
                        habit_id,
                        log_date,
                        minutes,
                        note,
                        habit_id
                    ))

            connection.execute("""
                INSERT INTO schema_migrations (
                    migration_name,
                    completed_at
                )
                VALUES (?, ?)
            """, (
                "legacy_logs_to_habit_logs",
                datetime.now().isoformat(timespec="seconds")
            ))


# -----------------------------
# ADD A HABIT
# -----------------------------

def add_habit(name, category="General", target_minutes=30):
    """Create a new habit."""

    name = name.strip()
    category = (category or "General").strip()

    if not name:
        return None

    if target_minutes < 1 or target_minutes > 1440:
        return None

    with get_connection() as connection:

        existing = connection.execute("""
            SELECT id FROM habits
            WHERE LOWER(name) = LOWER(?)
        """, (name,)).fetchone()

        if existing:
            return None

        cursor = connection.execute("""
            INSERT INTO habits (
                name,
                category,
                target_minutes,
                created_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            name,
            category or "General",
            int(target_minutes),
            datetime.now().isoformat(timespec="seconds")
        ))

        return cursor.lastrowid


# -----------------------------
# GET ALL HABITS
# -----------------------------

def get_all_habits():
    """Return all habits as dictionaries."""

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT
                id,
                name,
                category,
                target_minutes,
                created_at
            FROM habits
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# -----------------------------
# LOG HABIT PROGRESS
# -----------------------------


def log_habit(
    habit_id,
    duration_minutes,
    notes="",
    activity_date=None,
    completed=False,
):
    from datetime import date

    if activity_date is None:
        activity_date = date.today()

    if hasattr(activity_date, "isoformat"):
        activity_date = activity_date.isoformat()

    try:
        duration_minutes = int(duration_minutes)
    except (TypeError, ValueError):
        return False

    if duration_minutes < 1 or duration_minutes > 1440:
        return False

    try:
        with get_connection() as conn:
            habit = conn.execute(
                "SELECT id FROM habits WHERE id = ?",
                (habit_id,),
            ).fetchone()

            if habit is None:
                return False

            conn.execute(
                """
                INSERT INTO habit_logs
                (habit_id, activity_date, duration_minutes, completed, notes)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(habit_id, activity_date)
                DO UPDATE SET
                    duration_minutes =
                        habit_logs.duration_minutes + excluded.duration_minutes,
                    completed =
                        MAX(habit_logs.completed, excluded.completed),
                    notes =
                        CASE
                            WHEN excluded.notes = '' THEN habit_logs.notes
                            WHEN habit_logs.notes = '' THEN excluded.notes
                            ELSE habit_logs.notes || '; ' || excluded.notes
                        END
                """,
                (
                    habit_id,
                    activity_date,
                    duration_minutes,
                    int(bool(completed)),
                    notes.strip() if notes else "",
                ),
            )

        return True

    except Exception as error:
        print(f"Error saving activity: {error}")
        return False

# -----------------------------
# GET ACTIVITY HISTORY
# -----------------------------

def get_habit_logs():
    """Return activity records with their habit names."""

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT
                habit_logs.id,
                habit_logs.habit_id,
                habits.name AS habit_name,
                habits.category,
                habit_logs.activity_date,
                habit_logs.duration_minutes,
                habit_logs.completed,
                habit_logs.notes

            FROM habit_logs

            JOIN habits
                ON habits.id = habit_logs.habit_id

            ORDER BY
                habit_logs.activity_date DESC,
                habit_logs.id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# -----------------------------
# DELETE A HABIT
# -----------------------------

def delete_habit(habit_id):
    """Delete a habit and its associated activity records."""

    with get_connection() as connection:

        connection.execute(
            "DELETE FROM habit_logs WHERE habit_id = ?",
            (habit_id,)
        )

        connection.execute(
            "DELETE FROM habits WHERE id = ?",
            (habit_id,)
        )


# -----------------------------
# INITIALIZE ON IMPORT
# -----------------------------

initialize_database()

import sqlite3
from pathlib import Path
from datetime import date, datetime
from contextlib import contextmanager


# -----------------------------
# DATABASE PATH
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "habitmate.db"


# -----------------------------
# DATABASE CONNECTION
# -----------------------------

@contextmanager
def get_connection():
    """Open a database connection and close it safely."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


# -----------------------------
# INITIALIZE DATABASE
# -----------------------------

def initialize_database():
    """Create tables and safely update older database schemas."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'General',
                target_minutes INTEGER NOT NULL DEFAULT 30,
                created_at TEXT NOT NULL
            )
        """)

        # Add missing columns to an older habits table.
        habit_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(habits)"
            ).fetchall()
        }

        habit_migrations = {
            "category": "TEXT NOT NULL DEFAULT 'General'",
            "target_minutes": "INTEGER NOT NULL DEFAULT 30",
            "created_at": "TEXT"
        }

        for column, definition in habit_migrations.items():
            if column not in habit_columns:
                connection.execute(
                    f"ALTER TABLE habits ADD COLUMN {column} {definition}"
                )

        # Support the older app.py schema, which used target.
        habit_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(habits)"
            ).fetchall()
        }

        if "target" in habit_columns:
            connection.execute("""
                UPDATE habits
                SET target_minutes = target
                WHERE target_minutes IS NULL
                   OR target_minutes < 1
            """)

        connection.execute("""
            UPDATE habits
            SET category = 'General'
            WHERE category IS NULL OR category = ''
        """)

        connection.execute("""
            UPDATE habits
            SET target_minutes = 30
            WHERE target_minutes IS NULL OR target_minutes < 1
        """)

        connection.execute("""
            UPDATE habits
            SET created_at = ?
            WHERE created_at IS NULL OR created_at = ''
        """, (datetime.now().isoformat(timespec="seconds"),))

        # Standard activity table used throughout the application.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS habit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                activity_date TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL DEFAULT 0,
                completed INTEGER NOT NULL DEFAULT 1,
                notes TEXT DEFAULT '',
                FOREIGN KEY (habit_id) REFERENCES habits(id),
                UNIQUE (habit_id, activity_date)
            )
        """)

        # Add missing columns if habit_logs already existed.
        log_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(habit_logs)"
            ).fetchall()
        }

        log_migrations = {
            "habit_id": "INTEGER",
            "activity_date": "TEXT",
            "duration_minutes": "INTEGER NOT NULL DEFAULT 0",
            "completed": "INTEGER NOT NULL DEFAULT 1",
            "notes": "TEXT DEFAULT ''"
        }

        for column, definition in log_migrations.items():
            if column not in log_columns:
                connection.execute(
                    f"ALTER TABLE habit_logs ADD COLUMN {column} {definition}"
                )

        # One-time migration from the original app.py logs table.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                migration_name TEXT PRIMARY KEY,
                completed_at TEXT NOT NULL
            )
        """)

        migration = connection.execute("""
            SELECT migration_name
            FROM schema_migrations
            WHERE migration_name = 'legacy_logs_to_habit_logs'
        """).fetchone()

        legacy_table_exists = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = 'logs'
        """).fetchone()

        if legacy_table_exists and migration is None:

            old_columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(logs)"
                ).fetchall()
            }

            required_columns = {"habit_id", "minutes"}

            if required_columns.issubset(old_columns):

                old_logs = connection.execute(
                    "SELECT * FROM logs ORDER BY id"
                ).fetchall()

                for old_log in old_logs:

                    habit_id = old_log["habit_id"]

                    if habit_id is None:
                        continue

                    log_date = (
                        old_log["log_date"]
                        if "log_date" in old_columns
                        else date.today().isoformat()
                    )

                    minutes = int(old_log["minutes"] or 0)

                    note = (
                        old_log["note"] or ""
                        if "note" in old_columns
                        else ""
                    )

                    if not log_date:
                        log_date = date.today().isoformat()

                    connection.execute("""
                        INSERT INTO habit_logs (
                            habit_id,
                            activity_date,
                            duration_minutes,
                            completed,
                            notes
                        )
                        SELECT ?, ?, ?, 1, ?
                        WHERE EXISTS (
                            SELECT 1 FROM habits WHERE id = ?
                        )
                        ON CONFLICT(habit_id, activity_date)
                        DO UPDATE SET
                            duration_minutes =
                                habit_logs.duration_minutes
                                + excluded.duration_minutes,
                            notes = CASE
                                WHEN excluded.notes = ''
                                    THEN habit_logs.notes
                                WHEN habit_logs.notes = ''
                                    THEN excluded.notes
                                ELSE habit_logs.notes || '; ' || excluded.notes
                            END
                    """, (
                        habit_id,
                        log_date,
                        minutes,
                        note,
                        habit_id
                    ))

            connection.execute("""
                INSERT INTO schema_migrations (
                    migration_name,
                    completed_at
                )
                VALUES (?, ?)
            """, (
                "legacy_logs_to_habit_logs",
                datetime.now().isoformat(timespec="seconds")
            ))


# -----------------------------
# ADD A HABIT
# -----------------------------

def add_habit(name, category="General", target_minutes=30):
    """Create a new habit."""

    name = name.strip()
    category = (category or "General").strip()

    if not name:
        return None

    if target_minutes < 1 or target_minutes > 1440:
        return None

    with get_connection() as connection:

        existing = connection.execute("""
            SELECT id FROM habits
            WHERE LOWER(name) = LOWER(?)
        """, (name,)).fetchone()

        if existing:
            return None

        cursor = connection.execute("""
            INSERT INTO habits (
                name,
                category,
                target_minutes,
                created_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            name,
            category or "General",
            int(target_minutes),
            datetime.now().isoformat(timespec="seconds")
        ))

        return cursor.lastrowid


# -----------------------------
# GET ALL HABITS
# -----------------------------

def get_all_habits():
    """Return all habits as dictionaries."""

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT
                id,
                name,
                category,
                target_minutes,
                created_at
            FROM habits
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# -----------------------------
# LOG HABIT PROGRESS
# -----------------------------


def log_habit(
    habit_id,
    duration_minutes,
    notes="",
    activity_date=None,
    completed=False,
):
    from datetime import date

    if activity_date is None:
        activity_date = date.today()

    if hasattr(activity_date, "isoformat"):
        activity_date = activity_date.isoformat()

    try:
        duration_minutes = int(duration_minutes)
    except (TypeError, ValueError):
        return False

    if duration_minutes < 1 or duration_minutes > 1440:
        return False

    try:
        with get_connection() as conn:
            habit = conn.execute(
                "SELECT id FROM habits WHERE id = ?",
                (habit_id,),
            ).fetchone()

            if habit is None:
                return False

            conn.execute(
                """
                INSERT INTO habit_logs
                (habit_id, activity_date, duration_minutes, completed, notes)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(habit_id, activity_date)
                DO UPDATE SET
                    duration_minutes =
                        habit_logs.duration_minutes + excluded.duration_minutes,
                    completed =
                        MAX(habit_logs.completed, excluded.completed),
                    notes =
                        CASE
                            WHEN excluded.notes = '' THEN habit_logs.notes
                            WHEN habit_logs.notes = '' THEN excluded.notes
                            ELSE habit_logs.notes || '; ' || excluded.notes
                        END
                """,
                (
                    habit_id,
                    activity_date,
                    duration_minutes,
                    int(bool(completed)),
                    notes.strip() if notes else "",
                ),
            )

        return True

    except Exception as error:
        print(f"Error saving activity: {error}")
        return False

# -----------------------------
# GET ACTIVITY HISTORY
# -----------------------------

def get_habit_logs():
    """Return activity records with their habit names."""

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT
                habit_logs.id,
                habit_logs.habit_id,
                habits.name AS habit_name,
                habits.category,
                habit_logs.activity_date,
                habit_logs.duration_minutes,
                habit_logs.completed,
                habit_logs.notes

            FROM habit_logs

            JOIN habits
                ON habits.id = habit_logs.habit_id

            ORDER BY
                habit_logs.activity_date DESC,
                habit_logs.id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# -----------------------------
# DELETE A HABIT
# -----------------------------

def delete_habit(habit_id):
    """Delete a habit and its associated activity records."""

    with get_connection() as connection:

        connection.execute(
            "DELETE FROM habit_logs WHERE habit_id = ?",
            (habit_id,)
        )

        connection.execute(
            "DELETE FROM habits WHERE id = ?",
            (habit_id,)
        )


# -----------------------------
# INITIALIZE ON IMPORT
# -----------------------------

initialize_database()
