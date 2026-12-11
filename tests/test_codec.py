"""Эталонные байты, граничные поля и повреждённые инструкции."""
import unittest
from src.assembler import parse, SPECS
from src.codec import assemble, encode, decode

CASES = [
    ("LOAD 297, 485", "46 29 81 F2 00"),
    ("READ 25, 137, 317", "BD 39 11 D0 13 00"),
    ("WRITE 417, 452", "F7 A1 01 E2 00"),
    ("BITREV 0, 7, 296, 514", "9B E0 A0 04 04 04"),
]


class CodecTests(unittest.TestCase):
    """Машинное представление соответствует спецификации."""

    def test_specification(self):
        """Проверить все четыре эталона и обратное преобразование."""
        for source, expected in CASES:
            with self.subTest(source=source):
                code = assemble(source)
                self.assertEqual(code, bytes.fromhex(expected))
                instruction, pc = decode(code, 0)
                self.assertEqual(instruction, parse(source)[0])
                self.assertEqual(pc, len(code))

    def test_boundaries(self):
        """Минимальные и максимальные значения сохраняются точно."""
        for opcode, _, fields in SPECS.values():
            for maximum in (False, True):
                item = {"A": opcode}
                item.update({k: (1 << w) - 1 if maximum else 0
                             for k, _, w in fields})
                self.assertEqual(decode(encode(item), 0)[0], item)

    def test_corrupted_code(self):
        """Неизвестный код, обрыв и резервные биты запрещены."""
        for code in (b"", b"\x00", b"\x46", b"\x46\0\0\0\x80"):
            with self.subTest(code=code):
                with self.assertRaises(ValueError):
                    decode(code, 0)
