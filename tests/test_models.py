import pytest

from models import Note, NoteManager, PinnedNote


DATE = "2026-12-11"


def make_notes():
    return [
        Note(1, "Купить хлеб", "Купить хлеб и молоко", ["покупки", "быт"], DATE),
        Note(
            2,
            "Лабораторная работа",
            "Сделать лабораторную работу по Python",
            ["учёба", "python"],
            DATE,
        ),
        PinnedNote(
            3,
            "Позвонить родителям",
            "Позвонить родителям вечером",
            ["семья"],
            DATE,
        ),
    ]


@pytest.fixture
def manager():
    return NoteManager(make_notes())


@pytest.mark.parametrize(
    "note, expected",
    [
        (
            Note(1, "Купить хлеб", "Купить хлеб и молоко", ["покупки"], DATE),
            "[1] Купить хлеб — Купить хлеб и молоко "
            "(теги: покупки; создано: 2026-12-11)",
        ),
        (
            PinnedNote(2, "Важное", "Срочная задача", [], DATE),
            "[ЗАКРЕПЛЕНО] [2] Важное — Срочная задача "
            "(теги: нет; создано: 2026-12-11)",
        ),
    ],
)
def test_note_str(note, expected):
    assert str(note) == expected


@pytest.mark.parametrize(
    "note_class, expected",
    [
        (Note, False),
        (PinnedNote, True),
    ],
)
def test_is_important_polymorphism(note_class, expected):
    note = note_class(1, "Заголовок", "Текст заметки", [], DATE)

    assert note.is_important() is expected


def test_polymorphism_through_common_list(manager):
    assert [note.is_important() for note in manager.notes] == [False, False, True]
    assert str(manager.notes[2]).startswith("[ЗАКРЕПЛЕНО]")


def test_note_properties_and_auto_title():
    note = Note(5, "", "  Купить хлеб и молоко  ", ["Быт", "быт", " "], DATE)

    assert note.id == 5
    assert note.title == "Купить хлеб и молоко"
    assert note.text == "Купить хлеб и молоко"
    assert note.tags == ("быт",)
    assert note.created_at == DATE


def test_note_auto_title_is_truncated():
    note = Note(1, "", "Очень длинный текст заметки, который точно превышает лимит", [], DATE)

    assert len(note.title) == 41
    assert note.title.endswith("…")


def test_note_empty_text_raises():
    with pytest.raises(ValueError):
        Note(1, "Заголовок", "   ")


def test_note_add_and_remove_tag():
    note = Note(1, "Заголовок", "Текст", [], DATE)

    assert note.add_tag("Работа") is True
    assert note.add_tag("работа") is False
    assert note.tags == ("работа",)
    assert note.remove_tag("РАБОТА") is True
    assert note.remove_tag("работа") is False


def test_note_add_empty_tag_raises():
    note = Note(1, "Заголовок", "Текст", [], DATE)

    with pytest.raises(ValueError):
        note.add_tag("  ")


@pytest.mark.parametrize(
    "word, expected",
    [
        ("хлеб", True),
        ("ПОКУПКИ", True),
        ("молоко", True),
        ("python", False),
        ("", False),
    ],
)
def test_note_matches(word, expected):
    note = Note(1, "Купить хлеб", "Купить хлеб и молоко", ["покупки"], DATE)

    assert note.matches(word) is expected


def test_note_equality_and_ordering():
    first = Note(1, "Бета", "Текст", [], DATE)
    second = Note(2, "Альфа", "Текст", [], DATE)
    third = Note(1, "Бета", "Текст", [], DATE)

    assert first == third
    assert first != second
    assert second < first
    assert first != "не заметка"


@pytest.mark.parametrize(
    "title, text, tags, pinned, expected_class",
    [
        ("Покупки", "Купить хлеб", ["быт"], False, Note),
        ("Важное", "Сдать отчёт", ["работа"], True, PinnedNote),
    ],
)
def test_manager_add(title, text, tags, pinned, expected_class):
    manager = NoteManager()

    note = manager.add(title, text, tags=tags, pinned=pinned)

    assert isinstance(note, expected_class)
    assert note.id == 1
    assert note.title == title
    assert manager.count == 1
    assert manager.notes == (note,)


