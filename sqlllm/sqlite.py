
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "student.db")


def create_database():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Enable foreign key support
    cursor.execute("PRAGMA foreign_keys = ON")

    # Create STUDENT table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS STUDENT (
            STUDENT_ID INTEGER PRIMARY KEY,
            NAME TEXT NOT NULL,
            SECTION TEXT,
            AGE INTEGER
        )
    """)

    # Create COURSE table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS COURSE (
            COURSE_ID INTEGER PRIMARY KEY,
            COURSE_NAME TEXT NOT NULL,
            TEACHER TEXT
        )
    """)

    # Create ENROLLMENT table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ENROLLMENT (
            ENROLLMENT_ID INTEGER PRIMARY KEY,
            STUDENT_ID INTEGER,
            COURSE_ID INTEGER,
            MARKS INTEGER,

            FOREIGN KEY (STUDENT_ID)
                REFERENCES STUDENT(STUDENT_ID),

            FOREIGN KEY (COURSE_ID)
                REFERENCES COURSE(COURSE_ID)
        )
    """)

    # Insert students
    cursor.executemany("""
        INSERT OR IGNORE INTO STUDENT
        (STUDENT_ID, NAME, SECTION, AGE)
        VALUES (?, ?, ?, ?)
    """, [
        (1, "Nisar", "A", 22),
        (2, "Krishr", "B", 24),
        (3, "Ali", "A", 23),
        (4, "Vikash", "A", 25),
        (5, "Ahmad", "B", 21)
    ])

    # Insert courses
    cursor.executemany("""
        INSERT OR IGNORE INTO COURSE
        (COURSE_ID, COURSE_NAME, TEACHER)
        VALUES (?, ?, ?)
    """, [
        (1, "Data Science", "Krish"),
        (2, "Machine Learning", "Nisar"),
        (3, "Deep Learning", "Eltaf")
    ])

    # Insert enrollments
    cursor.executemany("""
        INSERT OR IGNORE INTO ENROLLMENT
        (ENROLLMENT_ID, STUDENT_ID, COURSE_ID, MARKS)
        VALUES (?, ?, ?, ?)
    """, [
        (1, 1, 1, 90),
        (2, 1, 2, 85),
        (3, 2, 1, 95),
        (4, 2, 3, 88),
        (5, 3, 2, 86),
        (6, 4, 1, 50),
        (7, 5, 3, 75)
    ])

    connection.commit()
    connection.close()

    print("Database created successfully!")
    print(f"Database location: {DB_PATH}")


if __name__ == "__main__":
    create_database()
