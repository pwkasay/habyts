import sqlite3
from datetime import datetime, timedelta


def init_db():
    """Initialize database with tables and default habits"""
    conn = sqlite3.connect("habits.db")
    c = conn.cursor()

    # Habits table with implementation intentions
    c.execute(
        """CREATE TABLE IF NOT EXISTS habits
                 (
                     id
                     INTEGER
                     PRIMARY
                     KEY,
                     name
                     TEXT,
                     implementation_intention
                     TEXT,
                     order_num
                     INTEGER
                 )"""
    )

    # Completions table (date, habit_id, percentage)
    c.execute(
        """CREATE TABLE IF NOT EXISTS completions
    (
        id
        INTEGER
        PRIMARY
        KEY,
        date
        TEXT,
        habit_id
        INTEGER,
        percentage
        INTEGER,
        UNIQUE
                 (
        date,
        habit_id
                 ))"""
    )

    # Energy audits table
    c.execute(
        """CREATE TABLE IF NOT EXISTS energy_audits
                 (
                     id
                     INTEGER
                     PRIMARY
                     KEY,
                     date
                     TEXT
                     UNIQUE,
                     physical
                     INTEGER,
                     emotional
                     INTEGER,
                     mental
                     INTEGER,
                     spiritual
                     INTEGER
                 )"""
    )

    # Reflections table
    c.execute(
        """CREATE TABLE IF NOT EXISTS reflections
                 (
                     id
                     INTEGER
                     PRIMARY
                     KEY,
                     week_start
                     TEXT
                     UNIQUE,
                     energy_gave
                     TEXT,
                     energy_drained
                     TEXT,
                     adjust_next
                     TEXT
                 )"""
    )

    # Initialize default habits if none exist
    c.execute("SELECT COUNT(*) FROM habits")
    if c.fetchone()[0] == 0:
        default_habits = [
            (
                "Morning Ritual",
                "If 6:30 AM, then meditate + move + fuel + 800 words",
                1,
            ),
            ("800 Words", "If 7:00 AM at kitchen table, then write 800 words", 2),
            ("Exercise", "If morning after writing, then 20-30 min movement", 3),
            ("Social Connection", "If see friend text, then respond within 2 hours", 4),
            (
                "Evening Bookend",
                "If 8:00 PM, then digital sunset + reflect + prepare",
                5,
            ),
        ]
        c.executemany(
            "INSERT INTO habits (name, implementation_intention, order_num) VALUES (?, ?, ?)",
            default_habits,
        )

    conn.commit()
    conn.close()


def get_week_dates(reference_date=None):
    """Get week's dates (Monday-Sunday) for a given date or current week"""
    if reference_date is None:
        reference_date = datetime.now().date()
    elif isinstance(reference_date, str):
        reference_date = datetime.strptime(reference_date, "%Y-%m-%d").date()

    monday = reference_date - timedelta(days=reference_date.weekday())
    return [monday + timedelta(days=i) for i in range(7)]


def get_db():
    """Get database connection with row factory"""
    conn = sqlite3.connect("habits.db")
    conn.row_factory = sqlite3.Row
    return conn
