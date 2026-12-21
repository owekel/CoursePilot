from database import initialize_database, load_full_practice_set, save_full_practice_set


def test_practice_set_round_trip_assigns_question_id(tmp_path):
    db_path = tmp_path / "test.db"
    initialize_database(db_path)
    question = {
        "question": "What is 2 + 2?",
        "solution": "4",
        "difficulty": "easy",
        "type": "computational",
        "topic": "arithmetic",
    }
    practice_set = {
        "course": "MATH 115",
        "created_at": "2026-12-21T00:00:00",
        "questions": [question],
    }

    practice_set_id = save_full_practice_set(practice_set, db_path)
    loaded_set = load_full_practice_set(practice_set_id, db_path)

    assert loaded_set["questions"] == [{"id": 1, **question}]
