"""Консольное приложение «Менеджер заметок» (версия лабораторной №5)."""

import random

import notes
import notes_data
import storage
from notes import (
    add_note,
    add_tag,
    find_note,
    get_long_notes,
    get_upper_notes,
)


random.seed(24762876)

NOTES_PATH = storage.DEFAULT_NOTES_PATH


def help():
    return notes_data.HELP_TEXT


def load_current_notes():
    """Загружает заметки при запуске, не прерывая работу при ошибке файла."""
    try:
        return storage.load_notes(NOTES_PATH)
    except FileNotFoundError:
        return []
    except ValueError as error:
        print(f"Ошибка загрузки заметок: {error}")
        print("Будет создан новый список заметок.")
        return []


def save_current_notes(current_notes):
    """Сохраняет заметки в JSON-файл."""
    try:
        storage.save_notes(current_notes, NOTES_PATH)
    except OSError as error:
        print(f"Ошибка сохранения заметок: {error}")


def random_tip():
    number = random.randint(1, 4)

    if number == 1:
        print(notes_data.TIP_1)
    elif number == 2:
        print(notes_data.TIP_2)
    elif number == 3:
        print(notes_data.TIP_3)
    else:
        print(notes_data.TIP_4)


def parse_add(argument):
    """Разбирает аргумент команды add.

    Поддерживаются два формата:
    add <текст>
    add <заголовок> | <текст> | <тег1>, <тег2>
    """
    if "|" not in argument:
        return None, argument, None

    parts = [part.strip() for part in argument.split("|")]

    if len(parts) != 3:
        print("Ошибка: формат команды — add <заголовок> | <текст> | <теги>.")
        return None, "", None

    title, text, tags_text = parts
    tags = [tag.strip() for tag in tags_text.split(",") if tag.strip()]
    return title, text, tags


def show_by_tag(current_notes, tag):
    found = list(notes.notes_by_tag(current_notes, tag))

    if not found:
        print("Заметок с таким тегом нет.")
        return

    print(f"Заметки с тегом «{tag.strip().lower()}»:")
    notes.print_notes(found)


def show_long_notes(current_notes, argument):
    try:
        min_length = int(argument) if argument else notes.DEFAULT_MIN_LENGTH
    except ValueError:
        print("Ошибка: длина должна быть целым числом.")
        return

    found = list(notes.notes_longer_than(current_notes, min_length))

    if not found:
        print(f"Заметок длиннее {min_length} символов нет.")
        return

    print(f"Заметки длиннее {min_length} символов:")
    notes.print_notes(found)


def show_titles(current_notes):
    titles = list(notes.note_titles(current_notes))

    if not titles:
        print("Заметок пока нет.")
        return

    print("Заголовки заметок:")
    for title in titles:
        print(f"- {title}")


def handle_command(command, current_notes):
    """Обрабатывает одну команду. Возвращает False для выхода."""
    if not command:
        print("Ошибка: введите команду.")
        return True

    parts = command.split(maxsplit=1)
    name = parts[0].lower()
    argument = parts[1] if len(parts) > 1 else ""

    if name == "exit":
        print("Программа завершена.")
        return False

    if name == "help":
        print(help())
    elif name == "list":
        notes.list_notes(current_notes)
    elif name == "clear":
        current_notes.clear()
        save_current_notes(current_notes)
        print("Все заметки удалены.")
    elif name == "tip":
        random_tip()
    elif name == "add":
        if not argument.strip():
            print("Ошибка: текст заметки не указан.")
        else:
            title, text, tags = parse_add(argument)
            if text:
                add_note(current_notes, text, title=title, tags=tags)
                save_current_notes(current_notes)
    elif name == "find":
        find_note(current_notes, argument)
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
                add_tag(current_notes, note_id, tag_parts[1])
                save_current_notes(current_notes)
    elif name == "bytag":
        if not argument.strip():
            print("Ошибка: укажите тег.")
        else:
            show_by_tag(current_notes, argument)
    elif name == "long":
        show_long_notes(current_notes, argument.strip())
    elif name == "titles":
        show_titles(current_notes)
    else:
        print("Неизвестная команда.")

    return True


def run():
    current_notes = load_current_notes()

    print(notes_data.APP_NAME)
    print(help())

    while True:
        command = input("> ").strip()

        if not handle_command(command, current_notes):
            break

    save_current_notes(current_notes)


if __name__ == "__main__":
    run()
