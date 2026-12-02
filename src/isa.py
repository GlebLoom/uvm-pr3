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
