"""Ассемблер для УВМ варианта 2."""

import argparse
from pathlib import Path

from .isa import INSTRUCTIONS, WIDTHS, encode


def parse_operand(token, kind):
    """Переводит операнд в число и проверяет, что оно помещается в поле."""
    token = token.strip()
    if kind == "reg":
        if not token.lower().startswith("r"):
            raise ValueError(f"ожидался регистр, встретилось {token!r}")
        token = token[1:]
    base = 16 if token.lower().startswith("0x") else 10
    value = int(token, base)
    if not 0 <= value < 1 << WIDTHS[kind]:
        raise ValueError(f"число {value} не помещается в поле {kind}")
    return value


def parse_instruction(line):
    """Разбирает строку в кортеж из кода операции и полей по порядку."""
    mnemonic, _, operands = line.partition(" ")
    mnemonic = mnemonic.upper()
    if mnemonic not in INSTRUCTIONS:
        raise ValueError(f"неизвестная команда {mnemonic!r}")
    opcode, kinds = INSTRUCTIONS[mnemonic]
    tokens = operands.split(",") if operands else []
    if len(tokens) != len(kinds):
        raise ValueError(f"у {mnemonic} должно быть {len(kinds)} операндов")
    values = (parse_operand(t, kind) for t, kind in zip(tokens, kinds))
    return (opcode, *values)


def parse_program(source):
    """Читает программу и указывает номер строки при ошибке."""
    program = []
    for line_number, raw in enumerate(source.splitlines(), start=1):
        line = raw.partition(";")[0].strip()
        if not line:
            continue
        try:
            program.append(parse_instruction(line.replace("\t", " ")))
        except ValueError as error:
            raise ValueError(f"строка {line_number}: {error}") from error
    return program


def main():
    """Собирает файл и при необходимости показывает байты."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, help="исходный файл")
    cli.add_argument("output", type=Path, help="выходной файл")
    cli.add_argument("--test", action="store_true", help="показать байты")
    args = cli.parse_args()
    try:
        program = parse_program(args.source.read_text(encoding="utf-8"))
        machine = [encode(instruction) for instruction in program]
        args.output.write_bytes(b"".join(machine))
    except (OSError, ValueError) as error:
        cli.exit(1, f"Ошибка: {error}\n")
    print(f"Команд: {len(program)}")
    if args.test:
        for instruction in machine:
            print(", ".join(f"0x{byte:02X}" for byte in instruction))



if __name__ == "__main__":
    main()
