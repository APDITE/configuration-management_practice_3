#!/bin/sh
# Демонстрация этапа 3: копирование массива 200..204 -> 300..304.

cd "$(dirname "$0")/.." || exit 1
mkdir -p out
./run.sh asm -i programs/copy_array.yaml -o out/copy_array.bin || exit 1
./run.sh vm -i out/copy_array.bin -o out/copy_array.xml -r 200:205 || exit 1
cat out/copy_array.xml
./run.sh vm -i out/copy_array.bin -o out/copy_array.xml -r 300:305 || exit 1
cat out/copy_array.xml
