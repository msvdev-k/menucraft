import unittest
from unittest.mock import patch

from menucraft.action import Action


class TestAction(unittest.TestCase):
    """Тесты для класса Action"""

    def test_static_and_dynamic_text(self) -> None:
        action_static = Action("Старт", lambda: False)
        self.assertEqual(action_static.text, "Старт")

        state = {"active": False}
        action_dynamic = Action(
            lambda: "Стоп" if state["active"] else "Старт",
            lambda: False,
        )
        self.assertEqual(action_dynamic.text, "Старт")
        state["active"] = True
        self.assertEqual(action_dynamic.text, "Стоп")

        action_dynamic.text = "Новый текст"
        self.assertEqual(action_dynamic.text, "Новый текст")

    def test_enabled_and_visible_properties(self) -> None:
        flag = True
        action = Action("Пункт", lambda: False, enabled=lambda: flag, visible=True)

        self.assertTrue(action.enabled)
        self.assertTrue(action.visible)

        flag = False
        self.assertFalse(action.enabled)

        action.enabled = True
        action.visible = False
        self.assertTrue(action.enabled)
        self.assertFalse(action.visible)

    def test_on_action_return_values(self) -> None:
        # Возврат None -> пауза (True)
        act_none = Action("Тест 1", lambda: None)
        self.assertTrue(act_none.on_action())

        # Возврат True -> пауза (True)
        act_true = Action("Тест 2", lambda: True)
        self.assertTrue(act_true.on_action())

        # Возврат False -> без паузы (False)
        act_false = Action("Тест 3", lambda: False)
        self.assertFalse(act_false.on_action())

    @patch("menucraft.action.output.print")
    def test_on_action_disabled(self, mock_print) -> None:
        called = False

        def callback() -> bool:
            nonlocal called
            called = True
            return False

        action = Action("Заблокировано", callback, enabled=False)
        result = action.on_action()

        self.assertFalse(called)
        self.assertTrue(result)
        mock_print.assert_called_once_with("!!! Действие недоступно !!!")

    @patch("menucraft.action.output.print")
    def test_on_action_exception_handling(self, mock_print) -> None:
        def broken_callback() -> None:
            raise ValueError("Что-то пошло не так")

        action = Action("Сбой", broken_callback)

        # Без режима отладки
        self.assertTrue(action.on_action(debug=False))
        mock_print.assert_called_once_with("ERROR: Что-то пошло не так")

        mock_print.reset_mock()

        # С режимом отладки (выводится ещё и traceback)
        self.assertTrue(action.on_action(debug=True))
        self.assertEqual(mock_print.call_count, 2)
        self.assertIn("Traceback", mock_print.call_args_list[1][0][0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
