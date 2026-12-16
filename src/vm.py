"""Интерпретатор с раздельной памятью кода и 32-битных данных."""
from .assembler import OP_BITREV, OP_LOAD, OP_READ, OP_WRITE
from .codec import decode

MEMORY_SIZE = 1 << 15
WORD_BITS = 32
WORD_MASK = (1 << WORD_BITS) - 1


def bitreverse(value):
    """Развернуть ровно 32 бита беззнакового слова."""
    value &= WORD_MASK
    result = 0
    for _ in range(WORD_BITS):
        result = (result << 1) | (value & 1)
        value >>= 1
    return result


class VirtualMachine:
    """Исполняет команды последовательно до конца машинного кода."""

    def __init__(self, code):
        """Создать независимые память команд и память данных."""
        self.code = bytes(code)
        self.memory = [0] * MEMORY_SIZE
        self.pc = 0

    def address(self, value):
        """Проверить адрес без циклического переполнения."""
        if not 0 <= value < MEMORY_SIZE:
            raise ValueError(f"Адрес вне памяти: {value}")
        return value

    def read(self, address):
        """Прочитать ячейку памяти данных."""
        return self.memory[self.address(address)]

    def write(self, address, value):
        """Сохранить беззнаковое 32-битное значение."""
        self.memory[self.address(address)] = value & WORD_MASK

    def execute(self, item):
        """Выполнить базовую команду с прямой/косвенной адресацией."""
        opcode = item["A"]
        b, c = item["B"], item["C"]
        if opcode == OP_LOAD:
            self.write(b, c)
        elif opcode == OP_READ:
            self.write(item["D"], self.read(self.read(c) + b))
        elif opcode == OP_WRITE:
            self.write(self.read(c), self.read(b))
        elif opcode == OP_BITREV:
            source = self.read(item["D"]) + c
            target = self.read(item["E"]) + b
            self.write(target, bitreverse(self.read(source)))
        else:
            raise ValueError(f"Команда ещё не реализована: {opcode}")

    def run(self):
        """Выбирать, декодировать и исполнять команды до конца файла."""
        while self.pc < len(self.code):
            instruction, next_pc = decode(self.code, self.pc)
            self.execute(instruction)
            self.pc = next_pc
        return self

    def dump(self, start, end):
        """Вернуть JSON-совместимый словарь включительного диапазона."""
        self.address(start)
        self.address(end)
        if start > end:
            raise ValueError("Начало диапазона больше конца")
        return {str(i): self.memory[i] for i in range(start, end + 1)}
