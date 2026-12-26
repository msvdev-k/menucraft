class FileSizeLabel:
    """
    Виджет-метка для представления размера файла в виде удобочитаемой строки.

    :param file_size: Размер файла в байтах
    :param binary: True — расчёт по основанию 1024 (КиБ, МиБ...),
                   False — расчёт по основанию 1000 (кБ, МБ...)
    """

    _BINARY_UNITS = ("Б", "КиБ", "МиБ", "ГиБ", "ТиБ", "ПиБ")
    _DECIMAL_UNITS = ("Б", "кБ", "МБ", "ГБ", "ТБ", "ПБ")

    def __init__(self, file_size: int, binary: bool = True) -> None:
        self._binary = binary
        self._raw_size: int = 0
        self._label: str = ""
        self.value = file_size

    @property
    def value(self) -> int:
        """Исходный размер в байтах"""
        return self._raw_size

    @value.setter
    def value(self, file_size: int) -> None:
        """Обновить отображаемый размер файла"""
        self._raw_size = file_size
        self._label = self._format_size(file_size)

    def _format_size(self, file_size: int) -> str:
        """
        Отформатировать строку отображения

        :param file_size: Размер файла в байтах
        :return: представления размера файла в виде удобочитаемой строки
        """
        units = self._BINARY_UNITS if self._binary else self._DECIMAL_UNITS
        base = 1024.0 if self._binary else 1000.0
        threshold = 900.0

        size = float(file_size)
        unit_idx = 0
        max_idx = len(units) - 1

        while abs(size) > threshold and unit_idx < max_idx:
            unit_idx += 1
            size /= base

        if unit_idx == 0:
            return f"{int(round(size))} {units[0]}"

        return f"{size:.2f} {units[unit_idx]}"

    def __str__(self) -> str:
        return self._label

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self._raw_size!r}, binary={self._binary!r})"

    def __format__(self, format_spec: str) -> str:
        return format(self._label, format_spec)
