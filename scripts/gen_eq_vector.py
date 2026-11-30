"""Генератор программы для тестовой задачи этапа 5.

Поэлементно сравнивает вектор из 10 чисел с числом 90 (операция ==)
и записывает результат в новый вектор. Программа печатается на языке
ассемблера УВМ (YAML).

Использование:
    python3 scripts/gen_eq_vector.py V0 V1 ... V9 > program.yaml
"""

import argparse
import sys

NEEDLE = 90
VECTOR_LENGTH = 10
VECTOR_ADDRESS = 1000
NEEDLE_ADDRESS = 1010
RESULT_ADDRESS = 1020
OPERAND_MIN = 0
OPERAND_MAX = 65535


def generate(values):
    """Вернуть строки программы для вектора values."""
    lines = [
        f"# Вектор: {list(values)}",
        f"# Результат {NEEDLE} == v[i] сохраняется в память с адреса "
        f"{RESULT_ADDRESS}.",
        "",
        f"# Число {NEEDLE} записывается в memory[{NEEDLE_ADDRESS}].",
        f"- load_const: {NEEDLE}",
        f"- write: {NEEDLE_ADDRESS}",
        "",
        f"# Вектор записывается в память с адреса {VECTOR_ADDRESS}.",
    ]
    for index, value in enumerate(values):
        lines += [f"- load_const: {value}",
                  f"- write: {VECTOR_ADDRESS + index}"]
    lines += ["", "# Поэлементное сравнение: acc = v[i]; acc = (acc == 90)."]
    for index in range(len(values)):
        lines += [f"- load_const: {VECTOR_ADDRESS}",
                  f"- read: {index}",
                  f"- eq: {NEEDLE_ADDRESS}",
                  f"- write: {RESULT_ADDRESS + index}"]
    return lines


def parse_args(argv):
    """Разобрать параметры: ровно десять чисел вектора."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("values", nargs=VECTOR_LENGTH, type=int,
                        metavar="VALUE", help="элементы вектора (0..65535)")
    args = parser.parse_args(argv)
    if not all(OPERAND_MIN <= value <= OPERAND_MAX for value in args.values):
        parser.error(
            f"значения должны быть в диапазоне {OPERAND_MIN}..{OPERAND_MAX}")
    return args


def main(argv=None):
    """Точка входа: напечатать программу."""
    args = parse_args(argv)
    print("\n".join(generate(args.values)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
