"""Класс App: консольный интерфейс и главный цикл приложения."""

import random

import notes_data
from models import NoteManager
from storage import Storage


class App:
    """Управляет загрузкой, командами, сохранением и главным циклом."""

    def __init__(self, storage=None, manager=None):
        self._storage = storage or Storage()
        self._manager = manager or NoteManager()
        self._running = True

    @property
    def storage(self):
        return self._storage

    @property
    def manager(self):
        return self._manager

    def load(self):
        """Загружает заметки из хранилища, не прерывая работу при ошибке."""
        try:
            loaded_notes = self._storage.load()
        except FileNotFoundError:
            loaded_notes = []
        except ValueError as error:
            print(f"Ошибка загрузки заметок: {error}")
            print("Будет создан новый список заметок.")
            loaded_notes = []

        self._manager = NoteManager(loaded_notes)
        return self._manager

    def save(self):
        """Сохраняет текущие заметки в хранилище."""
        try:
            self._storage.save(self._manager.notes)
        except OSError as error:
            print(f"Ошибка сохранения заметок: {error}")

    def run(self):
        """Запускает главный цикл приложения."""
        self.load()
        print(notes_data.APP_NAME)
        print(notes_data.HELP_TEXT)

        while self._running:
            command = input("> ").strip()
            self.handle_command(command)

        self.save()

    def _parse_add(self, argument):
        if "|" not in argument:
            return None, argument, None

        parts = [part.strip() for part in argument.split("|")]

        if len(parts) != 3:
            print("Ошибка: формат команды — add <заголовок> | <текст> | <теги>.")
            return None, "", None

        title, text, tags_text = parts
        tags = [tag.strip() for tag in tags_text.split(",") if tag.strip()]
        return title, text, tags

    def _parse_edit(self, argument):
        if "|" in argument:
            parts = [part.strip() for part in argument.split("|")]

            if len(parts) != 4:
                print(
                    "Ошибка: формат команды — "
                    "edit <id> | <заголовок> | <текст> | <теги>."
                )
                return None

            try:
                note_id = int(parts[0])
            except ValueError:
                print("Ошибка: id заметки должен быть целым числом.")
                return None

            title = parts[1] or None
            text = parts[2] or None
            tags = [tag.strip() for tag in parts[3].split(",") if tag.strip()]
            return note_id, title, text, tags

        parts = argument.split(maxsplit=1)

        if len(parts) != 2:
            print("Ошибка: формат команды — edit <id> <новый текст>.")
            return None

        try:
            note_id = int(parts[0])
        except ValueError:
            print("Ошибка: id заметки должен быть целым числом.")
            return None

        return note_id, None, parts[1], None

    def _print_notes(self, notes, empty_message="Заметок пока нет."):
        notes = list(notes)

        if not notes:
            print(empty_message)
            return

        for note in notes:
            print(note)

    def _show_by_tag(self, tag):
        clean_tag = str(tag or "").strip().lower()
        found = list(self._manager.by_tag(clean_tag))

        if not found:
            print("Заметок с таким тегом нет.")
            return

        print(f"Заметки с тегом «{clean_tag}»:")
        self._print_notes(found)

    def _show_long_notes(self, argument):
        try:
            min_length = int(argument) if argument else 12
        except ValueError:
            print("Ошибка: длина должна быть целым числом.")
            return

        found = list(self._manager.longer_than(min_length))

        if not found:
            print(f"Заметок длиннее {min_length} символов нет.")
            return

        print(f"Заметки длиннее {min_length} символов:")
        self._print_notes(found)

    def _show_titles(self):
        titles = list(self._manager.titles())

        if not titles:
            print("Заметок пока нет.")
            return

        print("Заголовки заметок:")
        for title in titles:
            print(f"- {title}")

    def _random_tip(self):
        number = random.randint(1, 4)

        if number == 1:
            print(notes_data.TIP_1)
        elif number == 2:
            print(notes_data.TIP_2)
        elif number == 3:
            print(notes_data.TIP_3)
        else:
            print(notes_data.TIP_4)

    def handle_command(self, command):
        """Обрабатывает одну команду. Возвращает False для выхода."""
        if not command:
            print("Ошибка: введите команду.")
            return True

        parts = command.split(maxsplit=1)
        name = parts[0].lower()
        argument = parts[1] if len(parts) > 1 else ""

        if name == "exit":
            print("Программа завершена.")
            self._running = False
            return False

        if name == "help":
            print(notes_data.HELP_TEXT)

        elif name == "list":
            self._print_notes(self._manager.list_notes())

        elif name == "clear":
            self._manager.clear()
            self.save()
            print("Все заметки удалены.")

        elif name == "tip":
            self._random_tip()

        elif name in ("add", "pin"):
            if not argument.strip():
                print("Ошибка: текст заметки не указан.")
            else:
                title, text, tags = self._parse_add(argument)
                if text:
                    self._manager.add(
                        title,
                        text,
                        tags=tags,
                        pinned=name == "pin",
                    )
                    self.save()
                    print("Заметка добавлена.")

        elif name == "edit":
            parsed = self._parse_edit(argument)
            if parsed is not None:
                note_id, title, text, tags = parsed
                try:
                    self._manager.edit(note_id, title=title, text=text, tags=tags)
                except KeyError:
                    print("Ошибка: заметка не найдена.")
                except ValueError as error:
                    print(f"Ошибка: {error}")
                else:
                    self.save()
                    print("Заметка изменена.")

        elif name == "delete":
            try:
                note_id = int(argument)
            except ValueError:
                print("Ошибка: id заметки должен быть целым числом.")
            else:
                if self._manager.delete(note_id):
                    self.save()
                    print("Заметка удалена.")
                else:
                    print("Ошибка: заметка не найдена.")

        elif name == "find":
            if not argument.strip():
                print("Ошибка: укажите слово для поиска.")
            else:
                found = self._manager.find(argument)

                if found:
                    print("Найдено.")
                    self._print_notes(found)
                else:
                    print("Не найдено.")

        elif name == "tag":
            tag_parts = argument.split(maxsplit=1)

            if len(tag_parts) != 2:
                print("Ошибка: формат команды — tag <id> <тег>.")
            else:
                try:
                    note_id = int(tag_parts[0])
                except ValueError:
                    print("Ошибка: id заметки должен быть целым числом.")
                else:
                    try:
                        changed = self._manager.add_tag(note_id, tag_parts[1])
                    except KeyError:
                        print("Ошибка: заметка не найдена.")
                    except ValueError as error:
                        print(f"Ошибка: {error}")
                    else:
                        self.save()
                        print("Тег добавлен." if changed else "Тег уже есть.")

        elif name == "bytag":
            if not argument.strip():
                print("Ошибка: укажите тег.")
            else:
                self._show_by_tag(argument)

        elif name == "long":
            self._show_long_notes(argument.strip())

        elif name == "titles":
            self._show_titles()

        elif name == "tags":
            tags = self._manager.tags()

            if not tags:
                print("Тегов пока нет.")
            else:
                print("Все теги: " + ", ".join(tags))

        else:
            print("Неизвестная команда.")

        return True
