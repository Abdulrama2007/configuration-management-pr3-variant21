"""Побитовое кодирование команд в little-endian и декодирование."""
from .assembler import SPECS

BY_OPCODE = {spec[0]: spec for spec in SPECS.values()}


def encode(instruction):
    """Упаковать проверенные поля одной команды в 5 или 6 байт."""
    opcode = instruction["A"]
    if opcode not in BY_OPCODE:
        raise ValueError(f"Неизвестный код: {opcode}")
    _, size, fields = BY_OPCODE[opcode]
    if set(instruction) != {"A"} | {key for key, _, _ in fields}:
        raise ValueError("Неверный набор полей команды")
    word = opcode
    for key, shift, width in fields:
        value = instruction[key]
        if type(value) is not int or not 0 <= value < 1 << width:
            raise ValueError(f"Поле {key} за пределами {width} бит")
        word |= value << shift
    return word.to_bytes(size, "little")


def decode(code, pc):
    """Прочитать одну команду; вернуть поля и следующий адрес команды."""
    if not 0 <= pc < len(code):
        raise ValueError("Указатель команд вне программы")
    opcode = code[pc]
    if opcode not in BY_OPCODE:
        raise ValueError(f"Неизвестный код {opcode} по адресу {pc}")
    _, size, fields = BY_OPCODE[opcode]
    if pc + size > len(code):
        raise ValueError(f"Обрезанная команда по адресу {pc}")
    word = int.from_bytes(code[pc:pc + size], "little")
    used = 8
    instruction = {"A": opcode}
    for key, shift, width in fields:
        instruction[key] = (word >> shift) & ((1 << width) - 1)
        used = max(used, shift + width)
    if word >> used:
        raise ValueError("Ненулевые резервные биты")
    return instruction, pc + size


def assemble(text):
    """Преобразовать текст программы в машинный код."""
    from .assembler import parse
    return b"".join(encode(item) for item in parse(text))
