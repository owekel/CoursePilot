
from pathlib import Path
from datetime import datetime
from tempfile import TemporaryDirectory
from pdf_reader import render_pdf_pages
from practice_generator import generate_practice_questions
from validator import validate_practice_set
from database import save_full_practice_set, load_full_practice_set


def create_practice_set(
    pdf_path, start_page, end_page, num_questions, difficulty, *, target_topic=None, course_id=None
):
    pdf_path = Path(pdf_path)

    # 1. PDF rendering
    with TemporaryDirectory(prefix="coursepilot_") as temp_dir:
        image_paths = render_pdf_pages(
            pdf_path,
            start_page,
            end_page,
            output_dir=temp_dir
        )

        # 2. Gemini generation
        practice_set = generate_practice_questions(
            image_paths,
            num_questions,
            difficulty,
            target_topic=target_topic,
        )

    # 3. Validate the generated questions
    if not validate_practice_set(practice_set, num_questions):
        raise ValueError("Failed to generate a valid practice set.")

    # 4. Add metadata
    practice_set["course"] = pdf_path.stem
    practice_set["start_page"] = start_page
    practice_set["end_page"] = end_page
    practice_set["created_at"] = datetime.now().isoformat(
        timespec="seconds"
    )
    practice_set["requested_difficulty"] = difficulty
    practice_set["requested_count"] = num_questions
    if course_id is not None:
        practice_set["course_id"] = course_id
    if target_topic is not None:
        for question in practice_set["questions"]:
            question["topic"] = target_topic

    # 5. Save to SQLite
    practice_set_id = save_full_practice_set(practice_set)
    practice_set = load_full_practice_set(practice_set_id)

    return practice_set_id, practice_set
