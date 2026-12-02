"""Поля команд УВМ для варианта 2."""

OPCODE_BITS = 6
WIDTHS = {"reg": 3, "const": 17, "offset": 13, "address": 21}

LOAD = 39
READ = 55
WRITE = 56
ROL = 31

INSTRUCTIONS = {
    "LOAD": (LOAD, ("reg", "const")),
    "READ": (READ, ("offset", "reg", "reg")),
    "WRITE": (WRITE, ("reg", "address")),
    "ROL": (ROL, ("reg", "reg", "address")),
}

INSTRUCTION_BYTES = 5
OPERANDS = {opcode: kinds for opcode, kinds in INSTRUCTIONS.values()}


def encode(instruction):
    """Упаковывает поля команды от младших битов к старшим."""
    opcode, *values = instruction
    word = opcode
    shift = OPCODE_BITS
    for value, kind in zip(values, OPERANDS[opcode]):
        word |= value << shift
        shift += WIDTHS[kind]
    return word.to_bytes(INSTRUCTION_BYTES, "little")


def decode(data):
    """Восстанавливает значения полей одной команды из пяти байтов."""
    if len(data) != INSTRUCTION_BYTES:
        raise ValueError("неполная команда")
    word = int.from_bytes(data, "little")
    opcode = word & ((1 << OPCODE_BITS) - 1)
    if opcode not in OPERANDS:
        raise ValueError(f"неизвестный код операции {opcode}")
    word >>= OPCODE_BITS
    values = []
    for kind in OPERANDS[opcode]:
        width = WIDTHS[kind]
        values.append(word & ((1 << width) - 1))
        word >>= width
    if word:
        raise ValueError("в резервных битах команды есть единицы")
    return (opcode, *values)
