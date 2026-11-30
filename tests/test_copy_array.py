"""Тестовая программа этапа 3: копирование массива."""

import unittest

import assembler
import interpreter
from helpers import TempDirTestCase, program_path, read_dump, run_main
from source import load_program

SOURCE = {200: 11, 201: 22, 202: 33, 203: 44, 204: 55}
DESTINATION = {300: 11, 301: 22, 302: 33, 303: 44, 304: 55}
EMPTY = {300: 0, 301: 0, 302: 0, 303: 0, 304: 0}
GAP = range(205, 300)
DUMP_RANGE = "200:305"


class CopyArrayTest(TempDirTestCase):
    """Массив копируется с адресов 200..204 на адреса 300..304."""

    def run_example(self, name):
        """Выполнить программу из programs; вернуть ячейки дампа."""
        binary, dump = self.path("copy.bin"), self.path("copy.xml")
        code, _, _ = run_main(assembler.main, [
            "-i", program_path(name), "-o", binary])
        self.assertEqual(code, 0)
        code, _, _ = run_main(interpreter.main, [
            "-i", binary, "-o", dump, "-r", DUMP_RANGE])
        self.assertEqual(code, 0)
        return read_dump(dump)

    def show(self, title, cells):
        """Вывести исходный массив и массив-приёмник из дампа памяти."""
        source = [cells[address] for address in sorted(SOURCE)]
        copy = [cells[address] for address in sorted(DESTINATION)]
        print(f"\n{title}")
        print(f"  Исходный массив (200..204): {source}")
        print(f"  Массив-приёмник (300..304): {copy}")

    def test_source_array_before_copy(self):
        """До копирования исходный массив заполнен, приёмник пуст."""
        cells = self.run_example("copy_array_source.yaml")
        self.show("До копирования:", cells)
        for address, value in {**SOURCE, **EMPTY}.items():
            self.assertEqual(cells[address], value)

    def test_array_is_copied(self):
        """После копирования приёмник равен исходному массиву."""
        cells = self.run_example("copy_array.yaml")
        self.show("После копирования:", cells)
        for address, value in {**SOURCE, **DESTINATION}.items():
            self.assertEqual(cells[address], value)
        for address in GAP:
            self.assertEqual(cells[address], 0)

    def test_source_program_is_prefix(self):
        """Программа с исходным массивом - начало программы копирования."""
        source = load_program(program_path("copy_array_source.yaml"))
        full = load_program(program_path("copy_array.yaml"))
        self.assertEqual(full[:len(source)], source)


if __name__ == "__main__":
    unittest.main()
