"""Чтение и запись двоичных файлов с машинным кодом."""

from errors import UvmError


def write_binary(path, code):
    """Записать машинный код в двоичный файл."""
    try:
        with open(path, "wb") as stream:
            stream.write(code)
    except OSError as error:
        reason = error.strerror or str(error)
        raise UvmError(f"{path}: cannot write output: {reason}") from error


def read_binary(path):
    """Прочитать двоичный файл с машинным кодом."""
    try:
        with open(path, "rb") as stream:
            return stream.read()
    except OSError as error:
        reason = error.strerror or str(error)
        raise UvmError(f"{path}: cannot read binary: {reason}") from error
