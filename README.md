# MenuCraft

![Python Version](https://shields.io)
![License](https://shields.io)
![Dependencies](https://shields.io)

**MenuCraft** — лёгкий фреймворк на чистом Python для организации интерактивных консольных (CLI) приложений с
многоуровневыми меню. Архитектура и API библиотеки вдохновлены философией **Qt** (`MenuBar`, `Menu`, `Action`).

Фреймворк не требует сторонних зависимостей, работает в Linux, Windows и macOS и предоставляет потокобезопасный
инструмент вывода с поддержкой индикатора прогресса.

---

## Основные возможности

* **Стилистика Qt**: привычная и понятная иерархия компонентов (`CLIApp`, `MenuBar`, `Menu`, `Action`).
* **Нулевые зависимости**: работает исключительно на стандартной библиотеке Python 3.10+.
* **Динамические пункты меню**: текст, доступность (`enabled`) и видимость (`visible`) любого действия могут задаваться
  функциями и меняться «на лету».
* **Безопасный консольный вывод (`output`)**: потокобезопасный вывод сообщений поверх активного прогресс-бара без
  искажения строки состояния.
* **Умная навигация**: автоматическая нумерация видимых пунктов, поддержка разделителей, вложенных подменю любой глубины
  и штатный выход по `Ctrl+C` / `Ctrl+D`.
* **Встроенные виджеты**: `FileSizeLabel` для форматирования размеров файлов в двоичной (`КиБ`, `МиБ`) и десятичной (
  `кБ`, `МБ`) системах.

---

## Установка

### Из собранного `.whl` пакета

```bash
pip install dist/menucraft-2026.12.26-py3-none-any.whl
```

### Для разработки (Editable mode)

```bash
git clone https://github.com
cd menucraft
pip install -e . --no-build-isolation
```

---

## Быстрый старт

Создайте файл `main.py` и запустите ваше первое интерактивное приложение:

```python
import time
from menucraft import Action, CLIApp, FileSizeLabel, MenuBar, output


def scan_files() -> bool:
    output.print("Начинаем сканирование директории...")
    with output.progress(clear=False):
        for i in range(101):
            time.sleep(0.02)
            if i % 25 == 0 and i > 0:
                output.print(f"Проверено {i}% файлов")
            output.progress_update(i)

    size = FileSizeLabel(15_728_640)  # 15.00 МиБ
    output.print(f"\nГотово! Найдено данных: {size}")
    return True  # True — сделать паузу перед возвратом в меню


def main() -> None:
    # 1. Создаём корневое меню
    menu_bar = MenuBar("Главное меню")

    # 2. Добавляем действия и разделители
    menu_bar.add_action(Action("Сканировать файлы", scan_files))
    menu_bar.add_separator()

    # 3. Создаём вложенное подменю
    settings_menu = menu_bar.add_menu("Настройки")
    settings_menu.add_action(Action("Сбросить кэш", lambda: output.print("Кэш очищен!")))

    # 4. Запускаем приложение
    app = CLIApp("Файловый менеджер v1.0", menu_bar)
    app.run()


if __name__ == "__main__":
    main()
```

### Как это выглядит в терминале:

```text
==================================
     Файловый менеджер v1.0
==================================

  Главное меню

  [1] = Сканировать файлы

  [2] = Настройки

  [Без ввода] = Выход

>> 
```

---

## Примеры использования

### 1. Динамические пункты меню (`text`, `enabled`, `visible`)

Вы можете передавать функции (`Callable`) вместо статических значений, чтобы интерфейс реагировал на состояние
программы:

```python
from menucraft import Action, MenuBar, output

state = {"sound": True, "is_admin": False}


def toggle_sound() -> bool:
    state["sound"] = not state["sound"]
    return False  # False — мгновенно перерисовать меню без ожидания Enter


menu = MenuBar("Параметры")

# Текст пункта меняется при каждом нажатии
menu.add_action(
    Action(
        text=lambda: f"Звук: {'ВКЛ' if state['sound'] else 'ВЫКЛ'}",
        action=toggle_sound,
    )
)

# Пункт виден, но заблокирован (отображается без номера: [ ] = Удалить базу)
menu.add_action(
    Action(
        text="Удалить базу данных",
        action=lambda: output.print("База удалена"),
        enabled=lambda: state["is_admin"],
    )
)

# Пункт полностью скрыт из меню, пока условие False
menu.add_action(
    Action(
        text="Секретная панель",
        action=lambda: output.print("Доступ разрешён"),
        visible=lambda: state["is_admin"],
    )
)
```

### 2. Вывод логов поверх индикатора прогресса

Объект `output` гарантирует, что вызов `output.print()` из основного или фонового потока не испортит строку прогресса:

```python
import time
from menucraft import output

with output.progress(clear=True):
    for step in range(1, 101):
        time.sleep(0.03)
        if step == 50:
            output.print("Половина пути пройдена!")
        output.progress_update(step)

output.print("Задача успешно завершена.")
```

### 3. Форматирование размеров файлов (`FileSizeLabel`)

```python
from menucraft import FileSizeLabel

print(FileSizeLabel(512))  # 512 Б
print(FileSizeLabel(1_048_576))  # 1.00 МиБ (основание 1024)
print(FileSizeLabel(1_000_000, binary=False))  # 1.00 МБ (основание 1000)

# Поддержка выравнивания в f-строках
size = FileSizeLabel(2048)
print(f"Размер: {size:>10}")  # Размер:   2.00 КиБ
```

---

## Структура API

| Класс / Объект      | Назначение                                                                                                                |
|:--------------------|:--------------------------------------------------------------------------------------------------------------------------|
| **`CLIApp`**        | Главный цикл приложения. Управляет заголовком, очисткой экрана, вводом команд и режимом отладки (`debug`).                |
| **`MenuBar`**       | Корневое меню приложения. Отслеживает текущий активный экран и управляет возвратом назад.                                 |
| **`Menu`**          | Экран меню. Поддерживает добавление действий (`add_action`), разделителей (`add_separator`) и подменю (`add_menu`).       |
| **`Action`**        | Элемент действия. Принимает статический или динамический `text`, функцию-обработчик, а также флаги `enabled` и `visible`. |
| **`output`**        | Потокобезопасный синглтон для ввода/вывода (`print`, `input`, `clear`, `progress`).                                       |
| **`FileSizeLabel`** | Виджет для человекочитаемого представления размера данных в байтах.                                                       |

---

## Запуск тестов

Проект покрыт модульными тестами на стандартной библиотеке `unittest`:

```bash
python -m unittest discover -s tests -v
```

---

## Лицензия

Этот проект распространяется под лицензией **GNU General Public License v3.0 (GPLv3)**. Подробности смотрите в
файле [LICENSE](LICENSE).
