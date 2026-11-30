"""Тестовая программа этапа 3: копирование массива."""

import unittest

import assembler
import interpreter
from helpers import TempDirTestCase, program_path, read_dump, run_main

SOURCE = {200: 11, 201: 22, 202: 33, 203: 44, 204: 55}
DESTINATION = {300: 11, 301: 22, 302: 33, 303: 44, 304: 55}
GAP = range(205, 300)


class CopyArrayTest(TempDirTestCase):
    """Массив копируется с адресов 200..204 на адреса 300..304."""

    def test_array_is_copied(self):
        """Через CLI: ассемблирование, выполнение, XML-дамп."""
        binary, dump = self.path("copy.bin"), self.path("copy.xml")
        code, _, _ = run_main(assembler.main, [
            "-i", program_path("copy_array.yaml"), "-o", binary])
        self.assertEqual(code, 0)
        code, out, _ = run_main(interpreter.main, [
            "-i", binary, "-o", dump, "-r", "200:305"])
        self.assertEqual(code, 0)
        self.assertIn("Executed 25 commands", out)
        cells = read_dump(dump)
        for address, value in {**SOURCE, **DESTINATION}.items():
            self.assertEqual(cells[address], value)
        for address in GAP:
            self.assertEqual(cells[address], 0)


if __name__ == "__main__":
    unittest.main()
