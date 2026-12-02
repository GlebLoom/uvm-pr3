"""Интерпретатор двоичного файла УВМ."""

import argparse
from pathlib import Path

from .isa import INSTRUCTION_BYTES, LOAD, READ, ROL, WIDTHS, WRITE, decode

REGISTER_COUNT = 1 << WIDTHS["reg"]
MEMORY_SIZE = 1 << WIDTHS["address"]
WORD_BITS = 32
WORD_MASK = (1 << WORD_BITS) - 1


def checked_address(address):
    """Не пропускает адрес за пределами памяти."""
    if not 0 <= address < MEMORY_SIZE:
        raise ValueError(f"адрес {address} вне памяти")
    return address


def rotate_left(value, count):
    """Переносит биты, вышедшие слева, обратно в младшие позиции."""
    count %= WORD_BITS
    return ((value << count) | (value >> (WORD_BITS - count))) & WORD_MASK


def step(instruction, registers, memory):
    """Выполняет одну команду над регистрами и памятью данных."""
    opcode, *args = instruction
    if opcode == LOAD:
        register, value = args
        registers[register] = value
    elif opcode == READ:
        offset, base, register = args
        address = checked_address(registers[base] + offset)
        registers[register] = memory.get(address, 0)
    elif opcode == WRITE:
        register, address = args
        memory[address] = registers[register]
    elif opcode == ROL:
        pointer, register, address = args
        count = memory.get(checked_address(registers[pointer]), 0)
        memory[address] = rotate_left(registers[register], count)


def execute(binary):
    """Читает байткод по одной команде и возвращает память данных."""
    registers = [0] * REGISTER_COUNT
    memory = {}
    for offset in range(0, len(binary), INSTRUCTION_BYTES):
        try:
            instruction = decode(binary[offset:offset + INSTRUCTION_BYTES])
            step(instruction, registers, memory)
        except ValueError as error:
            raise ValueError(f"байт {offset}: {error}") from error
    return memory


def write_dump(memory, path, start, end):
    """Пишет ячейки памяти в XML, включая обе границы."""
    checked_address(start)
    checked_address(end)
    if start > end:
        raise ValueError("начало диапазона больше конца")
    with path.open("w", encoding="utf-8") as output:
        output.write('<?xml version="1.0" encoding="utf-8"?>\n')
        output.write(f'<memory start="{start}" end="{end}">\n')
        for address in range(start, end + 1):
            value = memory.get(address, 0)
            output.write(f'  <cell address="{address}">{value}</cell>\n')
        output.write("</memory>\n")


def main():
    """Выполняет файл и сохраняет указанный диапазон памяти."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("binary", type=Path, help="двоичный файл программы")
    cli.add_argument("dump", type=Path, help="выходной XML")
    cli.add_argument("start", type=int, help="первый адрес")
    cli.add_argument("end", type=int, help="последний адрес")
    args = cli.parse_args()
    try:
        memory = execute(args.binary.read_bytes())
        write_dump(memory, args.dump, args.start, args.end)
    except (OSError, ValueError) as error:
        cli.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
