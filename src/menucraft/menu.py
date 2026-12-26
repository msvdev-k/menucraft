from __future__ import annotations

from collections.abc import Callable

from .action import Action
from .output import output


class Menu:
    """
    Класс меню. Содержит действия, разделители и вложенные подменю.

    :param title: Название меню (отображается как заголовок и как пункт в родительском меню)
    :param parent: Родительское меню (устанавливается автоматически при вызове add_menu)
    """

    def __init__(self, title: str | None = None, parent: Menu | None = None) -> None:
        self._title = title
        self._parent = parent

        self._items: list[Action | None] = list()
        self._visible_actions: dict[int, Action] = dict()

        self._menu_bar: MenuBar | None = None
        if parent is not None and parent._menu_bar is not None:
            self._set_menu_bar(parent._menu_bar)

    @property
    def title(self) -> str:
        """Заголовок меню"""
        return self._title or ""

    @title.setter
    def title(self, value: str | None) -> None:
        """Обновить заголовок меню"""
        self._title = value

    @property
    def parent(self) -> Menu | None:
        """Родительское меню"""
        return self._parent

    def set_active(self) -> None:
        """Сделать текущее меню активным"""
        if self._menu_bar is not None:
            self._menu_bar._active_menu = self

    def add_action(self, action: Action) -> None:
        """
        Добавить действие в меню

        :param action: Объект Action
        """
        self._items.append(action)

    def add_separator(self) -> None:
        """Добавить визуальный разделитель между пунктами меню"""
        self._items.append(None)

    def add_menu(self, menu: Menu | str) -> Menu:
        """
        Добавить вложенное подменю.
        Можно передать готовый объект Menu или строку с названием для создания нового объекта.

        :param menu: Объект Menu или заголовок нового подменю
        :return: Объект добавленного подменю
        """
        submenu = Menu(menu) if isinstance(menu, str) else menu
        submenu._parent = self
        if self._menu_bar is not None:
            submenu._set_menu_bar(self._menu_bar)
        self._items.append(SwitchMenuAction(lambda: submenu.title, submenu))
        return submenu

    def show(self) -> None:
        """Отобразить пункты текущего меню"""
        if self._title:
            output.print(f"  {self._title}\n")

        self._visible_actions.clear()
        count_visible_actions = sum(
            1 for item in self._items if isinstance(item, Action) and item.visible and item.enabled
        )
        width = 1 if count_visible_actions < 10 else 2
        current_idx = 0

        for item in self._items:
            if item is None:
                output.print()
                continue

            if not item.visible:
                continue

            if not item.enabled:
                output.print(f"  [{' ' * width}] = {item.text}")
                continue

            current_idx += 1
            self._visible_actions[current_idx] = item
            output.print(f"  [{current_idx:0{width}}] = {item.text}")

        back_label = "Возврат" if self._parent is not None else "Выход"
        output.print(f"\n  [Без ввода] = {back_label}\n")

    def on_action(self, action_id: int, debug: bool = False) -> None:
        """
        Выполнить действие по его порядковому номеру в меню.

        :param action_id: Номер пункта меню (начиная с 1)
        :param debug: Режим детального вывода при ошибке
        """

        if 1 <= action_id <= len(self._visible_actions):
            stop_flag = self._visible_actions[action_id].on_action(debug=debug)
        else:
            stop_flag = True
            output.print("!!! Ошибка выбора действия !!!")

        if stop_flag:
            output.input("\nНажмите Enter для продолжения...")

    def _set_menu_bar(self, menu_bar: MenuBar) -> None:
        """Рекурсивно привязывает меню и все его подменю к корневому MenuBar"""
        if self._menu_bar is None:
            self._menu_bar = menu_bar
        for item in self._items:
            if isinstance(item, SwitchMenuAction):
                item.target_menu._set_menu_bar(menu_bar)


class SwitchMenuAction(Action):
    """
    Действие переключения на другое экранное меню

    :param text: Название действия
    :param target_menu: Меню на которое производится переключение
    """

    def __init__(self, text: str | Callable[[], str], target_menu: Menu) -> None:
        super().__init__(text=text, action=self._switch)
        self._target_menu = target_menu

    @property
    def target_menu(self) -> Menu:
        """Меню на которое производится переключение"""
        return self._target_menu

    def _switch(self) -> bool:
        """Переключить меню"""
        self._target_menu.set_active()
        return False


class MenuBar(Menu):
    """
    Корневое меню приложения.
    Управляет навигацией и отслеживает активный экран меню

    :param title: Заголовок главного меню
    """

    def __init__(self, title: str | None = None) -> None:
        super().__init__(title=title, parent=None)
        self._menu_bar: MenuBar = self
        self._active_menu: Menu = self

    def show(self) -> None:
        """Отобразить активное меню приложения"""
        if self._active_menu is self:
            super().show()
        else:
            self._active_menu.show()

    def on_action(self, action_id: int | None, debug: bool = False) -> bool:
        """
        Обработать выбор пользователя в активном меню.

        :param action_id: Номер пункта меню или None (пустой ввод для возврата/выхода)
        :param debug: Режим детального вывода при ошибке
        :return: True — завершить работу приложения, False — продолжить
        """
        if action_id is None:
            if self._active_menu._parent is None:
                return True

            self._active_menu = self._active_menu._parent
            return False

        if self._active_menu is self:
            super().on_action(action_id, debug=debug)
        else:
            self._active_menu.on_action(action_id, debug=debug)

        return False
