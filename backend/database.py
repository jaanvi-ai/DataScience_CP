
# import sqlite3
# import os

# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# DB_PATH = os.path.join(BASE_DIR, "attendance.db")


# def get_connection():
#     conn = sqlite3.connect(DB_PATH)
#     conn.execute("PRAGMA foreign_keys = ON")
#     return conn


# def create_database():
#     conn = get_connection()
#     cursor = conn.cursor()

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS students (
#             student_id INTEGER PRIMARY KEY AUTOINCREMENT,
#             roll_no TEXT UNIQUE,
#             student_name TEXT NOT NULL,
#             year TEXT NOT NULL,
#             email TEXT
#         )
#     """)

#     # Add missing columns if an older database already exists
#     cursor.execute("PRAGMA table_info(students)")
#     columns = [column[1] for column in cursor.fetchall()]

#     if "roll_no" not in columns:
#         cursor.execute("ALTER TABLE students ADD COLUMN roll_no TEXT")

#     if "email" not in columns:
#         cursor.execute("ALTER TABLE students ADD COLUMN email TEXT")

#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS attendance (
#             attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
#             student_id INTEGER,
#             subject TEXT NOT NULL,
#             date TEXT NOT NULL,
#             status TEXT NOT NULL,
#             FOREIGN KEY(student_id)
#                 REFERENCES students(student_id)
#         )
#     """)

#     conn.commit()
#     conn.close()

#     print("Database updated successfully!")


# if __name__ == "__main__":
#     create_database()


import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "attendance.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT UNIQUE,
            student_name TEXT NOT NULL,
            year TEXT NOT NULL,
            email TEXT
        )
    """)

    cursor.execute("PRAGMA table_info(students)")
    columns = [column[1] for column in cursor.fetchall()]

    if "roll_no" not in columns:
        cursor.execute("ALTER TABLE students ADD COLUMN roll_no TEXT")

    if "email" not in columns:
        cursor.execute("ALTER TABLE students ADD COLUMN email TEXT")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY(student_id)
                REFERENCES students(student_id)
        )
    """)

    # Performance table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS performance (
            performance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL UNIQUE,
            data_science INTEGER NOT NULL,
            cn INTEGER NOT NULL,
            oops INTEGER NOT NULL,
            dsa INTEGER NOT NULL,
            oops_lab INTEGER NOT NULL,
            cn_lab INTEGER NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(student_id)
                REFERENCES students(student_id)
        )
    """)

    conn.commit()
    conn.close()

    print("Database updated successfully!")


if __name__ == "__main__":
    create_database()
