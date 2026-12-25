from contextlib import closing
import sqlite3

from fastapi.testclient import TestClient
from database import initialize_database, record_attempt, save_full_practice_set, load_full_practice_set
import api

client = TestClient(api.app)


def test_get_practice_set(monkeypatch):
    sample = {
        "course": "MATH 115",
        "questions": [{"question": "What is 2 + 2?", "solution": "4"}]
    }

    monkeypatch.setattr(
        api,
        "load_full_practice_set",
        lambda practice_set_id: sample
    )

    response = client.get("/practice-sets/3")

    assert response.status_code == 200
    assert response.json() == sample


def test_practice_set_not_found(monkeypatch):
    monkeypatch.setattr(
        api,
        "load_full_practice_set",
        lambda practice_set_id: None
    )

    response = client.get("/practice-sets/999")

    assert response.status_code == 404


def test_pdf_too_large(monkeypatch):
    monkeypatch.setattr(api, "MAX_UPLOAD_BYTES", 10)

    response = client.post(
        "/practice-sets/generate",
        data={
            "start_page": "1",
            "end_page": "1",
            "num_questions": "1",
            "difficulty": "easy"
        },
        files={
            "pdf": ("notes.pdf", b"12345678901", "application/pdf")
        }
    )

    assert response.status_code == 413

