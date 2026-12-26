"""
Базовая структура приложения и вложенные подменю.
Запуск: python examples/basic_menu.py
"""

from datetime import datetime

from menucraft import Action, CLIApp, MenuBar, output


def show_time() -> bool:
    now = datetime.now().strftime("%H:%M:%S (%d.%m.%Y)")
    output.print(f"\nТекущее время: {now}")
    return True  # True — попросить нажать Enter перед возвратом в меню


def say_hello() -> bool:
    name = output.input("\nКак вас зовут? >> ").strip() or "Гость"
    output.print(f"Привет, {name}! Добро пожаловать в MenuCraft.")
    return True


def main() -> None:
    # Создаём корневое меню
    main_menu = MenuBar("Главное меню")

    # Добавляем обычные действия и разделитель
    main_menu.add_action(Action("Поприветствовать пользователя", say_hello))
    main_menu.add_action(Action("Показать текущее время", show_time))
    main_menu.add_separator()

    # Создаём вложенное меню первого уровня
    tools_menu = main_menu.add_menu("Инструменты")
    tools_menu.add_action(Action("Проверить систему", lambda: output.print("\nСистема в норме!") or True))

    # Создаём меню второго уровня внутри "Инструментов"
    advanced_menu = tools_menu.add_menu("Дополнительные утилиты")
    advanced_menu.add_action(Action("Очистить временные файлы", lambda: output.print("\nКэш очищен!") or True))

    # Запускаем приложение
    app = CLIApp("Демонстрация MenuCraft — Базовый пример", main_menu)
    app.run()


if __name__ == "__main__":
    main()
