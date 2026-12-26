import unittest

from menucraft.widgets import FileSizeLabel


class TestFileSizeLabel(unittest.TestCase):
    """Тесты для виджета FileSizeLabel."""

    def test_bytes_zero_and_small_values(self) -> None:
        self.assertEqual(str(FileSizeLabel(0)), "0 Б")
        self.assertEqual(str(FileSizeLabel(512)), "512 Б")
        self.assertEqual(str(FileSizeLabel(900)), "900 Б")

    def test_binary_units(self) -> None:
        self.assertEqual(str(FileSizeLabel(901)), "0.88 КиБ")
        self.assertEqual(str(FileSizeLabel(1024)), "1.00 КиБ")
        self.assertEqual(str(FileSizeLabel(1024 ** 2)), "1.00 МиБ")
        self.assertEqual(str(FileSizeLabel(1024 ** 3)), "1.00 ГиБ")
        self.assertEqual(str(FileSizeLabel(1024 ** 4)), "1.00 ТиБ")
        self.assertEqual(str(FileSizeLabel(1024 ** 5)), "1.00 ПиБ")

    def test_decimal_units(self) -> None:
        self.assertEqual(str(FileSizeLabel(1000, binary=False)), "1.00 кБ")
        self.assertEqual(str(FileSizeLabel(1000 ** 2, binary=False)), "1.00 МБ")
        self.assertEqual(str(FileSizeLabel(1000 ** 3, binary=False)), "1.00 ГБ")

    def test_negative_values(self) -> None:
        self.assertEqual(str(FileSizeLabel(-500)), "-500 Б")
        self.assertEqual(str(FileSizeLabel(-2048)), "-2.00 КиБ")

    def test_value_property_and_setter(self) -> None:
        label = FileSizeLabel(1024)
        self.assertEqual(label.value, 1024)
        self.assertEqual(str(label), "1.00 КиБ")

        label.value = 2048
        self.assertEqual(label.value, 2048)
        self.assertEqual(str(label), "2.00 КиБ")

    def test_repr_and_format(self) -> None:
        label = FileSizeLabel(1024, binary=True)
        self.assertEqual(repr(label), "FileSizeLabel(1024, binary=True)")
        self.assertEqual(f"{label:>12}", "    1.00 КиБ")


if __name__ == "__main__":
    unittest.main(verbosity=2)
