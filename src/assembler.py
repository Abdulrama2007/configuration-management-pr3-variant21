"""Разбор традиционного ассемблера в поля инструкций УВМ."""

OP_LOAD = 70
OP_READ = 189
OP_WRITE = 247
OP_BITREV = 155

SPECS = {
    "LOAD": (OP_LOAD, 5, (("B", 8, 15), ("C", 23, 13))),
    "READ": (OP_READ, 6, (("B", 8, 5), ("C", 13, 15), ("D", 28, 15))),
    "WRITE": (OP_WRITE, 5, (("B", 8, 15), ("C", 23, 15))),
    "BITREV": (OP_BITREV, 6, (("B", 8, 5), ("C", 13, 5),
                              ("D", 18, 15), ("E", 33, 15))),
}


def parse(text):
    """Вернуть список словарей A, B, C, D, E из текста программы."""
    instructions = []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.split(";", 1)[0].strip()
        if line:
            try:
                instructions.append(parse_line(line))
            except ValueError as error:
                raise ValueError(f"Строка {number}: {error}") from error
    return instructions


def parse_line(line):
    """Проверить мнемонику, число аргументов и границы полей."""
    mnemonic, *operands = line.split(maxsplit=1)
    name = mnemonic.upper()
    if name not in SPECS:
        raise ValueError(f"Неизвестная команда: {name}")
    opcode, _, fields = SPECS[name]
    args = operands[0].split(",") if operands else []
    if len(args) != len(fields):
        raise ValueError(f"{name}: требуется аргументов: {len(fields)}")
    result = {"A": opcode}
    for token, (key, _, width) in zip(args, fields):
        try:
            value = int(token.strip(), 0)
        except ValueError as error:
            raise ValueError(f"Некорректное целое: {token}") from error
        if not 0 <= value < 1 << width:
            raise ValueError(f"Поле {key}: допустимо 0..{(1 << width) - 1}")
        result[key] = value
    return result
