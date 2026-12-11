from notes import (
    add_note,
    add_tag,
    find_note,
    get_long_notes,
    get_upper_notes,
)


def test_add_note():
    notes = []

    add_note(notes, "Купить хлеб")

    assert len(notes) == 1
    assert notes[0]["id"] == 1
    assert notes[0]["title"] == "Купить хлеб"
    assert notes[0]["text"] == "Купить хлеб"
    assert notes[0]["tags"] == []


def test_add_note_with_title_and_tags():
    notes = []

    add_note(notes, "Купить хлеб и молоко", title="Покупки", tags=["Быт", "быт"])

    assert notes[0]["title"] == "Покупки"
    assert notes[0]["tags"] == ["быт"]


def test_find_note():
    notes = []
    add_note(notes, "Купить хлеб")
    add_note(notes, "Сделать лабораторную")

    result = find_note(notes, "хлеб")

    assert result == [notes[0]]


def test_find_note_does_not_return_foreign_notes():
    notes = []
    add_note(notes, "Купить хлеб")
    add_note(notes, "Сделать лабораторную")

    result = find_note(notes, "молоко")

    assert result == []


def test_add_tag():
    notes = []
    add_note(notes, "Купить хлеб")

    add_tag(notes, 1, "Покупки")

    assert notes[0]["tags"] == ["покупки"]


def test_add_tag_to_missing_note():
    notes = []

    add_tag(notes, 99, "работа")

    assert notes == []


def test_long_notes():
    notes = ["Короткая", "Сделать лабораторную работу"]

    assert get_long_notes(notes) == ["Сделать лабораторную работу"]


def test_long_notes_in_dicts():
    notes = []
    add_note(notes, "Короткая")
    add_note(notes, "Сделать лабораторную работу")

    assert get_long_notes(notes) == [notes[1]]


def test_upper_notes():
    notes = []
    add_note(notes, "купить хлеб")

    assert get_upper_notes(notes) == ["КУПИТЬ ХЛЕБ"]
