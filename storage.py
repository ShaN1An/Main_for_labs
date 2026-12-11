"""Сохранение и загрузка заметок в JSON-файле."""

import json
from pathlib import Path


DEFAULT_NOTES_PATH = Path("notes.json")
REQUIRED_FIELDS = ("id", "title", "text", "tags")


def load_notes(path=DEFAULT_NOTES_PATH):
    """Загружает список заметок из JSON-файла.

    Если файла нет, выбрасывается FileNotFoundError.
    Если JSON повреждён или имеет неверную структуру — ValueError.
    """
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Файл заметок не найден: {path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Некорректный JSON в файле {path}") from error

    if not isinstance(data, list):
        raise ValueError("Корневой элемент JSON должен быть списком заметок")

    for note in data:
        if not isinstance(note, dict):
            raise ValueError("Каждая заметка должна быть объектом (словарём)")
        if any(field not in note for field in REQUIRED_FIELDS):
            raise ValueError("В заметке отсутствуют обязательные поля")
        if not isinstance(note["tags"], list):
            raise ValueError("Поле tags должно быть списком")

    return data


def save_notes(notes, path=DEFAULT_NOTES_PATH):
    """Сохраняет список заметок в JSON-файл в кодировке UTF-8."""
    path = Path(path)

    if path.parent != Path("."):
        path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(notes, file, ensure_ascii=False, indent=2)
        file.write("\n")
