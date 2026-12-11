"""Проверки памяти, адресации и обработки ошибок интерпретатора."""
import unittest
from pathlib import Path
from src.codec import assemble
from src.vm import VirtualMachine

ROOT = Path(__file__).resolve().parents[1]


class MemoryTests(unittest.TestCase):
    """Базовые операции памяти."""

    def test_copy(self):
        """Массив копируется без изменения исходных ячеек."""
        source = (ROOT / "examples/copy.asm").read_text(encoding="utf-8")
        vm = VirtualMachine(assemble(source)).run()
        self.assertEqual(vm.memory[100:103], [12, 34, 56])
        self.assertEqual(vm.memory[200:203], [12, 34, 56])

    def test_separate_memory(self):
        """Запись по нулевому адресу не изменяет машинный код."""
        code = assemble("LOAD 0, 123\nLOAD 1, 456")
        vm = VirtualMachine(code).run()
        self.assertEqual(vm.code, code)
        self.assertEqual(vm.memory[:2], [123, 456])

    def test_indirect_read(self):
        """READ использует память[C] + B, а не C + B."""
        vm = VirtualMachine(assemble("READ 3, 10, 20"))
        vm.memory[10], vm.memory[103] = 100, 4321
        self.assertEqual(vm.run().memory[20], 4321)

    def test_out_of_bounds(self):
        """Косвенные адреса и диапазоны строго проверяются."""
        vm = VirtualMachine(assemble("READ 1, 10, 20"))
        vm.memory[10] = 32767
        with self.assertRaises(ValueError):
            vm.run()
        for start, end in ((-1, 0), (0, 32768), (3, 2)):
            with self.assertRaises(ValueError):
                vm.dump(start, end)

    def test_empty_program(self):
        """Пустая программа сохраняет нулевую память."""
        self.assertEqual(VirtualMachine(b"").run().dump(0, 0), {"0": 0})
