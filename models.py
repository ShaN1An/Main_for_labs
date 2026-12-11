"""Модели предметной области менеджера заметок."""

from datetime import date


TITLE_MAX_LENGTH = 40
DEFAULT_MIN_LENGTH = 12


class Note:
    """Обычная заметка с идентификатором, заголовком, текстом и тегами."""

    def __init__(self, note_id, title, text, tags=None, created_at=None):
        clean_text = str(text or "").strip()

        if not clean_text:
            raise ValueError("Текст заметки не может быть пустым")

        self._id = int(note_id)
        self._text = clean_text
        self._title = str(title or "").strip() or self.make_title(clean_text)
        self._tags = self._normalize_tags(tags)
        self._created_at = str(created_at or date.today().isoformat())

    @staticmethod
    def make_title(text):
        """Создаёт короткий заголовок из текста заметки."""
        clean_text = " ".join(str(text).split())

        if len(clean_text) <= TITLE_MAX_LENGTH:
            return clean_text

        return clean_text[:TITLE_MAX_LENGTH].rstrip() + "…"

    @staticmethod
    def _normalize_tags(tags):
        """Приводит теги к списку без повторов и лишних пробелов."""
        if tags is None:
            return []

        if isinstance(tags, str):
            tags = [tags]

        result = []

        for tag in tags:
            clean_tag = str(tag).strip().lower()
            if clean_tag and clean_tag not in result:
                result.append(clean_tag)

        return result

    @property
    def id(self):
        return self._id

    @property
    def title(self):
        return self._title

    @property
    def text(self):
        return self._text

    @property
    def tags(self):
        return tuple(self._tags)

    @property
    def created_at(self):
        return self._created_at

    def add_tag(self, tag):
        """Добавляет тег. Возвращает True, если тег был добавлен впервые."""
        clean_tag = str(tag or "").strip().lower()

        if not clean_tag:
            raise ValueError("Тег не может быть пустым")

        if clean_tag in self._tags:
            return False

        self._tags.append(clean_tag)
        return True

    def remove_tag(self, tag):
        """Удаляет тег. Возвращает True, если тег был найден."""
        clean_tag = str(tag or "").strip().lower()

        if clean_tag in self._tags:
            self._tags.remove(clean_tag)
            return True

        return False

    def update(self, title=None, text=None, tags=None):
        """Изменяет заголовок, текст и/или теги заметки."""
        if title is not None:
            clean_title = str(title).strip()
            if not clean_title:
                raise ValueError("Заголовок заметки не может быть пустым")
            self._title = clean_title

        if text is not None:
            clean_text = str(text).strip()
            if not clean_text:
                raise ValueError("Текст заметки не может быть пустым")
            self._text = clean_text

        if tags is not None:
            self._tags = self._normalize_tags(tags)

        return self

    def matches(self, word):
        """Проверяет, встречается ли слово в заметке без учёта регистра."""
        clean_word = str(word or "").strip().lower()

        if not clean_word:
            return False

        return any(
            clean_word in value.lower()
            for value in (self._title, self._text, *self._tags)
        )

    def is_important(self):
        """Обычная заметка не является важной."""
        return False

    def to_dict(self):
        """Преобразует заметку в словарь для JSON."""
        return {
            "id": self._id,
            "title": self._title,
            "text": self._text,
            "tags": list(self._tags),
            "created_at": self._created_at,
            "pinned": self.is_important(),
        }

    @classmethod
    def from_dict(cls, data):
        """Создаёт заметку из словаря JSON."""
        if not isinstance(data, dict):
            raise ValueError("Заметка должна быть объектом (словарём)")

        if "id" not in data or "text" not in data:
            raise ValueError("В заметке отсутствуют обязательные поля id или text")

        tags = data.get("tags", [])
        if not isinstance(tags, list):
            raise ValueError("Поле tags должно быть списком")

        return cls(
            data["id"],
            data.get("title", ""),
            data["text"],
            tags,
            data.get("created_at"),
        )

    def __str__(self):
        tags_text = ", ".join(self._tags) if self._tags else "нет"
        return (
            f"[{self._id}] {self._title} — {self._text} "
            f"(теги: {tags_text}; создано: {self._created_at})"
        )

    def __repr__(self):
        return f"{type(self).__name__}(id={self._id}, title={self._title!r})"

    def __eq__(self, other):
        if not isinstance(other, Note):
            return NotImplemented

        return (
            type(self) is type(other)
            and self._id == other._id
            and self._title == other._title
            and self._text == other._text
            and self._tags == other._tags
            and self._created_at == other._created_at
        )

    def __lt__(self, other):
        if not isinstance(other, Note):
            return NotImplemented

        return (self._title.lower(), self._id) < (other._title.lower(), other._id)


