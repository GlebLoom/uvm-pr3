"""Проверки разбора команд и кодирования."""

from pathlib import Path
import unittest

from src.assembler import parse_program
from src.isa import encode

SPEC = Path(__file__).resolve().parents[1] / "examples" / "spec.asm"
FIELDS = [(39, 1, 197), (55, 376, 6, 0), (56, 0, 807), (31, 2, 1, 958)]


class ParseTests(unittest.TestCase):
    def test_examples_from_assignment(self):
        self.assertEqual(parse_program(SPEC.read_text()), FIELDS)

    def test_comments_and_hex(self):
        self.assertEqual(
            parse_program("; пример\n\nload\tr7, 0x10 ; конец\n"),
            [(39, 7, 16)],
        )

    def test_bad_operand_reports_line(self):
        with self.assertRaisesRegex(ValueError, "строка 2"):
            parse_program("\nLOAD r8, 0")


class EncodeTests(unittest.TestCase):
    def test_assignment_bytes(self):
        actual = [encode(fields).hex(" ") for fields in FIELDS]
        expected = [
            "67 8a 01 00 00",
            "37 5e 30 00 00",
            "38 4e 06 00 00",
            "9f e2 3b 00 00",
        ]
        self.assertEqual(actual, expected)

    def test_address_reaches_fifth_byte(self):
        self.assertEqual(encode((31, 0, 0, 1 << 20)).hex(" "),
                         "1f 00 00 00 01")
