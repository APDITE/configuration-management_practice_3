"""Выполнение команд загрузки, чтения и записи."""

import unittest

from codec import encode
from cpu import Cpu
from errors import UvmError
from helpers import assemble_text, execute
from isa import Instruction
from memory import Memory

UNKNOWN_OPCODE = 0


class CpuMemoryCommandsTest(unittest.TestCase):
    """Проверка команд load_const, read и write."""

    def test_load_const(self):
        """load_const кладёт константу в аккумулятор."""
        cpu, _ = execute(assemble_text("- load_const: 50"))
        self.assertEqual(cpu.acc, 50)
        self.assertEqual(cpu.executed, 1)

    def test_write(self):
        """write записывает аккумулятор по адресу из поля B."""
        code = assemble_text("- load_const: 77\n- write: 500")
        _, memory = execute(code)
        self.assertEqual(memory.read(500), 77)

    def test_read_uses_accumulator_plus_offset(self):
        """read берёт значение по адресу acc + смещение."""
        code = assemble_text(
            "- load_const: 9\n- write: 1003\n"
            "- load_const: 1000\n- read: 3\n- write: 2000")
        cpu, memory = execute(code)
        self.assertEqual(cpu.acc, 9)
        self.assertEqual(memory.read(2000), 9)

    def test_empty_program(self):
        """Пустая программа ничего не выполняет."""
        cpu, _ = execute(b"")
        self.assertEqual(cpu.executed, 0)

    def test_program_in_unified_memory(self):
        """Программа видна в той же памяти, что и данные."""
        code = assemble_text("- load_const: 50")
        _, memory = execute(code)
        self.assertEqual(memory.read_range(0, 3), [0x51, 0x19, 0x00])

    def test_read_out_of_memory(self):
        """Чтение за пределами памяти - ошибка."""
        code = assemble_text("- load_const: 65535\n- read: 2047\n"
                             "- write: 1073741823")
        with self.assertRaises(UvmError):
            execute(code)

    def test_write_out_of_memory(self):
        """Запись за пределами памяти - ошибка."""
        with self.assertRaises(UvmError) as context:
            execute(assemble_text("- write: 1073741823"))
        self.assertIn("out of range", str(context.exception))

    def test_unknown_operation_code(self):
        """Неизвестный код операции в машинном коде."""
        with self.assertRaises(UvmError) as context:
            execute(bytes([UNKNOWN_OPCODE, 0, 0]))
        self.assertIn("address 0", str(context.exception))

    def test_truncated_program(self):
        """Программа обрезана посреди команды."""
        code = encode(Instruction(127, 351))[:-1]
        with self.assertRaises(UvmError) as context:
            execute(code)
        self.assertIn("truncated", str(context.exception))

    def test_step_advances_counter(self):
        """Счётчик команд растёт на размер выполненной команды."""
        code = assemble_text("- load_const: 1\n- write: 10")
        memory = Memory()
        memory.load(code)
        cpu = Cpu(memory, len(code))
        cpu.step()
        self.assertEqual(cpu.pc, 3)
        cpu.step()
        self.assertEqual(cpu.pc, 8)


class CpuEqTest(unittest.TestCase):
    """Проверка бинарной операции == (команда eq)."""

    PREFIX = "- load_const: 90\n- write: 500\n"

    def run_eq(self, constant):
        """Сравнить constant с memory[500] = 90; вернуть процессор."""
        code = assemble_text(
            f"{self.PREFIX}- load_const: {constant}\n- eq: 500")
        cpu, _ = execute(code)
        return cpu

    def test_equal(self):
        """Равные значения дают 1."""
        self.assertEqual(self.run_eq(90).acc, 1)

    def test_not_equal(self):
        """Разные значения дают 0."""
        for constant in (0, 89, 91, 65535):
            with self.subTest(constant=constant):
                self.assertEqual(self.run_eq(constant).acc, 0)

    def test_compares_with_untouched_memory(self):
        """Незаписанная ячейка содержит 0."""
        cpu, _ = execute(assemble_text("- eq: 700"))
        self.assertEqual(cpu.acc, 1)

    def test_memory_is_not_changed(self):
        """eq меняет только аккумулятор, но не память."""
        code = assemble_text(f"{self.PREFIX}- eq: 500")
        _, memory = execute(code)
        self.assertEqual(memory.read(500), 90)

    def test_result_can_be_stored(self):
        """Результат сохраняется в память командой write."""
        code = assemble_text(
            f"{self.PREFIX}- load_const: 90\n- eq: 500\n- write: 600")
        _, memory = execute(code)
        self.assertEqual(memory.read(600), 1)

    def test_eq_out_of_memory(self):
        """Адрес второго операнда вне памяти - ошибка."""
        with self.assertRaises(UvmError):
            execute(assemble_text("- eq: 1073741823"))


if __name__ == "__main__":
    unittest.main()
