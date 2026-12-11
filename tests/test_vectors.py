"""Сквозная проверка трёх программ по тестовой задаче."""
import unittest
from pathlib import Path
from src.codec import assemble
from src.vm import VirtualMachine

ROOT = Path(__file__).resolve().parents[1]
DATA = [
    [0, 1, 2, 3, 4, 5, 6, 7],
    [1, 2, 4, 8, 16, 32, 64, 128],
    [13, 255, 256, 1023, 4095, 8191, 42, 100],
]


class VectorTests(unittest.TestCase):
    """Исходные векторы сохраняются, новые содержат разворот битов."""

    def test_three_vectors(self):
        """Ожидания вычисляются независимым строковым способом."""
        for number, source in enumerate(DATA, 1):
            with self.subTest(example=number):
                path = ROOT / f"examples/vector{number}.asm"
                vm = VirtualMachine(assemble(path.read_text())).run()
                expected = [int(f"{x:032b}"[::-1], 2) for x in source]
                self.assertEqual(vm.memory[100:108], source)
                self.assertEqual(vm.memory[200:208], expected)
