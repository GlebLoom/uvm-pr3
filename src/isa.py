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