def test_create_attempt_question_not_found(monkeypatch, tmp_path):
    db_path = tmp_path / "test.db"
    initialize_database(db_path)

    def record_attempt_in_test_db(question_id, is_correct):
        return record_attempt(question_id, is_correct, db_path=db_path)

    monkeypatch.setattr(api, "record_attempt", record_attempt_in_test_db)

    response = client.post(
        "/attempts",
        json={"question_id": 999, "is_correct": False},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Question not found"}

def test_create_attempt_success(monkeypatch, tmp_path):
    db_path = tmp_path / "test.db"
    initialize_database(db_path)

    def record_attempt_in_test_db(question_id, is_correct):
        return record_attempt(question_id, is_correct, db_path=db_path)

    practice_set = {
        "course": "MATH 115",
        "created_at": "2026-12-21T00:00:00",
        "questions": [
            {
                "question": "What is 2 + 2?",
                "solution": "4",
                "difficulty": "easy",
                "type": "computational",
                "topic": "arithmetic",
            }
        ],
    }
    practice_set_id = save_full_practice_set(practice_set, db_path)
    saved_set = load_full_practice_set(practice_set_id, db_path)
    question_id = saved_set["questions"][0]["id"]

    monkeypatch.setattr(api, "record_attempt", record_attempt_in_test_db)

    response = client.post(
        "/attempts",
        json={"question_id": question_id, "is_correct": False},
    )

    assert response.status_code == 201
    attempt_id = response.json()["id"]
    with closing(sqlite3.connect(db_path)) as connection:
        saved_attempt = connection.execute(
            "SELECT question_id, is_correct FROM attempts WHERE id = ?",
            (attempt_id,),
        ).fetchone()

    assert saved_attempt == (question_id, 0)


def test_fresh_start_sample_and_attempt(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with TestClient(api.app) as local:
        assert local.get("/practice-sets").json() == []
        response = local.post("/practice-sets/sample")
        assert response.status_code == 201
        sample = response.json()
        question = sample["practice_set"]["questions"][0]
        assert local.post("/attempts", json={"question_id": question["id"]}).status_code == 422
        result = local.post("/attempts", json={"question_id": question["id"], "is_correct": True})
        assert result.status_code == 201

    with TestClient(api.app) as restarted:
        assert restarted.get("/practice-sets").json()[0]["id"] == sample["id"]
        assert restarted.get(f"/practice-sets/{sample['id']}").json() == sample["practice_set"]
    with closing(sqlite3.connect("data/coursepilot.db")) as db:
        assert db.execute("SELECT question_id, is_correct FROM attempts").fetchall() == [(question["id"], 1)]


def test_generate_and_reopen_without_provider(monkeypatch, tmp_path):
    import pymupdf
    import practice_service
    from sample import sample_set

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pymupdf.open() as document:
        document.new_page()
        pdf = document.tobytes()

    def generate(images, count, difficulty, *, target_topic=None):
        assert len(images) == 1 and images[0].is_file()
        assert difficulty == "mixed"
        assert count == (2 if target_topic else 3)
        assert target_topic in (None, "Projections")
        return {"questions": sample_set()["questions"][:count]}

    monkeypatch.setattr(practice_service, "generate_practice_questions", generate)
    with TestClient(api.app) as local:
        def submit():
            return local.post(
                "/practice-sets/generate",
                files={"pdf": ("algebra.pdf", pdf, "application/pdf")},
                data={"start_page": 1, "end_page": 1, "num_questions": 3, "difficulty": "mixed"},
            )

        assert submit().status_code == 503
        monkeypatch.setenv("GEMINI_API_KEY", "test-placeholder")
        result = submit()
        assert result.status_code == 200
        data = result.json()
        assert local.get("/practice-sets").json()[0]["course"] == "algebra"
        assert local.get(f"/practice-sets/{data['id']}").json() == data["practice_set"]
        assert len({q["id"] for q in data["practice_set"]["questions"]}) == 3

        course = local.post("/courses", json={"name": "MATH 115"}).json()
        focus_data = {"start_page": 1, "end_page": 1, "num_questions": 2,
                      "difficulty": "mixed", "target_topic": "  Projections  "}
        focused = local.post(
            "/practice-sets/generate",
            files={"pdf": ("notes.pdf", pdf, "application/pdf")},
            data={**focus_data, "course_id": course["id"]},
        )
        assert focused.status_code == 200
        generated = focused.json()
        assert len(generated["practice_set"]["questions"]) == 2
        assert {q["topic"] for q in generated["practice_set"]["questions"]} == {"Projections"}
        rows = {row["id"]: row for row in local.get("/practice-sets").json()}
        assert rows[generated["id"]]["course_id"] == course["id"]


def test_course_assignment_and_running_attempt_progress(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with TestClient(api.app) as local:
        def add_course(name):
            response = local.post("/courses", json={"name": name})
            assert response.status_code == 201
            return response.json()

        math = add_course("  MATH 115  ")
        other = add_course("SYDE 121")
        assert math["name"] == "MATH 115"
        assert local.get("/courses").json() == [math, other]
        assert local.post("/courses", json={"name": "math 115"}).status_code == 409
        assert local.post("/courses", json={"name": " "}).status_code == 422

        math_id = math["id"]
        progress = f"/courses/{math_id}/progress"
        assert local.get(progress).json() == {"course": math, "topics": []}
        assert local.get("/courses/999/progress").status_code == 404

        def create_set(label, topic):
            sample = {
                "course": label,
                "created_at": "2026-12-21T00:00:00",
                "questions": [{
                    "topic": topic, "question": "2 + 2?", "solution": "4",
                    "difficulty": "easy", "type": "computational",
                }],
            }
            set_id = save_full_practice_set(sample)
            question_id = load_full_practice_set(set_id)["questions"][0]["id"]
            return set_id, question_id

        def assign(set_id, course_id):
            return local.patch(f"/practice-sets/{set_id}/course", json={"course_id": course_id})

        set_a, question_a = create_set("Lecture 1", "Vectors")
        set_b, question_b = create_set("Lecture 2", " vectors ")
        set_c, question_c = create_set("Lecture 3", "Vectors")
        assert all(row["course_id"] is None for row in local.get("/practice-sets").json())
        assert assign(set_a, 999).status_code == 404
        assert assign(999, math_id).status_code == 404
        assert assign(set_a, math_id).json() == {"id": set_a, "course_id": math_id}
        assert assign(set_b, math_id).status_code == 200
        assert assign(set_c, other["id"]).status_code == 200

        for question, correct in [(question_a, False), (question_a, True),
                                  (question_b, True), (question_c, True)]:
            result = local.post("/attempts", json={"question_id": question, "is_correct": correct})
            assert result.status_code == 201

        assert local.get(progress).json()["topics"] == [
            {"topic": "Vectors", "attempted": 3, "correct": 2},
        ]
        assert assign(set_b, None).status_code == 200
        assert local.get(progress).json()["topics"] == [
            {"topic": "Vectors", "attempted": 2, "correct": 1},
        ]
        saved = {row["id"]: row for row in local.get("/practice-sets").json()}
        assert saved[set_a]["course"] == "Lecture 1"
        assert saved[set_a]["course_id"] == math_id
        assert saved[set_b]["course_id"] is None


def test_course_mistakes_follow_latest_attempt(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with TestClient(api.app) as local:
        course = local.post("/courses", json={"name": "MATH 115"}).json()
        course_id = course["id"]
        queue_path = f"/courses/{course_id}/mistakes"
        assert local.get("/courses/999/mistakes").status_code == 404
        assert local.get(queue_path).json() == {"course": course, "questions": []}

        def sample_questions(assigned_course):
            sample = local.post("/practice-sets/sample").json()
            assignment = local.patch(
                f"/practice-sets/{sample['id']}/course",
                json={"course_id": assigned_course},
            )
            assert assignment.status_code == 200
            return sample["practice_set"]["questions"]

        first, correct_first, _unattempted = sample_questions(course_id)
        second, *_ = sample_questions(course_id)
        other_course = local.post("/courses", json={"name": "Other course"}).json()
        outside, *_ = sample_questions(other_course["id"])

        def attempt(question, correct):
            response = local.post("/attempts", json={
                "question_id": question["id"], "is_correct": correct,
            })
            assert response.status_code == 201

        attempt(first, False)
        attempt(correct_first, True)
        attempt(outside, False)
        attempt(second, False)
        assert local.get(queue_path).json()["questions"] == [second, first]

        attempt(first, False)
        assert local.get(queue_path).json()["questions"] == [first, second]
        progress_path = f"/courses/{course_id}/progress"
        attempt(first, True)
        assert local.get(queue_path).json()["questions"] == [second]
        assert local.get(progress_path).json()["topics"] == [
            {"topic": "Linear independence", "attempted": 1, "correct": 1},
            {"topic": "Vector projections", "attempted": 4, "correct": 1},
        ]

        attempt(second, True)
        assert local.get(queue_path).json()["questions"] == []
        attempt(first, False)
        assert local.get(queue_path).json()["questions"] == [first]


def test_targeted_practice_recommends_before_checking_available_questions(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with TestClient(api.app) as local:
        course = local.post("/courses", json={"name": "MATH 115"}).json()
        course_id = course["id"]
        path = f"/courses/{course_id}/targeted-practice"

        def save_questions(topic, prompts, assigned_course=course_id):
            set_id = save_full_practice_set({
                "course": "Lecture notes",
                "created_at": "2026-12-21T00:00:00",
                "questions": [
                    {"topic": topic, "question": prompt, "solution": "Worked solution",
                     "difficulty": "medium", "type": "computational"}
                    for prompt in prompts
                ],
            })
            if assigned_course is not None:
                assert local.patch(f"/practice-sets/{set_id}/course", json={
                    "course_id": assigned_course,
                }).status_code == 200
            return [q["id"] for q in load_full_practice_set(set_id)["questions"]]

        def rate(question_id, is_correct):
            assert local.post("/attempts", json={
                "question_id": question_id, "is_correct": is_correct,
            }).status_code == 201

        assert local.get("/courses/999/targeted-practice").status_code == 404
        assert local.get(path).json() == {"course": course, "recommendation": None}
        e_miss, e_fresh_a, e_fresh_b = save_questions("Eigenvalues", ["E1", "E2", "E3"])
        p_miss_a, p_miss_b, p_miss_c = save_questions("Projections", ["P1", "P2", "P3"])
        p_fresh_a, _, _ = save_questions(" projections ", ["P4", " P4 ", "P3"])
        save_questions("Projections", ["P5"], assigned_course=None)
        for question_id in [e_miss] * 4 + [p_miss_a, p_miss_b, p_miss_c]:
            rate(question_id, False)

        # Projections wins the accuracy tie on distinct unresolved mistakes.
        # Exact copies and unassigned sets cannot supply the second fresh question.
        recommended = local.get(path).json()["recommendation"]
        assert recommended["topic"] == "Projections"
        assert recommended["unresolved_count"] == 3
        assert recommended["retry_question"]["id"] == p_miss_c
        assert [q["id"] for q in recommended["fresh_questions"]] == [p_fresh_a]

        p_fresh_b, = save_questions("Projections", ["P6"])
        assert [q["id"] for q in local.get(path).json()["recommendation"]["fresh_questions"]] == [
            p_fresh_a, p_fresh_b,
        ]

        rate(p_miss_c, True)
        # Eigenvalues now has lower running accuracy.
        assert local.get(path).json()["recommendation"]["topic"] == "Eigenvalues"
        rate(e_miss, True)
        rate(e_miss, True)
        # Projections still needs practice after every original mistake is resolved.
        for question_id in (p_miss_a, p_miss_b, p_fresh_a, p_fresh_b):
            rate(question_id, True)
        for _ in range(9):
            rate(p_miss_a, False)
        rate(p_miss_a, True)
        recommended = local.get(path).json()["recommendation"]
        assert recommended["topic"] == "Projections"
        assert recommended["correct"] == 6
        assert recommended["attempted"] == 18
        assert recommended["unresolved_count"] == 0
        assert recommended["retry_question"] is None
        assert recommended["fresh_questions"] == []
