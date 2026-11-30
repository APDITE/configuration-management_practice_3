"""Тестовая программа этапа 4: операция == и сохранение результата."""

import unittest

import assembler
import interpreter
from helpers import TempDirTestCase, program_path, read_dump, run_main

EXPECTED = {600: 1, 601: 0, 602: 1, 603: 0}


class EqDemoTest(TempDirTestCase):
    """Результаты сравнений попадают в память по адресам 600..603."""

    def test_results_in_memory(self):
        """Через CLI: ассемблирование, выполнение, XML-дамп."""
        binary, dump = self.path("eq.bin"), self.path("eq.xml")
        code, _, _ = run_main(assembler.main, [
            "-i", program_path("eq_demo.yaml"), "-o", binary])
        self.assertEqual(code, 0)
        code, out, _ = run_main(interpreter.main, [
            "-i", binary, "-o", dump, "-r", "600:604"])
        self.assertEqual(code, 0)
        self.assertIn("Executed 14 commands", out)
        self.assertEqual(read_dump(dump), EXPECTED)


if __name__ == "__main__":
    unittest.main()
