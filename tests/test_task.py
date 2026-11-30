"""Тестовая задача этапа 5: вектор == 90, результат в новый вектор."""

import unittest

import assembler
import interpreter
from helpers import (TempDirTestCase, assemble_text, execute, program_path,
                     read_dump, run_main)

NEEDLE = 90
VECTOR_ADDRESS = 1000
NEEDLE_ADDRESS = 1010
RESULT_ADDRESS = 1020
VECTOR_LENGTH = 10
DUMP_START = 1000
DUMP_END = 1030
DUMP_RANGE = f"{DUMP_START}:{DUMP_END}"
COMPARISON_MARKER = "# Поэлементное сравнение"

EXAMPLES = {
    "task_eq_vector_1.yaml": [90, 12, 90, 7, 0, 90, 255, 1000, 90, 91],
    "task_eq_vector_2.yaml": [89, 91, 80, 99, 9, 900, 65535, 1, 0, 89],
    "task_eq_vector_3.yaml": [NEEDLE] * VECTOR_LENGTH,
}


def take(cells, address):
    """Вектор длины VECTOR_LENGTH из ячеек дампа, начиная с address."""
    return [cells[address + index] for index in range(VECTOR_LENGTH)]


class TaskTest(TempDirTestCase):
    """Дамп памяти соответствует требованиям задачи."""

    def run_example(self, name):
        """Выполнить программу из programs; вернуть ячейки дампа."""
        binary, dump = self.path("task.bin"), self.path("task.xml")
        code, _, _ = run_main(assembler.main, [
            "-i", program_path(name), "-o", binary])
        self.assertEqual(code, 0)
        code, _, _ = run_main(interpreter.main, [
            "-i", binary, "-o", dump, "-r", DUMP_RANGE])
        self.assertEqual(code, 0)
        return read_dump(dump)

    def run_before_comparison(self, name):
        """Выполнить только запись вектора (часть до сравнения)."""
        with open(program_path(name), encoding="utf-8") as stream:
            text = stream.read()
        code = assemble_text(text.split(COMPARISON_MARKER)[0])
        _, memory = execute(code)
        values = memory.read_range(DUMP_START, DUMP_END)
        return dict(enumerate(values, start=DUMP_START))

    def show(self, name, title, cells):
        """Вывести исходный вектор, число и новый вектор из дампа."""
        print(f"\n{name}: {title}")
        print(f"  Исходный вектор (1000..1009): {take(cells, VECTOR_ADDRESS)}")
        print(f"  Число для сравнения (1010): {cells[NEEDLE_ADDRESS]}")
        print(f"  Новый вектор (1020..1029): {take(cells, RESULT_ADDRESS)}")

    def test_state_before_comparison(self):
        """До сравнения вектор и число 90 записаны, результат пуст."""
        for name, vector in EXAMPLES.items():
            with self.subTest(program=name):
                cells = self.run_before_comparison(name)
                self.show(name, "до сравнения", cells)
                self.assertEqual(take(cells, VECTOR_ADDRESS), vector)
                self.assertEqual(cells[NEEDLE_ADDRESS], NEEDLE)
                self.assertEqual(take(cells, RESULT_ADDRESS),
                                 [0] * VECTOR_LENGTH)

    def test_results_match_elementwise_eq(self):
        """Новый вектор содержит результат == для каждого элемента."""
        for name, vector in EXAMPLES.items():
            with self.subTest(program=name):
                cells = self.run_example(name)
                self.show(name, "после сравнения", cells)
                expected = [int(value == NEEDLE) for value in vector]
                self.assertEqual(take(cells, RESULT_ADDRESS), expected)

    def test_input_vector_is_kept(self):
        """Исходный вектор и число 90 остаются в памяти."""
        for name, vector in EXAMPLES.items():
            with self.subTest(program=name):
                cells = self.run_example(name)
                self.assertEqual(take(cells, VECTOR_ADDRESS), vector)
                self.assertEqual(cells[NEEDLE_ADDRESS], NEEDLE)

    def test_examples_differ(self):
        """Три примера работают с разными данными и результатами."""
        results = set()
        for name in EXAMPLES:
            cells = self.run_example(name)
            results.add(tuple(take(cells, RESULT_ADDRESS)))
        self.assertEqual(len(results), len(EXAMPLES))


if __name__ == "__main__":
    unittest.main()
