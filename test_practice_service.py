from pathlib import Path
import practice_service


def test_temporary_file_isolation(monkeypatch):
    directories = []

    def fake_render(pdf_path, start_page, end_page, output_dir="data"):
        directory = Path(output_dir)
        directories.append(directory)

        assert directory.exists()

        image_path = directory / "page_1.png"
        image_path.write_bytes(b"fake image")

        return [image_path]

    def fake_generate(image_paths, num_questions, difficulty, *, target_topic=None):
        assert image_paths[0].exists()

        return {"questions": []}

    monkeypatch.setattr(
        practice_service, "render_pdf_pages", fake_render
    )
    monkeypatch.setattr(
        practice_service, "generate_practice_questions", fake_generate
    )
    monkeypatch.setattr(
        practice_service, "validate_practice_set", lambda *_: True
    )
    monkeypatch.setattr(
        practice_service, "save_full_practice_set", lambda _: 1
    )

    def fake_load(practice_set_id):
        assert practice_set_id == 1
        return {"questions": []}

    monkeypatch.setattr(practice_service, "load_full_practice_set", fake_load)

    # Simulate two independent generation requests
    for _ in range(2):
        practice_service.create_practice_set(
            "example.pdf", 1, 1, 1, "easy"
        )

    # Each request should have a different directory
    assert directories[0] != directories[1]

    # Both temporary directories should be deleted afterward
    assert all(not directory.exists() for directory in directories)
