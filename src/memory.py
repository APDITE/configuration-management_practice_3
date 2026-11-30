"""Модель памяти УВМ: единый массив ячеек для команд и данных."""

from errors import UvmError

MEMORY_SIZE = 1 << 17
ADDRESS_MIN = 0
BYTE_MAX = 255


class Memory:
    """Память из MEMORY_SIZE целочисленных ячеек, изначально нулевых.

    Программа загружается в начало памяти по одному байту в ячейку,
    данные хранятся в тех же ячейках целыми числами.
    """

    def __init__(self, size=MEMORY_SIZE):
        """Создать нулевую память заданного размера."""
        self.cells = [ADDRESS_MIN] * size

    @property
    def size(self):
        """Число ячеек памяти."""
        return len(self.cells)

    def check_address(self, address):
        """Проверить, что адрес указывает на существующую ячейку."""
        if not ADDRESS_MIN <= address < self.size:
            raise UvmError(f"memory address {address} is out of range "
                           f"{ADDRESS_MIN}..{self.size - 1}")

    def read(self, address):
        """Прочитать значение ячейки."""
        self.check_address(address)
        return self.cells[address]

    def write(self, address, value):
        """Записать значение в ячейку."""
        self.check_address(address)
        self.cells[address] = value

    def load(self, code, address=ADDRESS_MIN):
        """Загрузить машинный код, начиная с адреса address."""
        if address + len(code) > self.size:
            raise UvmError(f"program of {len(code)} bytes does not fit "
                           f"into memory of {self.size} cells")
        self.cells[address:address + len(code)] = list(code)

    def read_code(self, address, count):
        """Прочитать count ячеек как байты команды."""
        self.check_address(address)
        values = self.cells[address:address + count]
        if any(value > BYTE_MAX for value in values):
            raise UvmError(f"memory at address {address} does not hold "
                           "a command (cell value is not a byte)")
        return bytes(values)

    def read_range(self, start, end):
        """Значения ячеек с адреса start до адреса end (не включая)."""
        if not ADDRESS_MIN <= start < end <= self.size:
            raise UvmError(f"address range {start}:{end} is outside "
                           f"memory 0:{self.size}")
        return self.cells[start:end]
