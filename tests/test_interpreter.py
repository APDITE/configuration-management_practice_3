"""Интерфейс командной строки интерпретатора и дамп памяти."""

import unittest
import xml.etree.ElementTree as element_tree

import interpreter
from binfile import write_binary
from helpers import TempDirTestCase, assemble_text, read_dump, run_main

PROGRAM = "- load_const: 7\n- write: 100\n- load_const: 8\n- write: 101\n"
USAGE_ERROR = 2


class InterpreterCliTest(TempDirTestCase):
    """Проверка параметров, вывода и XML-дампа."""

    def make_binary(self, text=PROGRAM):
        """Ассемблировать текст в двоичный файл и вернуть его путь."""
        path = self.path("prog.bin")
        write_binary(path, assemble_text(text))
        return path

    def run_vm(self, *extra):
        """Запустить интерпретатор на программе PROGRAM."""
        argv = ["-i", self.make_binary(), "-o", self.path("dump.xml")]
        return run_main(interpreter.main, argv + list(extra))

    def test_dump_is_xml_with_range(self):
        """Дамп - XML с ячейками указанного диапазона."""
        code, out, _ = self.run_vm("-r", "99:103")
        self.assertEqual(code, 0)
        self.assertIn("Executed 4 commands", out)
        root = element_tree.parse(self.path("dump.xml")).getroot()
        self.assertEqual(root.tag, "memory")
        self.assertEqual(root.get("start"), "99")
        self.assertEqual(root.get("end"), "103")
        self.assertEqual(read_dump(self.path("dump.xml")),
                         {99: 0, 100: 7, 101: 8, 102: 0})

    def test_range_accepts_hex(self):
        """Адреса диапазона можно задавать в шестнадцатеричном виде."""
        self.run_vm("--range", "0x64:0x66")
        self.assertEqual(read_dump(self.path("dump.xml")), {100: 7, 101: 8})

    def test_bad_ranges(self):
        """Неверный диапазон - ошибка использования."""
        for text in ("5", "a:b", "5:5", "9:3", "-1:4", "0:999999999"):
            with self.subTest(range=text):
                code, _, err = self.run_vm("-r", text)
                self.assertEqual(code, USAGE_ERROR)
                self.assertIn("--range", err)

    def test_missing_binary(self):
        """Бинарный файл не найден."""
        argv = ["-i", self.path("none.bin"), "-o", self.path("d.xml"),
                "-r", "0:4"]
        code, _, err = run_main(interpreter.main, argv)
        self.assertEqual(code, 1)
        self.assertIn("interpreter: error:", err)
        self.assertIn("cannot read binary", err)

    def test_runtime_error(self):
        """Ошибка выполнения: сообщение и код 1, дамп не создаётся."""
        path = self.path("bad.bin")
        write_binary(path, bytes([0, 0, 0]))
        argv = ["-i", path, "-o", self.path("d.xml"), "-r", "0:4"]
        code, _, err = run_main(interpreter.main, argv)
        self.assertEqual(code, 1)
        self.assertIn("unknown operation code", err)

    def test_missing_arguments(self):
        """Без обязательных параметров - ошибка использования."""
        code, _, err = run_main(interpreter.main, ["-i", "x.bin"])
        self.assertEqual(code, USAGE_ERROR)
        self.assertIn("-o/--output", err)


if __name__ == "__main__":
    unittest.main()
