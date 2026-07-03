"""Общая настройка тестов: делаем пакет `app` импортируемым из любого теста."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
