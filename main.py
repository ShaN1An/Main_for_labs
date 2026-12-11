"""Точка входа консольного приложения «Менеджер заметок» (лабораторная №6)."""

import random

from app import App
from storage import Storage


random.seed(24762876)


def run():
    app = App(Storage())
    app.run()


if __name__ == "__main__":
    run()
