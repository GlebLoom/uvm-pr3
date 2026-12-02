"""Проверка трёх векторных программ через команды запуска."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
CASES = (
    ([1, 2, 3, 4, 5, 6, 7], [2, 8, 24, 64, 160, 384, 896]),
    ([31, 5, 0, 16, 31, 32, 1], [2147483649, 0, 9, 1, 1, 17, 10]),
    ([34, 64, 33, 63, 65, 31, 17], [40, 4, 14, 2147483652, 62, 2147483648,
                                    4294836227]),
)


class VectorTests(unittest.TestCase):
    def test_examples(self):
        for number, (counts, expected) in enumerate(CASES, start=1):
            with self.subTest(example=number), TemporaryDirectory() as tmp:
                program = ROOT / "examples" / f"vector{number}.asm"
                binary = Path(tmp) / "program.bin"
                dump = Path(tmp) / "memory.xml"
                launcher = ROOT / "run.sh"
                subprocess.run([launcher, "asm", program, binary],
                               capture_output=True, check=True, cwd=tmp)
                subprocess.run([launcher, "vm", binary, dump, "100", "206"],
                               capture_output=True, check=True, cwd=tmp)
                cells = ElementTree.parse(dump).findall("cell")
                memory = {int(c.attrib["address"]): int(c.text) for c in cells}
                self.assertEqual([memory[i] for i in range(100, 107)],
                                 expected)
                self.assertEqual([memory[i] for i in range(200, 207)], counts)
