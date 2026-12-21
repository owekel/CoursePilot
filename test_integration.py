from pathlib import Path
from tempfile import TemporaryDirectory
from storage import load_practice_set
from database import initialize_database, save_full_practice_set, load_full_practice_set

practice_set = load_practice_set("data/practice_set.json")

practice_set.setdefault("course", "MATH 115")
practice_set.setdefault("created_at", "Unknown")

with TemporaryDirectory() as temp_dir:
    db_path = Path(temp_dir) / "test.db"

    initialize_database(db_path)

    practice_set_id = save_full_practice_set(practice_set, db_path)
    loaded_set = load_full_practice_set(practice_set_id, db_path)

    assert loaded_set["questions"] == practice_set["questions"]

    print(f"Successfully saved and loaded practice set {practice_set_id}!")