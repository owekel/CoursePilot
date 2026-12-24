from storage import list_practice_sets, load_practice_set, save_practice_set


def test_list_saved_json_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sample = {"questions": []}
    folder = tmp_path / "data" / "practice_sets"
    for filename in ("b.json", "a.json"):
        save_practice_set(sample, folder / filename)
    (folder / "notes.txt").touch()

    assert list_practice_sets() == [folder.relative_to(tmp_path) / name
                                   for name in ("a.json", "b.json")]
    assert load_practice_set(folder / "a.json") == sample
