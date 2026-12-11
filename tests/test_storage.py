import json

import pytest

from storage import load_notes, save_notes


def make_note(note_id, text, tags=None):
    return {
        "id": note_id,
        "title": f"Заметка {note_id}",
        "text": text,
        "tags": tags or [],
        "created_at": "2026-12-11",
    }


EMPTY_NOTES = []
ONE_NOTE = [make_note(1, "Купить хлеб", ["покупки"])]
SEVERAL_NOTES = [
    make_note(1, "Купить хлеб", ["покупки"]),
    make_note(2, "Сделать лабораторную работу", ["учёба", "python"]),
    make_note(3, "Позвонить родителям", ["семья"]),
]


@pytest.mark.parametrize(
    "notes",
    [EMPTY_NOTES, ONE_NOTE, SEVERAL_NOTES],
    ids=["empty", "one", "several"],
)
def test_save_and_load_roundtrip(tmp_path, notes):
    path = tmp_path / "notes.json"

    save_notes(notes, path)

    assert load_notes(path) == notes


@pytest.mark.parametrize(
    "notes",
    [EMPTY_NOTES, ONE_NOTE, SEVERAL_NOTES],
    ids=["empty", "one", "several"],
)
def test_save_creates_valid_json(tmp_path, notes):
    path = tmp_path / "notes.json"

    save_notes(notes, path)

    with path.open("r", encoding="utf-8") as file:
        assert json.load(file) == notes


def test_save_and_load_preserves_cyrillic(tmp_path):
    path = tmp_path / "notes.json"
    notes = [make_note(1, "Привет, мир!", ["другое"])]

    save_notes(notes, path)

    saved_text = path.read_text(encoding="utf-8")
    assert "Привет, мир!" in saved_text
    assert load_notes(path) == notes


def test_load_missing_file_raises(tmp_path):
    path = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        load_notes(path)


def test_load_broken_json_raises(tmp_path):
    path = tmp_path / "notes.json"
    path.write_text("{ это не JSON", encoding="utf-8")

    with pytest.raises(ValueError):
        load_notes(path)


def test_load_non_list_json_raises(tmp_path):
    path = tmp_path / "notes.json"
    path.write_text('{"notes": []}', encoding="utf-8")

    with pytest.raises(ValueError):
        load_notes(path)


def test_load_note_without_required_fields_raises(tmp_path):
    path = tmp_path / "notes.json"
    path.write_text('[{"id": 1, "title": "Без текста"}]', encoding="utf-8")

    with pytest.raises(ValueError):
        load_notes(path)


def test_load_note_with_non_list_tags_raises(tmp_path):
    path = tmp_path / "notes.json"
    path.write_text(
        '[{"id": 1, "title": "Заметка", "text": "Текст", "tags": "тег"}]',
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_notes(path)
