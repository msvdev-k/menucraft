import traceback
from collections.abc import Callable

from .output import output


class Action:
    """
    Действие, выполняемое при выборе пункта меню

    :param text: Название действия или функция, возвращающая название
    :param action: Функция, вызываемая при активации действия.
                   Возвращает True (или None) для паузы после выполнения,
                   False — для мгновенного возврата в меню.
    :param enabled: Доступность пункта меню (bool или функция)
    :param visible: Видимость пункта меню (bool или функция)
    """

    def __init__(self,
                 text: str | Callable[[], str],
                 action: Callable[[], bool | None],
                 enabled: bool | Callable[[], bool] = True,
                 visible: bool | Callable[[], bool] = True) -> None:
        self._text = text
        self._action = action
        self._enabled = enabled
        self._visible = visible

    @property
    def text(self) -> str:
        """Название действия, отображаемое в меню"""
        return self._text() if callable(self._text) else self._text

    @text.setter
    def text(self, value: str | Callable[[], str]) -> None:
        """Обновить название действия"""
        self._text = value

    @property
    def enabled(self) -> bool:
        """Проверка, доступно ли действие для выбора"""
        return self._enabled() if callable(self._enabled) else self._enabled

    @enabled.setter
    def enabled(self, value: bool | Callable[[], bool]) -> None:
        """Установить доступность действия"""
        self._enabled = value

    @property
    def visible(self) -> bool:
        """Проверка, отображается ли действие в меню"""
        return self._visible() if callable(self._visible) else self._visible

    @visible.setter
    def visible(self, value: bool | Callable[[], bool]) -> None:
        """Установить видимость действия"""
        self._visible = value

    def on_action(self, debug: bool = False) -> bool:
        """
        Выполнить действие

        :param debug: Выводить ли полный стек вызовов при ошибке
        :return: True — выполнить задержку (ожидание Enter), False — не выполнять
        """
        if not self.enabled:
            output.print("!!! Действие недоступно !!!")
            return True

        try:
            stop_flag = self._action()
            return True if stop_flag is None else bool(stop_flag)

        except Exception as exc:
            output.print(f"ERROR: {exc}")
            if debug:
                output.print(traceback.format_exc())
            return True

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(text={self.text!r}, enabled={self.enabled!r})"
