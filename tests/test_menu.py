import io
import unittest
from unittest.mock import patch

from menucraft.action import Action
from menucraft.menu import Menu, MenuBar


class TestMenuAndMenuBar(unittest.TestCase):
    """Тесты для классов Menu, SwitchMenuAction и MenuBar."""

    def test_menu_show_formatting_and_visibility(self) -> None:
        menu = Menu("Тестовое меню")
        menu.add_action(Action("Пункт 1", lambda: False))
        menu.add_separator()
        menu.add_action(Action("Скрытый пункт", lambda: False, visible=False))
        menu.add_action(Action("Недоступный пункт", lambda: False, enabled=False))
        menu.add_action(Action("Пункт 2", lambda: False))

        buf = io.StringIO()
        with patch("sys.stdout", buf):
            menu.show()

        lines = buf.getvalue().splitlines()
        self.assertIn("  Тестовое меню", lines)
        self.assertIn("  [1] = Пункт 1", lines)
        self.assertIn("  [ ] = Недоступный пункт", lines)
        self.assertIn("  [2] = Пункт 2", lines)
        self.assertIn("  [Без ввода] = Выход", lines)
        # Скрытый пункт не должен попасть в вывод
        self.assertNotIn("Скрытый пункт", buf.getvalue())

    def test_menu_two_digit_numbering_width(self) -> None:
        menu = Menu("Большое меню")
        for i in range(1, 11):
            menu.add_action(Action(f"Задача {i}", lambda: False))

        buf = io.StringIO()
        with patch("sys.stdout", buf):
            menu.show()

        text = buf.getvalue()
        self.assertIn("  [01] = Задача 1", text)
        self.assertIn("  [10] = Задача 10", text)

    def test_menu_on_action_execution_and_pause(self) -> None:
        executed = False

        def work() -> bool:
            nonlocal executed
            executed = True
            return True  # Требует нажатия Enter

        menu = Menu("Меню")
        menu.add_action(Action("Выполнить", work))

        with patch("sys.stdout", io.StringIO()):
            menu.show()

        with patch("sys.stdout", io.StringIO()), patch("builtins.input") as mock_input:
            menu.on_action(1)
            self.assertTrue(executed)
            mock_input.assert_called_once_with("\nНажмите Enter для продолжения...")

    def test_menu_on_action_invalid_index(self) -> None:
        menu = Menu("Меню")
        menu.add_action(Action("Единственный пункт", lambda: False))

        buf = io.StringIO()
        with patch("sys.stdout", buf):
            menu.show()
            buf.truncate(0)
            buf.seek(0)

            with patch("builtins.input") as mock_input:
                menu.on_action(99)
                self.assertIn("!!! Ошибка выбора действия !!!", buf.getvalue())
                mock_input.assert_called_once()

    def test_menubar_navigation_and_exit(self) -> None:
        bar = MenuBar("Главное меню")
        sub1 = bar.add_menu("Настройки")
        sub2 = Menu("Глубокое меню")
        sub1.add_menu(sub2)

        # 1. Находимся в корневом меню, пустой ввод -> выход (True)
        self.assertTrue(bar.on_action(None))

        # 2. Отрисовываем главное меню и переходим в "Настройки" (пункт 1)
        with patch("sys.stdout", io.StringIO()):
            bar.show()
            should_exit = bar.on_action(1)

        self.assertFalse(should_exit)
        self.assertIs(bar._active_menu, sub1)

        # 3. Отрисовываем "Настройки" (должно писать "Возврат") и переходим в "Глубокое меню"
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            bar.show()
            self.assertIn("  [Без ввода] = Возврат", buf.getvalue())
            bar.on_action(1)

        self.assertIs(bar._active_menu, sub2)

        # 4. Возврат на уровень выше (sub2 -> sub1)
        self.assertFalse(bar.on_action(None))
        self.assertIs(bar._active_menu, sub1)

        # 5. Возврат в корень (sub1 -> bar)
        self.assertFalse(bar.on_action(None))
        self.assertIs(bar._active_menu, bar)

        # 6. Выход из корня (bar -> exit)
        self.assertTrue(bar.on_action(None))

    def test_dynamic_submenu_title_and_set_active(self) -> None:
        bar = MenuBar("Корень")
        sub = bar.add_menu("Старое имя")
        sub.title = "Новое имя"

        buf = io.StringIO()
        with patch("sys.stdout", buf):
            bar.show()

        self.assertIn("  [1] = Новое имя", buf.getvalue())

        # Программное переключение активного меню
        sub.set_active()
        self.assertIs(bar._active_menu, sub)


if __name__ == "__main__":
    unittest.main(verbosity=2)