class PinnedNote(Note):
    """Закреплённая (важная) заметка. Наследует Note и меняет поведение."""

    def is_important(self):
        return True

    def __str__(self):
        return f"[ЗАКРЕПЛЕНО] {super().__str__()}"

    def to_dict(self):
        data = super().to_dict()
        data["pinned"] = True
        return data


class NoteManager:
    """Управляет коллекцией заметок и инкапсулирует внутренний список."""

    def __init__(self, notes=None):
        self._notes = []

        for note in notes or []:
            if not isinstance(note, Note):
                raise TypeError("Менеджер может хранить только объекты Note")
            self._notes.append(note)

    @property
    def notes(self):
        """Кортеж заметок только для чтения."""
        return tuple(self._notes)

    @property
    def count(self):
        return len(self._notes)

    def __len__(self):
        return len(self._notes)

    def __iter__(self):
        return iter(self._notes)

    def __str__(self):
        return f"NoteManager: {len(self._notes)} заметок"

    def _next_id(self):
        return max((note.id for note in self._notes), default=0) + 1

    def add(self, title, text, tags=None, pinned=False):
        """Создаёт и добавляет заметку. Возвращает созданный объект."""
        note_class = PinnedNote if pinned else Note
        note = note_class(self._next_id(), title, text, tags)
        self._notes.append(note)
        return note

    def get(self, note_id):
        """Возвращает заметку по id или None."""
        return next(
            (note for note in self._notes if note.id == int(note_id)),
            None,
        )

    def edit(self, note_id, title=None, text=None, tags=None):
        """Изменяет заметку по id. Выбрасывает KeyError, если её нет."""
        note = self.get(note_id)

        if note is None:
            raise KeyError(f"Заметка с id={note_id} не найдена")

        return note.update(title=title, text=text, tags=tags)

    def delete(self, note_id):
        """Удаляет заметку по id. Возвращает True, если заметка удалена."""
        note = self.get(note_id)

        if note is None:
            return False

        self._notes.remove(note)
        return True

    def find(self, word):
        """Возвращает список заметок, содержащих слово."""
        clean_word = str(word or "").strip()

        if not clean_word:
            return []

        return [
            note
            for note in self._notes
            if note.matches(clean_word)
        ]

    def list_notes(self):
        """Возвращает список всех заметок."""
        return list(self._notes)

    def add_tag(self, note_id, tag):
        """Добавляет тег заметке по id. Выбрасывает KeyError, если её нет."""
        note = self.get(note_id)

        if note is None:
            raise KeyError(f"Заметка с id={note_id} не найдена")

        return note.add_tag(tag)

    def clear(self):
        """Удаляет все заметки."""
        self._notes.clear()

    def by_tag(self, tag):
        """Генератор заметок с указанным тегом."""
        clean_tag = str(tag or "").strip().lower()
        return (note for note in self._notes if clean_tag in note.tags)

    def longer_than(self, min_length=DEFAULT_MIN_LENGTH):
        """Генератор заметок, текст которых длиннее min_length символов."""
        limit = int(min_length)
        return (note for note in self._notes if len(note.text) > limit)

    def titles(self):
        """Генератор заголовков заметок."""
        return (note.title for note in self._notes)

    def tags(self):
        """Возвращает отсортированный список всех тегов."""
        return sorted({
            tag
            for note in self._notes
            for tag in note.tags
        })
