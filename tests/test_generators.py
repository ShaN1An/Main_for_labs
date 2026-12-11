import pytest

from notes import (
    find_note,
    note_titles,
    notes_by_tag,
    notes_longer_than,
    search_notes,
)


@pytest.fixture
def sample_notes():
    return [
        {
            "id": 1,
            "title": "Купить хлеб",
            "text": "Купить хлеб и молоко",
            "tags": ["покупки", "быт"],
            "created_at": "2026-12-11",
        },
        {
            "id": 2,
            "title": "Лабораторная работа",
            "text": "Сделать лабораторную работу по Python",
            "tags": ["учёба", "python"],
            "created_at": "2026-12-11",
        },
        {
            "id": 3,
            "title": "Позвонить родителям",
            "text": "Позвонить родителям вечером",
            "tags": ["семья"],
            "created_at": "2026-12-11",
        },
    ]


@pytest.mark.parametrize(
    "tag, expected_ids",
    [
        ("покупки", [1]),
        ("python", [2]),
        ("семья", [3]),
        ("учёба", [2]),
        ("неизвестный", []),
        ("", []),
    ],
)
def test_notes_by_tag(sample_notes, tag, expected_ids):
    result = list(notes_by_tag(sample_notes, tag))

    assert [note["id"] for note in result] == expected_ids


@pytest.mark.parametrize(
    "min_length, expected_ids",
    [
        (0, [1, 2, 3]),
        (19, [1, 2, 3]),
        (20, [2, 3]),
        (27, [2]),
        (30, [2]),
        (40, []),
        (100, []),
    ],
)
def test_notes_longer_than(sample_notes, min_length, expected_ids):
    result = list(notes_longer_than(sample_notes, min_length))

    assert [note["id"] for note in result] == expected_ids


@pytest.mark.parametrize(
    "notes, expected",
    [
        ([], []),
        (
            [{"title": "Первая"}, {"title": "Вторая"}],
            ["Первая", "Вторая"],
        ),
    ],
)
def test_note_titles(notes, expected):
    assert list(note_titles(notes)) == expected


def test_note_titles_for_sample(sample_notes):
    assert list(note_titles(sample_notes)) == [
        "Купить хлеб",
        "Лабораторная работа",
        "Позвонить родителям",
    ]


@pytest.mark.parametrize(
    "word, expected_ids",
    [
        ("хлеб", [1]),
        ("ПОКУПКИ", [1]),
        ("python", [2]),
        ("родителям", [3]),
        ("молоко", [1]),
        ("отсутствует", []),
    ],
)
def test_search_notes(sample_notes, word, expected_ids):
    result = list(search_notes(sample_notes, word))

    assert [note["id"] for note in result] == expected_ids


def test_search_does_not_return_notes_without_match(sample_notes):
    result = list(search_notes(sample_notes, "автомобиль"))

    assert result == []


def test_find_note_uses_generator(sample_notes):
    result = find_note(sample_notes, "лабораторную")

    assert result == [sample_notes[1]]


def test_find_note_empty_word_returns_empty(sample_notes):
    assert find_note(sample_notes, "") == []
