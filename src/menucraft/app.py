from .menu import MenuBar
from .output import output


class CLIApp:
    """
    Основной класс консольного приложения.

    :param header: Заголовок приложения
    :param menu_bar: Корневое меню приложения
    :param debug: Режим отладки (подробный вывод описания ошибок в действиях)
    :param clear_screen: Очищать ли экран терминала перед каждым отображением меню
    """

    def __init__(self,
                 header: str,
                 menu_bar: MenuBar,
                 debug: bool = False,
                 clear_screen: bool = True) -> None:
        self._header = header
        self._menu_bar = menu_bar
        self._debug = debug
        self._clear_screen = clear_screen
        self._is_exit = False

    @property
    def debug(self) -> bool:
        """Режим отладки приложения"""
        return self._debug

    @debug.setter
    def debug(self, value: bool) -> None:
        """Включить или выключить режим отладки"""
        self._debug = value

    def show_header(self) -> None:
        """Отобразить заголовок приложения"""
        line = "=" * (len(self._header) + 12)
        output.print(line)
        output.print(" " * 5, self._header)
        output.print(line, "\n", sep="")

    def footer(self) -> None:
        """Отобразить нижнюю часть приложения, предлагающую пользователю ввести команду"""
        raw_input = output.input(">> ").strip()

        if not raw_input:
            self._is_exit |= self._menu_bar.on_action(None, debug=self._debug)
        elif raw_input.isascii() and raw_input.isdigit():
            self._menu_bar.on_action(int(raw_input), debug=self._debug)
        else:
            output.print("\nОшибка введённой команды")
            output.input("\nНажмите Enter для продолжения...")

    def quit(self) -> None:
        """Запланировать корректное завершение главного цикла приложения"""
        self._is_exit = True

    def run(self) -> None:
        """Запустить главный цикл обработки событий приложения"""
        self._is_exit = False
        try:
            while not self._is_exit:
                if self._clear_screen:
                    output.clear()
                self.show_header()
                self._menu_bar.show()
                self.footer()

        except (KeyboardInterrupt, EOFError):
            self._is_exit = True
            output.print("\nРабота приложения прервана пользователем")
