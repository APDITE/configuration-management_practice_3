"""Дамп памяти УВМ в формате XML."""

import xml.etree.ElementTree as element_tree

from errors import UvmError


def build_dump(memory, start, end):
    """Построить XML-дерево с ячейками памяти из диапазона start:end."""
    root = element_tree.Element("memory", start=str(start), end=str(end))
    values = memory.read_range(start, end)
    for address, value in enumerate(values, start=start):
        cell = element_tree.SubElement(root, "cell", address=str(address))
        cell.text = str(value)
    return root


def write_dump(path, memory, start, end):
    """Записать дамп памяти диапазона start:end в XML-файл."""
    tree = element_tree.ElementTree(build_dump(memory, start, end))
    element_tree.indent(tree)
    try:
        with open(path, "wb") as stream:
            tree.write(stream, encoding="utf-8", xml_declaration=True)
            stream.write(b"\n")
    except OSError as error:
        reason = error.strerror or str(error)
        raise UvmError(f"{path}: cannot write dump: {reason}") from error
