"""
Динамические пункты меню, права доступа и программный выход.
Запуск: python examples/dynamic_state.py
"""

from menucraft import Action, CLIApp, MenuBar, output


class AppState:
    """Хранилище состояния приложения."""

    def __init__(self) -> None:
        self.user: str | None = None
        self.sound_enabled: bool = True
        self.notifications: bool = False


def main() -> None:
    state = AppState()
    menu_bar = MenuBar("Панель управления")
    app = CLIApp("Динамическое меню MenuCraft", menu_bar)

    def login_or_logout() -> bool:
        if state.user is None:
            name = output.input("\nВведите логин (например, admin): ").strip()
            if name:
                state.user = name
                output.print(f"Вы вошли как {state.user}")
                return True
            return False
        else:
            output.print(f"\nПользователь {state.user} вышел из системы.")
            state.user = None
            return True

    def toggle_sound() -> bool:
        state.sound_enabled = not state.sound_enabled
        return False  # False — мгновенно перерисовать меню без ожидания Enter

    def toggle_notifications() -> bool:
        state.notifications = not state.notifications
        return False

    # 1. Пункт с динамическим текстом (Вход / Выход)
    menu_bar.add_action(
        Action(
            text=lambda: f"Выйти ({state.user})" if state.user else "Войти в систему",
            action=login_or_logout,
        )
    )

    menu_bar.add_separator()

    # 2. Переключатели настроек с мгновенным обновлением текста
    menu_bar.add_action(
        Action(
            text=lambda: f"Звук: {'[ВКЛ]' if state.sound_enabled else '[ВЫКЛ]'}",
            action=toggle_sound,
        )
    )
    menu_bar.add_action(
        Action(
            text=lambda: f"Уведомления: {'[ВКЛ]' if state.notifications else '[ВЫКЛ]'}",
            action=toggle_notifications,
        )
    )

    menu_bar.add_separator()

    # 3. Пункт виден всегда, но доступен (enabled) только авторизованным
    menu_bar.add_action(
        Action(
            text="Личный кабинет (требуется вход)",
            action=lambda: output.print(f"\nДобро пожаловать в профиль, {state.user}!") or True,
            enabled=lambda: state.user is not None,
        )
    )

    # 4. Пункт полностью скрыт (visible=False), пока не зайдёт пользователь с логином "admin"
    menu_bar.add_action(
        Action(
            text="Админ-панель (секретный раздел)",
            action=lambda: output.print("\nДоступ к настройкам сервера открыт.") or True,
            visible=lambda: state.user == "admin",
        )
    )

    menu_bar.add_separator()

    # 5. Явный пункт выхода через app.quit()
    menu_bar.add_action(Action("Завершить работу", lambda: app.quit() or False))

    app.run()


if __name__ == "__main__":
    main()
