"""Модель памяти УВМ."""

import unittest

from errors import UvmError
from memory import MEMORY_SIZE, Memory

SMALL_SIZE = 16
BEYOND = 100


class MemoryTest(unittest.TestCase):
    """Проверка чтения, записи, загрузки и диапазонов."""

    def test_initially_zero(self):
        """Память изначально заполнена нулями."""
        memory = Memory()
        self.assertEqual(memory.size, MEMORY_SIZE)
        self.assertEqual(memory.read(MEMORY_SIZE - 1), 0)

    def test_write_read(self):
        """Записанное значение читается обратно."""
        memory = Memory(SMALL_SIZE)
        memory.write(3, 65535)
        self.assertEqual(memory.read(3), 65535)

    def test_out_of_range(self):
        """Обращение за пределы памяти - ошибка."""
        memory = Memory(SMALL_SIZE)
        for address in (-1, SMALL_SIZE, BEYOND):
            with self.subTest(address=address):
                with self.assertRaises(UvmError):
                    memory.read(address)
                with self.assertRaises(UvmError):
                    memory.write(address, 1)

    def test_load_program(self):
        """Программа загружается в начало памяти по байту в ячейку."""
        memory = Memory(SMALL_SIZE)
        memory.load(bytes([5, 6, 7]))
        self.assertEqual(memory.read_range(0, 4), [5, 6, 7, 0])

    def test_program_too_big(self):
        """Программа не помещается в память."""
        with self.assertRaises(UvmError):
            Memory(SMALL_SIZE).load(bytes(SMALL_SIZE + 1))

    def test_read_code_rejects_wide_values(self):
        """Ячейка со значением больше байта не является командой."""
        memory = Memory(SMALL_SIZE)
        memory.write(1, 300)
        with self.assertRaises(UvmError):
            memory.read_code(0, 3)

    def test_read_range_bounds(self):
        """Диапазон дампа должен лежать внутри памяти."""
        memory = Memory(SMALL_SIZE)
        for start, end in ((-1, 2), (3, 3), (5, 2), (0, SMALL_SIZE + 1)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(UvmError):
                    memory.read_range(start, end)


if __name__ == "__main__":
    unittest.main()
