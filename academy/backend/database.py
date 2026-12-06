import sqlite3
from config import DATABASE


def connect():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def query(sql, args=()):
    db = connect()
    try:
        return [dict(r) for r in db.execute(sql, args).fetchall()]
    finally:
        db.close()


def execute(sql, args=()):
    db = connect()
    try:
        cur = db.execute(sql, args)
        db.commit()
        return cur.lastrowid
    finally:
        db.close()


def create_tables():
    db = connect()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS teachers (
        id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT);

    CREATE TABLE IF NOT EXISTS student_logins (
        student_id INTEGER UNIQUE, username TEXT UNIQUE, password TEXT);

    CREATE TABLE IF NOT EXISTS classes (
        id INTEGER PRIMARY KEY, name TEXT, section TEXT);

    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY, name TEXT, class_id INTEGER,
        address TEXT, phone TEXT, parent_phone TEXT,
        attendance TEXT, fees TEXT, results TEXT, notes TEXT);

    CREATE TABLE IF NOT EXISTS custom_columns (
        id INTEGER PRIMARY KEY, name TEXT);

    CREATE TABLE IF NOT EXISTS student_values (
        student_id INTEGER, column_id INTEGER, value TEXT);

    CREATE TABLE IF NOT EXISTS schedule (
        id INTEGER PRIMARY KEY, class_id INTEGER, day TEXT,
        start_time TEXT, end_time TEXT, subject TEXT);

    CREATE TABLE IF NOT EXISTS groups (
        id INTEGER PRIMARY KEY, class_id INTEGER, name TEXT);

    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY, group_id INTEGER, category TEXT,
        original_name TEXT, stored_name TEXT);

    CREATE TABLE IF NOT EXISTS attendance_records (
        student_id INTEGER, date TEXT, status TEXT, UNIQUE(student_id, date));

    CREATE TABLE IF NOT EXISTS fee_records (
        id INTEGER PRIMARY KEY, student_id INTEGER, month TEXT,
        amount REAL, status TEXT, paid_date TEXT);

    CREATE TABLE IF NOT EXISTS announcements (
        id INTEGER PRIMARY KEY, class_id INTEGER, title TEXT, message TEXT, date TEXT);
    """)
    try:  # lets teachers choose which custom columns students can see
        db.execute("ALTER TABLE custom_columns ADD COLUMN visible INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    db.commit()
    db.close()
