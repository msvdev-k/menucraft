import io
import unittest
from unittest.mock import patch

from menucraft.action import Action
from menucraft.app import CLIApp
from menucraft.menu import MenuBar


class TestCLIApp(unittest.TestCase):
    """Тесты для главного класса приложения CLIApp"""

    def test_run_and_exit_on_empty_input(self) -> None:
        bar = MenuBar("Главное меню")
        app = CLIApp("Моё приложение", bar, clear_screen=True)

        buf = io.StringIO()
        with (
            patch("sys.stdout", buf),
            patch("builtins.input", return_value=""),
            patch("menucraft.output._CLEAR_SCREEN", "\033[2J\033[H"),
        ):
            app.run()

        output_str = buf.getvalue()
        self.assertIn("\033[2J\033[H", output_str)
        self.assertIn("Моё приложение", output_str)
        self.assertIn("Главное меню", output_str)

    def test_action_execution_and_quit(self) -> None:
        bar = MenuBar("Меню")
        app = CLIApp("Тест App", bar, clear_screen=False)

        executed = False

        def my_task() -> bool:
            nonlocal executed
            executed = True
            app.quit()
            return False

        bar.add_action(Action("Выполнить и выйти", my_task))

        with patch("sys.stdout", io.StringIO()), patch("builtins.input", return_value=" 1 "):
            app.run()

        self.assertTrue(executed)

    def test_invalid_command_and_non_ascii_digits(self) -> None:
        bar = MenuBar("Меню")
        app = CLIApp("Тест App", bar, clear_screen=False)

        buf = io.StringIO()
        # 1. "abc" -> ошибка, затем Enter на паузе
        # 2. "²" (не-ASCII цифра) -> ошибка, затем Enter на паузе
        # 3. "" -> выход из приложения
        with (
            patch("sys.stdout", buf),
            patch("builtins.input", side_effect=["abc", "", "²", "", ""]),
        ):
            app.run()

        self.assertEqual(buf.getvalue().count("Ошибка введённой команды"), 2)

    def test_debug_property_and_propagation(self) -> None:
        bar = MenuBar("Меню")
        app = CLIApp("Тест App", bar, debug=False, clear_screen=False)

        self.assertFalse(app.debug)
        app.debug = True
        self.assertTrue(app.debug)

        def broken_task() -> None:
            raise RuntimeError("Тестовый сбой")

        bar.add_action(Action("Сбой", broken_task))

        buf = io.StringIO()
        # Вводим "1" (вызов сбойного действия) -> Enter на паузе -> "" (выход)
        with (
            patch("sys.stdout", buf),
            patch("builtins.input", side_effect=["1", "", ""]),
        ):
            app.run()

        self.assertIn("Traceback", buf.getvalue())

    def test_keyboard_interrupt_graceful_exit(self) -> None:
        bar = MenuBar("Меню")
        app = CLIApp("Тест App", bar, clear_screen=False)

        buf = io.StringIO()
        with (
            patch("sys.stdout", buf),
            patch("builtins.input", side_effect=KeyboardInterrupt),
        ):
            app.run()

        self.assertIn("Работа приложения прервана пользователем", buf.getvalue())

    def test_eof_error_graceful_exit(self) -> None:
        bar = MenuBar("Меню")
        app = CLIApp("Тест App", bar, clear_screen=False)

        buf = io.StringIO()
        with (
            patch("sys.stdout", buf),
            patch("builtins.input", side_effect=EOFError),
        ):
            app.run()

        self.assertIn("Работа приложения прервана пользователем", buf.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
