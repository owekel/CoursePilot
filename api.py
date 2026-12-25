from contextlib import asynccontextmanager
import os
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi import FastAPI, HTTPException, File, Form, UploadFile
from database import (
    get_practice_sets, initialize_database, load_full_practice_set,
    record_attempt, save_full_practice_set,
    assign_set_to_course, create_course, get_course_progress, list_courses,
    get_course_mistakes, get_targeted_practice,
)
from sample import sample_set
from pdf_reader import get_page_count
from practice_service import create_practice_set
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, StringConstraints
from typing import Annotated



@asynccontextmanager
async def lifespan(app):
    initialize_database()
    yield


app = FastAPI(lifespan=lifespan)


class AttemptCreate(BaseModel):
    question_id: int
    is_correct: bool


class CourseCreate(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class CourseAssignment(BaseModel):
    course_id: int | None = Field(gt=0)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["*"],
)

MAX_UPLOAD_BYTES = 20 * 1024 * 1024

@app.get("/courses")
def get_courses():
    return list_courses()


@app.post("/courses", status_code=201)
def add_course(course: CourseCreate):
    try:
        return create_course(course.name)
    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            raise HTTPException(409, "A course with that name already exists") from error
        raise


@app.get("/courses/{course_id}/progress")
def course_progress(course_id: int):
    progress = get_course_progress(course_id)
    if progress is None:
        raise HTTPException(404, "Course not found")
    return progress


@app.get("/courses/{course_id}/mistakes")
def course_mistakes(course_id: int):
    review = get_course_mistakes(course_id)
    if review is None:
        raise HTTPException(404, "Course not found")
    return review


@app.get("/courses/{course_id}/targeted-practice")
def course_targeted_practice(course_id: int):
    practice = get_targeted_practice(course_id)
    if practice is None:
        raise HTTPException(404, "Course not found")
    return practice


@app.patch("/practice-sets/{practice_set_id}/course")
def update_set_course(practice_set_id: int, assignment: CourseAssignment):
    try:
        updated = assign_set_to_course(practice_set_id, assignment.course_id)
    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY:
            raise HTTPException(404, "Course not found") from error
        raise

    if not updated:
        raise HTTPException(404, "Practice set not found")
    return {"id": practice_set_id, "course_id": assignment.course_id}


@app.get("/practice-sets")
def list_practice_sets():
    rows = get_practice_sets()

    practice_sets = []

    for row in rows:
        practice_sets.append({
            "id": row[0],
            "course": row[1],
            "created_at": row[2],
            "start_page": row[3],
            "end_page": row[4],
            "requested_difficulty": row[5],
            "requested_count": row[6],
            "course_id": row[7]
        })

    return practice_sets

@app.get("/practice-sets/{practice_set_id}")
def get_practice_set(practice_set_id: int):
    practice_set = load_full_practice_set(practice_set_id)

    if practice_set is None:
        raise HTTPException(
            status_code=404,
            detail="Practice set not found"
        )

    return practice_set


@app.post("/practice-sets/sample", status_code=201)
def create_sample():
    set_id = save_full_practice_set(sample_set())
    return {"id": set_id, "practice_set": load_full_practice_set(set_id)}


@app.post("/practice-sets/generate")
def generate_practice_set(
    pdf: UploadFile = File(...),
    start_page: int = Form(..., ge=1),
    end_page: int = Form(..., ge=1),
    num_questions: int = Form(..., ge=1, le=10),
    difficulty: str = Form(...),
    target_topic: str | None = Form(None),
    course_id: int | None = Form(None, gt=0),
):
    if target_topic is not None:
        target_topic = target_topic.strip()
        if not target_topic:
            raise HTTPException(422, "Provide a topic to focus on")
    if course_id is not None and not any(course["id"] == course_id for course in list_courses()):
        raise HTTPException(404, "Course not found")

    if difficulty not in ("easy", "medium", "hard", "mixed"):
        raise HTTPException(400, "Invalid difficulty")

    if end_page < start_page or end_page - start_page + 1 > 10:
        raise HTTPException(400, "Select 1-10 pages in order")

    if not pdf.filename or Path(pdf.filename).suffix.lower() != ".pdf":
        raise HTTPException(400, "Please upload a PDF")

    with TemporaryDirectory() as temp_dir:
        pdf_path = Path(temp_dir) / Path(pdf.filename).name

        total_bytes = 0

        with pdf_path.open("wb") as output:
            while chunk := pdf.file.read(1024 * 1024):
                total_bytes += len(chunk)

                if total_bytes > MAX_UPLOAD_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail="PDF exceeds the 20 MB upload limit"
                    )

                output.write(chunk)

        try:
            total_pages = get_page_count(pdf_path)
        except Exception:
            raise HTTPException(400, "Unable to read PDF")

        if end_page > total_pages:
            raise HTTPException(400, "Page range exceeds PDF length")

        if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
            raise HTTPException(503, "PDF generation needs a Gemini free-tier key. You can use the sample on Home.")

        try:
            practice_set_id, practice_set = create_practice_set(
                pdf_path, start_page, end_page,
                num_questions, difficulty, target_topic=target_topic, course_id=course_id
            )
        except ValueError as error:
            raise HTTPException(502, "Could not generate a valid practice set.") from error

        return {
            "id": practice_set_id,
            "practice_set": practice_set
        }

@app.post("/attempts", status_code=201)
def create_attempt(attempt: AttemptCreate):
    try:
        attempt_id = record_attempt(attempt.question_id, attempt.is_correct)
    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY:
            raise HTTPException(status_code=404, detail="Question not found") from error
        raise

    return {"id": attempt_id}
