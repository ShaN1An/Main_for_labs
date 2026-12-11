"""Класс Storage для сохранения и загрузки заметок в JSON."""

import json
from pathlib import Path

from models import Note, PinnedNote


DEFAULT_NOTES_PATH = Path("notes.json")


class Storage:
    """Хранилище заметок в JSON-файле."""

    def __init__(self, path=DEFAULT_NOTES_PATH):
        self._path = Path(path)

    @property
    def path(self):
        return self._path

    def load(self):
        """Загружает список объектов Note из JSON.

        FileNotFoundError — файла нет.
        ValueError — JSON повреждён или структура данных неверна.
        """
        if not self._path.exists():
            raise FileNotFoundError(f"Файл заметок не найден: {self._path}")

        try:
            with self._path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"Некорректный JSON в файле {self._path}") from error

        if not isinstance(data, list):
            raise ValueError("Корневой элемент JSON должен быть списком заметок")

        notes = []

        for item in data:
            if not isinstance(item, dict):
                raise ValueError("Каждая заметка должна быть объектом (словарём)")

            note_class = PinnedNote if item.get("pinned") else Note
            notes.append(note_class.from_dict(item))

        return notes

    def save(self, notes):
        """Сохраняет коллекцию объектов Note в JSON-файл."""
        notes = list(notes)

        if any(not isinstance(note, Note) for note in notes):
            raise TypeError("Storage может сохранять только объекты Note")

        if self._path.parent != Path("."):
            self._path.parent.mkdir(parents=True, exist_ok=True)

        data = [note.to_dict() for note in notes]

        with self._path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
            file.write("\n")