def test_manager_add_increments_id(manager):
    note = manager.add("Новая", "Новый текст")

    assert note.id == 4
    assert manager.count == 4


def test_manager_edit_text(manager):
    note = manager.edit(1, text="Купить хлеб, молоко и сыр")

    assert note.text == "Купить хлеб, молоко и сыр"
    assert manager.get(1).text == "Купить хлеб, молоко и сыр"


def test_manager_edit_title_and_tags(manager):
    note = manager.edit(1, title="Покупки на неделю", tags=["дом", "покупки"])

    assert note.title == "Покупки на неделю"
    assert note.tags == ("дом", "покупки")


def test_manager_edit_missing_raises(manager):
    with pytest.raises(KeyError):
        manager.edit(99, text="Новый текст")


def test_manager_edit_empty_text_raises(manager):
    with pytest.raises(ValueError):
        manager.edit(1, text="   ")


def test_manager_delete(manager):
    assert manager.delete(2) is True
    assert manager.get(2) is None
    assert manager.count == 2
    assert manager.delete(99) is False


@pytest.mark.parametrize(
    "word, expected_ids",
    [
        ("хлеб", [1]),
        ("ПОКУПКИ", [1]),
        ("python", [2]),
        ("родителям", [3]),
        ("отсутствует", []),
        ("", []),
    ],
)
def test_manager_find(manager, word, expected_ids):
    assert [note.id for note in manager.find(word)] == expected_ids


def test_manager_list_notes(manager):
    notes = manager.list_notes()

    assert notes == make_notes()

    notes.append(Note(4, "Новая", "Текст", [], DATE))
    assert manager.count == 3


@pytest.mark.parametrize(
    "tag, expected_ids",
    [
        ("покупки", [1]),
        ("python", [2]),
        ("семья", [3]),
        ("неизвестный", []),
        ("", []),
    ],
)
def test_manager_by_tag(manager, tag, expected_ids):
    assert [note.id for note in manager.by_tag(tag)] == expected_ids


@pytest.mark.parametrize(
    "min_length, expected_ids",
    [
        (0, [1, 2, 3]),
        (20, [2, 3]),
        (27, [2]),
        (30, [2]),
        (40, []),
    ],
)
def test_manager_longer_than(manager, min_length, expected_ids):
    assert [note.id for note in manager.longer_than(min_length)] == expected_ids


def test_manager_titles_and_tags(manager):
    assert list(manager.titles()) == [
        "Купить хлеб",
        "Лабораторная работа",
        "Позвонить родителям",
    ]
    assert manager.tags() == ["python", "быт", "покупки", "семья", "учёба"]


def test_manager_add_tag(manager):
    assert manager.add_tag(1, "Дом") is True
    assert manager.add_tag(1, "дом") is False
    assert manager.get(1).tags == ("покупки", "быт", "дом")


def test_manager_add_tag_missing_raises(manager):
    with pytest.raises(KeyError):
        manager.add_tag(99, "работа")


def test_manager_clear(manager):
    manager.clear()

    assert manager.notes == ()
    assert manager.count == 0
    assert len(manager) == 0


def test_manager_iteration_and_len(manager):
    assert len(manager) == 3
    assert [note.id for note in manager] == [1, 2, 3]
    assert str(manager) == "NoteManager: 3 заметок"


def test_manager_rejects_not_note():
    with pytest.raises(TypeError):
        NoteManager(["просто строка"])


def test_encapsulation_notes_is_read_only(manager):
    with pytest.raises(AttributeError):
        manager.notes = ()

    with pytest.raises(AttributeError):
        manager.notes.append(Note(4, "Новая", "Текст", [], DATE))


def test_encapsulation_note_fields_are_read_only(manager):
    note = manager.get(1)

    with pytest.raises(AttributeError):
        note.title = "Другое название"

    with pytest.raises(AttributeError):
        note.tags = ("новый",)
