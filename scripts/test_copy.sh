#!/bin/sh
# Демонстрация этапа 3: копирование массива 200..204 -> 300..304.
# Выводится состояние памяти до копирования (исходный массив заполнен,
# массив-приёмник пуст) и после копирования.

cd "$(dirname "$0")/.." || exit 1
mkdir -p out

values() {
    grep -o '>[0-9]*<' "$1" | tr -d '<>' | tr '\n' ' ' | sed 's/ $//'
}

dump() {
    ./run.sh asm -i "$1" -o "out/$2.bin" > /dev/null || exit 1
    ./run.sh vm -i "out/$2.bin" -o "out/$2.xml" -r "$3" > /dev/null || exit 1
    values "out/$2.xml"
}

echo "Before copying (programs/copy_array_source.yaml):"
echo "  Source array      (200..204): $(dump programs/copy_array_source.yaml before_source 200:205)"
echo "  Destination array (300..304): $(dump programs/copy_array_source.yaml before_copy 300:305)"
echo "After copying (programs/copy_array.yaml):"
echo "  Source array      (200..204): $(dump programs/copy_array.yaml after_source 200:205)"
echo "  Destination array (300..304): $(dump programs/copy_array.yaml after_copy 300:305)"
echo
echo "XML dump of the copied array (out/after_copy.xml):"
cat out/after_copy.xml
