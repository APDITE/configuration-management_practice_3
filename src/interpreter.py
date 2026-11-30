"""Интерпретатор УВМ: выполнение машинного кода и дамп памяти.

Использование:
    python3 src/interpreter.py -i program.bin -o dump.xml -r START:END
"""

import argparse
import sys

from binfile import read_binary
from cpu import Cpu
from dump import write_dump
from errors import UvmError
from memory import MEMORY_SIZE, Memory

PROG = "interpreter"
RANGE_PARTS = 2
ADDRESS_MIN = 0


def address_range(text):
    """Разобрать диапазон адресов START:END (END не включается)."""
    parts = text.split(":")
    try:
        if len(parts) != RANGE_PARTS:
            raise ValueError(text)
        start, end = (int(part, 0) for part in parts)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"{text!r}: expected START:END with integer addresses") from None
    if not ADDRESS_MIN <= start < end <= MEMORY_SIZE:
        raise argparse.ArgumentTypeError(
            f"{text!r}: expected {ADDRESS_MIN} <= START < END "
            f"<= {MEMORY_SIZE}")
    return start, end


def build_parser():
    """Создать разборщик параметров командной строки."""
    parser = argparse.ArgumentParser(
        prog=PROG, allow_abbrev=False,
        description="Interpreter for the educational virtual machine.")
    parser.add_argument("-i", "--input", required=True, metavar="PATH",
                        help="path to the binary program")
    parser.add_argument("-o", "--output", required=True, metavar="PATH",
                        help="path to the XML memory dump")
    parser.add_argument("-r", "--range", required=True, metavar="START:END",
                        type=address_range, dest="addresses",
                        help="range of dumped addresses, END excluded")
    return parser


def run(args):
    """Выполнить программу и сохранить дамп памяти."""
    code = read_binary(args.input)
    memory = Memory()
    memory.load(code)
    executed = Cpu(memory, len(code)).run()
    start, end = args.addresses
    write_dump(args.output, memory, start, end)
    print(f"Executed {executed} commands")
    print(f"Memory dump {start}:{end} saved to {args.output}")
    return 0


def main(argv=None):
    """Точка входа: вернуть код завершения."""
    args = build_parser().parse_args(argv)
    try:
        return run(args)
    except UvmError as error:
        print(f"{PROG}: error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
