"""Общие вспомогательные средства тестов."""

import contextlib
import io
import os
import tempfile
import unittest
import xml.etree.ElementTree as element_tree

from codec import encode_program
from cpu import Cpu
from memory import Memory
from source import parse_program


class TempDirTestCase(unittest.TestCase):
    """Тест с временным каталогом для файлов."""

    def setUp(self):
        """Создать временный каталог."""
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = self._tmp.name

    def path(self, name):
        """Путь к файлу во временном каталоге."""
        return os.path.join(self.tmp, name)

    def write(self, name, text):
        """Записать текстовый файл и вернуть его путь."""
        path = self.path(name)
        with open(path, "w", encoding="utf-8") as stream:
            stream.write(text)
        return path


def run_main(main, argv):
    """Запустить main(argv), вернув код, stdout и stderr."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = main(argv)
        except SystemExit as exit_error:
            code = exit_error.code
    return code, out.getvalue(), err.getvalue()


PROGRAMS_DIR = os.path.join(os.path.dirname(__file__), "..", "programs")


def program_path(name):
    """Путь к программе из каталога programs."""
    return os.path.join(PROGRAMS_DIR, name)


def assemble_text(text):
    """Ассемблировать YAML-текст в машинный код."""
    return encode_program(parse_program(text, "test"))


def execute(code):
    """Выполнить машинный код; вернуть процессор и память."""
    memory = Memory()
    memory.load(code)
    cpu = Cpu(memory, len(code))
    cpu.run()
    return cpu, memory


def read_dump(path):
    """Прочитать XML-дамп памяти в словарь адрес -> значение."""
    root = element_tree.parse(path).getroot()
    return {int(cell.get("address")): int(cell.text)
            for cell in root.iter("cell")}
