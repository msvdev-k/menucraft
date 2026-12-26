import os
import sys
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from .exceptions import OutputError

# Включаем поддержку ANSI-последовательностей в стандартной консоли Windows (cmd.exe)
if os.name == "nt":
    os.system("")

_IS_TTY = sys.stdout.isatty()
_CLEAR_LINE = "\033[2K\r" if _IS_TTY else "\r"
_CLEAR_SCREEN = "\033[2J\033[H" if _IS_TTY else ""


class Output:
    """Класс для потокобезопасной организации вывода в консоль"""

    def __init__(self) -> None:
        self._is_progress_active: bool = False
        self._progress_state: int = -1
        self._lock = threading.RLock()

    def print(self, *values: Any, sep: str | None = " ", end: str | None = "\n") -> None:
        """
        Вывод значений в консоль поверх активного индикатора прогресса.
        Действие метода аналогично действию функции print()

        :param values: Выводимые объекты
        :param sep: Разделитель между значениями
        :param end: Символ окончания строки
        """
        with self._lock:
            if self._is_progress_active:
                sys.stdout.write(_CLEAR_LINE)
                print(*values, sep=sep, end=end)

                # Если текст выведен без переноса строки, принудительно переводим каретку,
                # чтобы прогресс-бар не затёр только что напечатанный текст
                if end is not None and not end.endswith("\n"):
                    sys.stdout.write("\n")

                current_progress = self._progress_state
                self._progress_state = -1
                self.progress_update(current_progress)

            else:
                print(*values, sep=sep, end=end, flush=True)

    def input(self, prompt: str = "") -> str:
        """
        Чтение строки из стандартного ввода
        :param prompt: Приглашение ко вводу
        :raises OutputError: Если в данный момент активен индикатор прогресса
        """
        with self._lock:
            if self._is_progress_active:
                raise OutputError("Ввод значений во время запущенного процесса запрещён")

        return input(prompt)

    def progress_start(self) -> None:
        """Запуск строки прогресса"""
        with self._lock:
            if self._is_progress_active:
                raise OutputError("Повторный запуск отображения состояний процесса запрещён")

            self._is_progress_active = True
            self._progress_state = -1
            self.progress_update(0)

    def progress_stop(self, clear: bool = True) -> None:
        """
        Остановка строки прогресса

        :param clear: True — очистить строку прогресса, False — оставить на экране
        """
        with self._lock:
            if self._is_progress_active:
                self._is_progress_active = False
                if clear:
                    sys.stdout.write(_CLEAR_LINE)
                else:
                    sys.stdout.write("\n")
                sys.stdout.flush()

    def progress_update(self, progress: int) -> None:
        """
        Обновление состояния прогресса (от 0 до 100%)

        :param progress: Текущий процент выполнения
        """
        with self._lock:
            if not self._is_progress_active:
                return

            progress = max(0, min(100, progress))
            if progress == self._progress_state:
                return

            self._progress_state = progress
            progress_line = "=" * (progress // 5)
            bar = f"\r[{progress_line:<20}] {progress:3}%"
            sys.stdout.write(bar)
            sys.stdout.flush()

    def clear(self) -> None:
        """
        Очистить экран терминала и переместить курсор в левый верхний угол

        :raises OutputError: Если в данный момент активен индикатор прогресса
        """
        with self._lock:
            if self._is_progress_active:
                raise OutputError("Очистка экрана во время запущенного процесса запрещена")

            if _CLEAR_SCREEN:
                sys.stdout.write(_CLEAR_SCREEN)
                sys.stdout.flush()

    @contextmanager
    def progress(self, clear: bool = True) -> Iterator[None]:
        """
        Контекстный менеджер для безопасного управления прогресс-баром.
        Гарантирует остановку индикатора даже при возникновении исключения

        :param clear: True — очистить строку прогресса, False — оставить на экране
        """
        self.progress_start()
        try:
            yield
        finally:
            self.progress_stop(clear=clear)


output = Output()
