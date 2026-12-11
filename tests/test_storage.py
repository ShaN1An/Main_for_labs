import json

import pytest

from models import Note, PinnedNote
from storage import Storage


DATE = "2026-12-11"


def make_note(note_id, text, tags=None, pinned=False):
    note_class = PinnedNote if pinned else Note
    return note_class(note_id, f"Заметка {note_id}", text, tags or [], DATE)


EMPTY_NOTES = []
ONE_NOTE = [make_note(1, "Купить хлеб", ["покупки"])]
SEVERAL_NOTES = [
    make_note(1, "Купить хлеб", ["покупки"]),
    make_note(2, "Сделать лабораторную работу", ["учёба", "python"]),
    make_note(3, "Позвонить родителям", ["семья"], pinned=True),
]


@pytest.mark.parametrize(
    "notes",
    [EMPTY_NOTES, ONE_NOTE, SEVERAL_NOTES],
    ids=["empty", "one", "several"],
)
def test_save_and_load_roundtrip(tmp_path, notes):
    storage = Storage(tmp_path / "notes.json")

    storage.save(notes)
    loaded = storage.load()

    assert loaded == notes
    assert [type(note) for note in loaded] == [type(note) for note in notes]


def test_storage_path_property(tmp_path):
    path = tmp_path / "notes.json"
    storage = Storage(path)

    assert storage.path == path


def test_save_writes_json_with_expected_fields(tmp_path):
    path = tmp_path / "notes.json"
    storage = Storage(path)

    storage.save(SEVERAL_NOTES)

    data = json.loads(path.read_text(encoding="utf-8"))
    assert data[0]["id"] == 1
    assert data[0]["title"] == "Заметка 1"
    assert data[0]["text"] == "Купить хлеб"
    assert data[0]["tags"] == ["покупки"]
    assert data[0]["created_at"] == DATE
    assert data[0]["pinned"] is False
    assert data[2]["pinned"] is True


def test_save_creates_parent_directory(tmp_path):
    path = tmp_path / "data" / "notes.json"
    storage = Storage(path)

    storage.save(ONE_NOTE)

    assert path.exists()


def test_save_preserves_cyrillic(tmp_path):
    path = tmp_path / "notes.json"
    storage = Storage(path)
    notes = [make_note(1, "Привет, мир!", ["другое"])]

    storage.save(notes)

    saved_text = path.read_text(encoding="utf-8")
    assert "Привет, мир!" in saved_text
    assert storage.load() == notes


def test_load_missing_file_raises(tmp_path):
    storage = Storage(tmp_path / "missing.json")

    with pytest.raises(FileNotFoundError):
        storage.load()


def test_load_broken_json_raises(tmp_path):
    path = tmp_path / "notes.json"
    path.write_text("{ это не JSON", encoding="utf-8")
    storage = Storage(path)

    with pytest.raises(ValueError):
        storage.load()


def test_load_non_list_json_raises(tmp_path):
    path = tmp_path / "notes.json"
    path.write_text('{"notes": []}', encoding="utf-8")
    storage = Storage(path)

    with pytest.raises(ValueError):
        storage.load()


@pytest.mark.parametrize(
    "payload",
    [
        '[1, 2, 3]',
        '[{"id": 1, "title": "Без текста"}]',
        '[{"id": 1, "title": "Заметка", "text": "Текст", "tags": "тег"}]',
    ],
)
def test_load_invalid_note_raises(tmp_path, payload):
    path = tmp_path / "notes.json"
    path.write_text(payload, encoding="utf-8")
    storage = Storage(path)

    with pytest.raises(ValueError):
        storage.load()


def test_load_old_format_without_pinned_field(tmp_path):
    path = tmp_path / "notes.json"
    path.write_text(
        '[{"id": 1, "title": "Купить хлеб", "text": "Купить хлеб", '
        '"tags": ["покупки"], "created_at": "2026-12-11"}]',
        encoding="utf-8",
    )
    storage = Storage(path)

    loaded = storage.load()

    assert loaded == [
        Note(1, "Купить хлеб", "Купить хлеб", ["покупки"], "2026-12-11")
    ]
    assert type(loaded[0]) is Note


def test_load_pinned_note(tmp_path):
    path = tmp_path / "notes.json"
    path.write_text(
        '[{"id": 1, "title": "Важное", "text": "Срочно", '
        '"tags": [], "created_at": "2026-12-11", "pinned": true}]',
        encoding="utf-8",
    )
    storage = Storage(path)

    loaded = storage.load()

    assert type(loaded[0]) is PinnedNote
    assert loaded[0].is_important() is True


def test_save_rejects_not_note(tmp_path):
    storage = Storage(tmp_path / "notes.json")

    with pytest.raises(TypeError):
        storage.save(["просто строка"])
