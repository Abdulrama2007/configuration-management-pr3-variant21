"""Проверки промежуточного представления и ошибок исходного текста."""
import unittest
from src.assembler import parse


class ParserTests(unittest.TestCase):
    """Соответствие полям спецификации."""

    def test_fields(self):
        """Команды имеют ожидаемые поля."""
        self.assertEqual(parse("LOAD 297, 485"),
                         [{"A": 70, "B": 297, "C": 485}])
        self.assertEqual(parse("BITREV 0, 7, 296, 514")[0],
                         dict(A=155, B=0, C=7, D=296, E=514))

    def test_invalid_source(self):
        """Ошибочные поля и синтаксис отклоняются."""
        for source in ("BAD 1", "LOAD 1", "READ 32, 0, 0",
                       "LOAD -1, 0", "LOAD 0, 8192", "LOAD x, 1",
                       "LOAD 0, 1,", "WRITE 0, 32768"):
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    parse(source)

    def test_comments(self):
        """Пустые строки, регистр и комментарии допустимы."""
        self.assertEqual(parse("; пусто\nload 0x10, 0b11 ; ok"),
                         [dict(A=70, B=16, C=3)])
