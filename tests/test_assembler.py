"""Проверки разбора команд и кодирования."""

from pathlib import Path
import unittest

from src.assembler import parse_program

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
