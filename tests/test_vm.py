"""Проверки интерпретатора и дампа памяти."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

from src.assembler import parse_program
from src.isa import encode
from src.vm import MEMORY_SIZE, execute, rotate_left, write_dump

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def assemble(source):
    """Готовит байткод для проверки исполнения."""
    return b"".join(encode(fields) for fields in parse_program(source))


class VMTests(unittest.TestCase):
    def test_copy(self):
        memory = execute(assemble((EXAMPLES / "copy.asm").read_text()))
        self.assertEqual([memory[i] for i in range(40, 43)], [7, 0, 11])

    def test_dump_includes_empty_cells_and_bounds(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "dump.xml"
            write_dump({41: 7}, path, 40, 42)
            cells = ElementTree.parse(path).findall("cell")
        self.assertEqual(
            [(int(cell.attrib["address"]), int(cell.text)) for cell in cells],
            [(40, 0), (41, 7), (42, 0)],
        )

    def test_wrong_range(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "dump.xml"
            for start, end in [(3, 2), (-1, 0), (0, MEMORY_SIZE)]:
                with self.subTest(start=start, end=end):
                    with self.assertRaises(ValueError):
                        write_dump({}, path, start, end)
                    self.assertFalse(path.exists())

    def test_truncated_instruction(self):
        with self.assertRaisesRegex(ValueError, "неполная команда"):
            execute(b"\x27")

    def test_rotate_reads_count_from_memory(self):
        memory = execute(assemble((EXAMPLES / "rotate.asm").read_text()))
        self.assertEqual(memory[13], 0x80000001)

    def test_whole_turn_and_wrap(self):
        self.assertEqual(rotate_left(7, 0), 7)
        self.assertEqual(rotate_left(7, 32), 7)
        self.assertEqual(rotate_left(0x80000000, 33), 1)
