from contextlib import closing
import sqlite3
from pathlib import Path
from datetime import datetime


def initialize_database(db_path = "data/coursepilot.db"):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL COLLATE NOCASE UNIQUE
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS practice_sets (
    id INTEGER PRIMARY KEY,
    course TEXT NOT NULL,
    created_at TEXT NOT NULL,
    start_page INTEGER,
    end_page INTEGER,
    requested_difficulty TEXT,
    requested_count INTEGER,
    course_id INTEGER REFERENCES courses(id)
    );
    """
    )

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY,
    practice_set_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    solution TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    type TEXT NOT NULL,
    topic TEXT NOT NULL,
    FOREIGN KEY (practice_set_id) REFERENCES practice_sets(id)
    );
    """
    )

    cursor.execute("PRAGMA table_info(practice_sets)")
    existing_columns = {row[1] for row in cursor.fetchall()}

    columns_to_add = {
        "start_page": "INTEGER",
        "end_page": "INTEGER",
        "requested_difficulty": "TEXT",
        "requested_count": "INTEGER",
        "course_id": "INTEGER REFERENCES courses(id)"
    }
    for column_name, column_type in columns_to_add.items():
        if column_name not in existing_columns:
            cursor.execute(
                f"ALTER TABLE practice_sets ADD COLUMN {column_name} {column_type}"
            )

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY,
            question_id INTEGER NOT NULL,
            is_correct INTEGER NOT NULL CHECK (is_correct IN (0, 1)),
            attempted_at TEXT NOT NULL,
            FOREIGN KEY (question_id) REFERENCES questions(id)
        );
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS sets_by_course ON practice_sets(course_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS questions_by_set ON questions(practice_set_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS attempts_by_question ON attempts(question_id)")
    connection.commit()
    connection.close()




def save_full_practice_set(practice_set, db_path = "data/coursepilot.db"):
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")

    cursor = connection.cursor()

    try:
        course = practice_set["course"]
        created_at = practice_set["created_at"]
        start_page = practice_set.get("start_page")
        end_page = practice_set.get("end_page")
        requested_difficulty = practice_set.get("requested_difficulty")
        requested_count = practice_set.get("requested_count")

        cursor.execute(
        "INSERT INTO practice_sets (course, created_at, start_page, end_page, requested_difficulty, requested_count) VALUES (?, ?, ?, ?, ?, ?)",
        (course, created_at, start_page, end_page, requested_difficulty, requested_count)
        )   

        practice_set_id = cursor.lastrowid

        for question in practice_set["questions"]:
            cursor.execute(
                "INSERT INTO questions (practice_set_id, question, solution, difficulty, type, topic) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    practice_set_id,
                    question["question"],
                    question["solution"],
                    question["difficulty"],
                    question["type"],
                    question["topic"]
                )
            )

        connection.commit()

        return practice_set_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



def get_practice_sets():
    connection = sqlite3.connect("data/coursepilot.db")
    
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, course, created_at, start_page, end_page,
               requested_difficulty, requested_count, course_id
        FROM practice_sets
    """)

    rows = cursor.fetchall()

    connection.close()

    return rows


def get_questions_for_set(practice_set_id, db_path = "data/coursepilot.db"):
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM questions WHERE practice_set_id = ?",
        (practice_set_id,)
    )

    rows = cursor.fetchall()

    connection.close()

    return rows



def load_full_practice_set(practice_set_id, db_path="data/coursepilot.db"):
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    cursor.execute(
            "SELECT * FROM practice_sets WHERE id = ?",
            (practice_set_id,)
        )

    row = cursor.fetchone()

    if row is None:
        connection.close()
        return None

    
    course = row[1]
    created_at = row[2]
    start_page = row[3]
    end_page = row[4]
    requested_difficulty = row[5]
    requested_count = row[6]

    cursor.execute(
        "SELECT * FROM questions WHERE practice_set_id = ?",
        (practice_set_id,)
    )

    question_rows = cursor.fetchall()

    questions = []

    for row in question_rows:
        question = {
            "id": row[0],
            "question": row[2],
            "solution": row[3],
            "difficulty": row[4],
            "type": row[5],
            "topic": row[6]
        }

        questions.append(question)

    practice_set = {
    "course": course,
    "created_at": created_at,
    "start_page": start_page,
    "end_page": end_page,
    "requested_difficulty": requested_difficulty,
    "requested_count": requested_count,
    "questions": questions
    }

    connection.close()

    return practice_set


def record_attempt(question_id, is_correct, db_path="data/coursepilot.db"):
    connection = sqlite3.connect(db_path)

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        cursor = connection.cursor()

        attempted_at = datetime.now().isoformat(timespec="seconds")

        cursor.execute(
            """
            INSERT INTO attempts (question_id, is_correct, attempted_at)
            VALUES (?, ?, ?)
            """,
            (question_id, is_correct, attempted_at)
        )

        attempt_id = cursor.lastrowid

        connection.commit()

        return attempt_id

    finally:
        connection.close()



def create_course(name, db_path="data/coursepilot.db"):
    with closing(sqlite3.connect(db_path)) as connection, connection:
        cursor = connection.execute("INSERT INTO courses (name) VALUES (?)", (name,))
        return {"id": cursor.lastrowid, "name": name}


def list_courses(db_path="data/coursepilot.db"):
    with closing(sqlite3.connect(db_path)) as connection:
        connection.row_factory = sqlite3.Row
        return [dict(row) for row in connection.execute(
            "SELECT id, name FROM courses ORDER BY name"
        )]


def assign_set_to_course(set_id, course_id, db_path="data/coursepilot.db"):
    with closing(sqlite3.connect(db_path)) as connection, connection:
        connection.execute("PRAGMA foreign_keys = ON")
        updated = connection.execute(
            "UPDATE practice_sets SET course_id = ? WHERE id = ?",
            (course_id, set_id),
        )
        return updated.rowcount == 1


def get_course_progress(course_id, db_path="data/coursepilot.db"):
    with closing(sqlite3.connect(db_path)) as connection:
        connection.row_factory = sqlite3.Row
        course = connection.execute(
            "SELECT id, name FROM courses WHERE id = ?", (course_id,)
        ).fetchone()
        if course is None:
            return None

        topics = connection.execute("""
            WITH course_attempts AS (
                SELECT COALESCE(NULLIF(TRIM(q.topic), ''), 'Uncategorized') AS topic,
                       a.is_correct
                FROM practice_sets s
                JOIN questions q ON q.practice_set_id = s.id
                JOIN attempts a ON a.question_id = q.id
                WHERE s.course_id = ?
            )
            SELECT MIN(topic) AS topic, COUNT(*) AS attempted,
                   SUM(is_correct) AS correct
            FROM course_attempts
            GROUP BY course_attempts.topic COLLATE NOCASE
            ORDER BY topic COLLATE NOCASE
        """, (course_id,))
        return {"course": dict(course), "topics": [dict(row) for row in topics]}


def get_course_mistakes(course_id, db_path="data/coursepilot.db"):
    with closing(sqlite3.connect(db_path)) as connection:
        connection.row_factory = sqlite3.Row
        course = connection.execute(
            "SELECT id, name FROM courses WHERE id = ?", (course_id,)
        ).fetchone()
        if course is None:
            return None

        questions = connection.execute("""
            SELECT q.id, q.question, q.solution, q.difficulty, q.type, q.topic
            FROM practice_sets s
            JOIN questions q ON q.practice_set_id = s.id
            JOIN attempts latest ON latest.id = (
                SELECT MAX(a.id) FROM attempts a WHERE a.question_id = q.id
            )
            WHERE s.course_id = ? AND latest.is_correct = 0
            ORDER BY latest.id DESC
        """, (course_id,))
        return {"course": dict(course), "questions": [dict(row) for row in questions]}


if __name__ == "__main__":
    initialize_database()
    practice_sets = get_practice_sets()
    print(practice_sets)
