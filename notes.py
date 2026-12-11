"""Предметная логика менеджера заметок (функции, без ООП)."""

from datetime import date


TITLE_MAX_LENGTH = 40
DEFAULT_MIN_LENGTH = 12


def normalize_tags(tags):
    """Приводит теги к списку без повторов, лишних пробелов и учёта регистра."""
    result = []

    for tag in tags or []:
        clean_tag = str(tag).strip().lower()
        if clean_tag and clean_tag not in result:
            result.append(clean_tag)

    return result


def make_title(text):
    """Создаёт короткий заголовок заметки из её текста."""
    clean_text = " ".join(str(text).split())

    if len(clean_text) <= TITLE_MAX_LENGTH:
        return clean_text

    return clean_text[:TITLE_MAX_LENGTH].rstrip() + "…"


def next_id(notes):
    """Возвращает следующий свободный идентификатор заметки."""
    return max((note["id"] for note in notes), default=0) + 1


def create_note(note_id, title, text, tags=None, created_at=None):
    """Создаёт заметку в виде словаря для хранения в JSON."""
    clean_text = str(text or "").strip()

    if not clean_text:
        raise ValueError("Текст заметки не может быть пустым")

    clean_title = str(title or "").strip() or make_title(clean_text)
    clean_tags = normalize_tags(tags)

    return {
        "id": int(note_id),
        "title": clean_title,
        "text": clean_text,
        "tags": clean_tags,
        "created_at": created_at or date.today().isoformat(),
    }


def add_note(notes, text, title=None, tags=None):
    """Добавляет заметку в список и возвращает этот же список."""
    clean_text = str(text or "").strip()

    if not clean_text:
        print("Ошибка: текст заметки не указан.")
        return notes

    note = create_note(next_id(notes), title, clean_text, tags)
    notes.append(note)
    print("Заметка добавлена.")
    return notes


def find_note(notes, word):
    """Ищет слово в заголовке, тексте и тегах заметок."""
    clean_word = str(word or "").strip()

    if not clean_word:
        print("Ошибка: укажите слово для поиска.")
        return []

    found_notes = list(search_notes(notes, clean_word))
    print("Найдено." if found_notes else "Не найдено.")
    return found_notes


def search_notes(notes, word):
    """Генератор заметок, содержащих слово (без учёта регистра)."""
    clean_word = str(word).lower()

    return (
        note
        for note in notes
        if any(
            clean_word in str(value).lower()
            for value in (note["title"], note["text"], *note["tags"])
        )
    )


def add_tag(notes, note_id, tag):
    """Добавляет тег заметке с указанным id."""
    clean_tag = str(tag or "").strip().lower()

    if not clean_tag:
        print("Ошибка: тег не указан.")
        return notes

    for note in notes:
        if note["id"] == int(note_id):
            if clean_tag not in note["tags"]:
                note["tags"].append(clean_tag)
            print("Тег добавлен.")
            return notes

    print("Ошибка: заметка не найдена.")
    return notes


def get_note(notes, note_id):
    """Возвращает заметку по id или None."""
    return next((note for note in notes if note["id"] == int(note_id)), None)


def get_long_notes(notes, min_length=DEFAULT_MIN_LENGTH):
    """Возвращает заметки, текст которых длиннее min_length символов."""
    result = []

    for note in notes:
        text = note if isinstance(note, str) else note["text"]
        if len(text) > min_length:
            result.append(note)

    return result


def get_upper_notes(notes):
    """Возвращает тексты заметок в верхнем регистре."""
    return [
        (note if isinstance(note, str) else note["text"]).upper()
        for note in notes
    ]


def notes_by_tag(notes, tag):
    """Генератор заметок с указанным тегом."""
    clean_tag = str(tag or "").strip().lower()

    return (
        note
        for note in notes
        if clean_tag in note["tags"]
    )


def notes_longer_than(notes, min_length=DEFAULT_MIN_LENGTH):
    """Генератор заметок, текст которых длиннее min_length символов."""
    return (
        note
        for note in notes
        if len(note["text"]) > int(min_length)
    )


def note_titles(notes):
    """Генератор заголовков заметок."""
    return (note["title"] for note in notes)


def all_tags(notes):
    """Возвращает отсортированный список всех уникальных тегов."""
    return sorted({
        tag
        for note in notes
        for tag in note["tags"]
    })


def format_note(note):
    """Форматирует заметку для вывода в консоли."""
    tags_text = ", ".join(note["tags"]) if note["tags"] else "нет"
    return (
        f"[{note['id']}] {note['title']} — {note['text']} "
        f"(теги: {tags_text}; создано: {note['created_at']})"
    )


def print_notes(notes):
    """Выводит заметки по одной в удобном для чтения виде."""
    for note in notes:
        print(format_note(note))


def list_notes(notes):
    """Печатает все заметки."""
    if not notes:
        print("Заметок пока нет.")
        return

    print("Ваши заметки:")
    print_notes(notes)
