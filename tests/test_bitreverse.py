"""Независимые эталоны 32-битного разворота и косвенной адресации."""
import unittest
from src.codec import assemble
from src.vm import VirtualMachine, bitreverse, WORD_MASK


class BitreverseTests(unittest.TestCase):
    """АЛУ и адресация команды BITREV."""

    def test_known_values(self):
        """Значения включают старший бит и чередующиеся биты."""
        cases = {0: 0, 1: 0x80000000, 13: 0xB0000000,
                 0x80000000: 1, WORD_MASK: WORD_MASK,
                 0x55555555: 0xAAAAAAAA}
        for value, expected in cases.items():
            self.assertEqual(bitreverse(value), expected)
            self.assertEqual(bitreverse(expected), value)

    def test_offsets(self):
        """B — смещение результата, C — смещение операнда."""
        vm = VirtualMachine(assemble("BITREV 3, 7, 10, 11"))
        vm.memory[10], vm.memory[11] = 100, 200
        vm.memory[107] = 13
        vm.run()
        self.assertEqual(vm.memory[203], 0xB0000000)
        self.assertEqual(vm.memory[107], 13)
        self.assertEqual(vm.memory[200], 0)

    def test_in_place(self):
        """Совпадение адресов источника и результата допустимо."""
        vm = VirtualMachine(assemble("BITREV 0, 0, 10, 10"))
        vm.memory[10], vm.memory[100] = 100, 1
        self.assertEqual(vm.run().memory[100], 0x80000000)

    def test_target_outside_memory(self):
        """Выход адреса результата за память запрещён."""
        vm = VirtualMachine(assemble("BITREV 1, 0, 10, 11"))
        vm.memory[11] = 32767
        with self.assertRaises(ValueError):
            vm.run()
