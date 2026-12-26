import io
import threading
import time
import unittest
from unittest.mock import patch

from menucraft.exceptions import OutputError
from menucraft.output import Output


# Добавляем папку src в sys.path, чтобы тесты запускались без предварительной установки пакета
# sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


class TestOutput(unittest.TestCase):
    """Тесты для класса Output на стандартной библиотеке unittest."""

    def setUp(self) -> None:
        """Создаёт изолированный экземпляр Output перед каждым тестом."""
        self.out = Output()

    def test_print_standard(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            self.out.print("Привет", "мир", sep="-", end="!\n")

        self.assertEqual(buf.getvalue(), "Привет-мир!\n")

    def test_input_standard(self) -> None:
        with patch("builtins.input", return_value="тестовый ввод") as mock_input:
            result = self.out.input("Введите данные: ")

        self.assertEqual(result, "тестовый ввод")
        mock_input.assert_called_once_with("Введите данные: ")

    def test_progress_start_and_stop_clear(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            self.out.progress_start()
            self.assertIn("\r[                    ]   0%", buf.getvalue())

            self.out.progress_stop(clear=True)
            self.assertTrue(buf.getvalue().endswith("\r"))

    def test_progress_stop_keep_visible(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            self.out.progress_start()
            self.out.progress_update(100)
            buf.truncate(0)
            buf.seek(0)

            self.out.progress_stop(clear=False)
            self.assertEqual(buf.getvalue(), "\n")

    def test_progress_double_start_raises(self) -> None:
        with patch("sys.stdout", io.StringIO()):
            self.out.progress_start()
            with self.assertRaisesRegex(OutputError, "Повторный запуск"):
                self.out.progress_start()

    def test_progress_stop_when_inactive_is_safe(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            self.out.progress_stop()

        self.assertEqual(buf.getvalue(), "")

    def test_input_during_progress_raises(self) -> None:
        with patch("sys.stdout", io.StringIO()):
            self.out.progress_start()
            with self.assertRaisesRegex(OutputError, "Ввод значений во время запущенного процесса"):
                self.out.input(">> ")

    def test_progress_clamping_and_deduplication(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            self.out.progress_start()
            buf.truncate(0)
            buf.seek(0)

            # Отрицательное значение приводится к 0% и игнорируется (уже 0%)
            self.out.progress_update(-15)
            self.assertEqual(buf.getvalue(), "")

            # Обновление до 50%
            self.out.progress_update(50)
            self.assertEqual(buf.getvalue(), "\r[==========          ]  50%")
            buf.truncate(0)
            buf.seek(0)

            # Повторное значение 50% игнорируется
            self.out.progress_update(50)
            self.assertEqual(buf.getvalue(), "")

            # Значение больше 100 приводится к 100%
            self.out.progress_update(150)
            self.assertEqual(buf.getvalue(), "\r[====================] 100%")

    def test_progress_update_when_inactive_ignored(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            self.out.progress_update(40)

        self.assertEqual(buf.getvalue(), "")

    def test_print_with_newline_redraws_progress(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            self.out.progress_start()
            self.out.progress_update(25)
            buf.truncate(0)
            buf.seek(0)

            self.out.print("Шаг выполнен")
            output_str = buf.getvalue()

        self.assertIn("Шаг выполнен\n", output_str)
        self.assertTrue(output_str.endswith("\r[=====               ]  25%"))

    def test_print_without_newline_forces_newline_before_progress(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            self.out.progress_start()
            self.out.progress_update(50)
            buf.truncate(0)
            buf.seek(0)

            self.out.print("Текст без переноса", end="")
            output_str = buf.getvalue()

        self.assertIn("Текст без переноса\n\r[==========          ]  50%", output_str)

    def test_context_manager_normal_flow(self) -> None:
        with patch("sys.stdout", io.StringIO()), patch("builtins.input", return_value="ok"):
            with self.out.progress(clear=True):
                self.out.progress_update(50)

            self.assertEqual(self.out.input(), "ok")

    def test_context_manager_resets_state_on_exception(self) -> None:
        with patch("sys.stdout", io.StringIO()), patch("builtins.input", return_value="recovered"):
            with self.assertRaisesRegex(RuntimeError, "Сбой задачи"):
                with self.out.progress():
                    self.out.progress_update(30)
                    raise RuntimeError("Сбой задачи")

            # После исключения ввод снова должен быть разблокирован
            self.assertEqual(self.out.input(), "recovered")

    def test_concurrent_print_and_progress(self) -> None:
        buf = io.StringIO()
        errors: list[Exception] = []

        def worker() -> None:
            try:
                for i in range(1, 101):
                    self.out.progress_update(i)
                    if i % 20 == 0:
                        self.out.print(f"Лог из потока: {i}%")
                    time.sleep(0.001)
            except Exception as exc:
                errors.append(exc)

        with patch("sys.stdout", buf):
            with self.out.progress():
                threads = [threading.Thread(target=worker) for _ in range(3)]
                for t in threads:
                    t.start()
                for t in threads:
                    t.join()

        self.assertEqual(errors, [])
        self.assertIn("Лог из потока: 100%", buf.getvalue())

    def test_clear_screen_in_tty(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf), patch("menucraft.output._CLEAR_SCREEN", "\033[2J\033[H"):
            self.out.clear()

        self.assertEqual(buf.getvalue(), "\033[2J\033[H")

    def test_clear_screen_in_non_tty_ignored(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf), patch("menucraft.output._CLEAR_SCREEN", ""):
            self.out.clear()

        self.assertEqual(buf.getvalue(), "")

    def test_clear_screen_during_progress_raises(self) -> None:
        with patch("sys.stdout", io.StringIO()):
            self.out.progress_start()
            with self.assertRaisesRegex(OutputError, "Очистка экрана во время запущенного процесса"):
                self.out.clear()


if __name__ == "__main__":
    unittest.main(verbosity=2)
