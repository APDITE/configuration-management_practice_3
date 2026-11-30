"""Процессор УВМ: регистр-аккумулятор и цикл выполнения команд."""

from codec import decode
from errors import UvmError
from isa import EQ, LOAD_CONST, MAX_COMMAND_SIZE, READ, WRITE


class Cpu:
    """Процессор с аккумулятором, счётчиком команд и общей памятью."""

    def __init__(self, memory, code_size):
        """Подготовить процессор к выполнению code_size байт программы."""
        self.memory = memory
        self.code_size = code_size
        self.acc = 0
        self.pc = 0
        self.executed = 0
        self._handlers = {
            LOAD_CONST.opcode: self._load_const,
            READ.opcode: self._read,
            WRITE.opcode: self._write,
            EQ.opcode: self._eq,
        }

    def run(self):
        """Выполнять команды до конца программы; вернуть их число."""
        while self.pc < self.code_size:
            self.step()
        return self.executed

    def step(self):
        """Прочитать команду из памяти и выполнить её."""
        instruction, size = self._fetch()
        handler = self._handlers.get(instruction.a)
        if handler is None:
            raise UvmError(f"address {self.pc}: command with operation "
                           f"code A={instruction.a} is not implemented")
        self.pc += size
        handler(instruction.b)
        self.executed += 1

    def _fetch(self):
        """Прочитать и разобрать команду по адресу счётчика команд."""
        count = min(MAX_COMMAND_SIZE, self.code_size - self.pc)
        try:
            data = self.memory.read_code(self.pc, count)
            return decode(data, 0)
        except UvmError as error:
            raise UvmError(f"address {self.pc}: {error}") from error

    def _load_const(self, operand):
        """Загрузка константы: acc = B."""
        self.acc = operand

    def _read(self, operand):
        """Чтение из памяти: acc = memory[acc + B]."""
        self.acc = self.memory.read(self.acc + operand)

    def _write(self, operand):
        """Запись в память: memory[B] = acc."""
        self.memory.write(operand, self.acc)

    def _eq(self, operand):
        """Операция ==: acc = 1, если acc равен memory[B], иначе 0."""
        self.acc = int(self.acc == self.memory.read(operand))
