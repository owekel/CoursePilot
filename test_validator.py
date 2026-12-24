from validator import validate_practice_set


def test_rejects_non_dictionary_response():
    assert validate_practice_set(None, 1) is False
